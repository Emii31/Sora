"""Natural owner coding admission/progress/text execution, independent of chat inference."""
import json
import re
import sqlite3
from flask import jsonify
from werkzeug.exceptions import HTTPException
import code_engine
import coding_jobs
import skill_agent
import self_improvement


def recognizes(text):
    return bool(re.match(r'(?:improve yourself\b|make yourself able to\b|learn how to\b|learn a coding skill\b|improve my latest coding skill\b|how is my coding task\b|use my latest coding skill\b|show my coding skills\b|roll back my latest coding skill\b)', text.strip(), re.I))


def response(text, *, has_attachment, remote_launcher):
    try:
        directory = skill_agent.owner_directory()
        if has_attachment or remote_launcher:
            raise code_engine.CodingError('Use phone-local coding requests without attachments.')
        value = text.strip()
        if re.match(r'(?:improve yourself\b|make yourself able to\b|learn how to\b)', value, re.I):
            return jsonify(self_improvement.submit(value, activate=True))
        learn = re.fullmatch(r'learn a coding skill (?:(?:to|that|which)\s+|[:：]\s*)(.+)', value, re.I | re.S)
        improve = re.fullmatch(r'improve my latest coding skill\s*[:：]?\s+(.+)', value, re.I | re.S)
        if learn:
            return jsonify({'kind': 'coding_command', **coding_jobs.submit(learn[1], activate=True)})
        previous = coding_jobs.read(directory)
        if re.fullmatch(r'show my coding skills[.!?]?', value, re.I):
            page = code_engine.CodeStore(directory).list_active()
            reply = 'Your active coded skills: ' + '; '.join(row['module']+' version '+str(row['version']) for row in page['modules'][:5]) if page['modules'] else 'You have no active coded skills yet.'
            return jsonify({'kind': 'coding_command', 'reply': reply, **page})
        if re.fullmatch(r'how is my coding task[.!?]?', value, re.I):
            return jsonify({'kind': 'coding_command', 'reply': coding_jobs.progress(previous),
                            'job_id': previous['id'] if previous else None, 'state': previous['state'] if previous else 'none'})
        if improve:
            current = coding_jobs.working_code(directory, previous)
            if current is None:
                raise code_engine.CodingError('Finish a coding task before improving its active module.', 409)
            module = current['module']
            return jsonify({'kind': 'coding_command', **coding_jobs.submit(improve[1], activate=True, module=module)})
        if re.fullmatch(r'roll back my latest coding skill[.!?]?', value, re.I):
            current = coding_jobs.working_code(directory, previous)
            if current is None:
                raise code_engine.CodingError('No tested coding module is active.', 409)
            store = code_engine.CodeStore(directory)
            target = store.rollback_target(current['module'])
            report = code_engine.test_source(target['source'], target['cases'])
            if not report['passed']:
                raise code_engine.CodingError('The previous version failed its checks. I kept the current code.', 409)
            if skill_agent.owner_directory() != directory:
                raise code_engine.CodingError('The coding account changed.', 403)
            selection = store.select(current['module'], target['version'], target['digest'], target['control_revision'])
            return jsonify({'kind': 'coding_command', 'reply': f"I restored {current['module']} version {target['version']} after testing it.", 'selection': selection})
        run = re.fullmatch(r'use my latest coding skill on (.+)', value, re.I | re.S)
        if run:
            if previous and previous['state'] != 'completed' and previous['module_hint'] is None:
                raise code_engine.CodingError(coding_jobs.progress(previous), 409)
            row = coding_jobs.working_code(directory, previous)
            if row is None:
                raise code_engine.CodingError('No tested coding module is active yet.', 409)
            module = row['module']
            output = code_engine.run_source(row['source'], run[1])
            return jsonify({'kind': 'coding_command', 'reply': 'The result is: ' + (output if isinstance(output, str) else code_engine.encode(output)),
                            'module': module, 'version': row['version'], 'output': output})
        raise code_engine.CodingError('Say “Learn a coding skill to count vowels in text”, “How is my coding task?”, or “Use my latest coding skill on hello”.')
    except code_engine.CodingError as error:
        return jsonify({'kind': 'coding_command', 'error': str(error)}), error.status
    except ValueError:
        return jsonify({'kind': 'coding_command', 'error': 'Coding requires this device’s authenticated local owner.'}), 403
    except HTTPException as error:
        return jsonify({'kind': 'coding_command', 'error': error.description}), error.code
    except (OSError, sqlite3.Error):
        return jsonify({'kind': 'coding_command', 'error': 'Coding storage is unavailable. Existing active code is kept.'}), 503
