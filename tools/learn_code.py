"""Give Sora actual generated-code learning, execution and rollback tools."""
from tools.base import BaseTool


class LearnCodeTool(BaseTool):
    name = 'learn_code'
    description = ('Write or repair an executable JSON-to-JSON JavaScript task module on this phone. '
        'Use the owner requested algorithm and concrete input/output examples. Host tests run outside '
        'generated code; failing candidates are repaired up to three times and never replace working code. '
        'Existing regression examples are retained. activate=true is for an owner request to learn/use '
        'the tested module. This is real code, not checklist configuration. It cannot edit APK/native '
        'files, access credentials or grant phone permissions. Do not invent successful tests or examples '
        'when the owner intent is unclear; ask for the intended result.')
    tags = {'write'}
    input_schema = {'type': 'object', 'additionalProperties': False,
        'required': ['module', 'task', 'examples', 'activate'], 'properties': {
            'module': {'type': 'string', 'pattern': '^[a-z][a-z0-9-]{0,47}$'},
            'task': {'type': 'string', 'maxLength': 1200},
            'examples': {'type': 'array', 'minItems': 1, 'maxItems': 24, 'items': {
                'type': 'object', 'required': ['input', 'output'], 'additionalProperties': False,
                'properties': {'input': {}, 'output': {}}}}, 'activate': {'type': 'boolean'}}}

    def execute(self, args):
        import code_engine
        import skill_agent
        try:
            directory = skill_agent.owner_directory()
            def recheck():
                if skill_agent.owner_directory() != directory:
                    raise code_engine.CodingError('Coding owner context changed.', 403)
            if not isinstance(args, dict) or set(args) != {'module', 'task', 'examples', 'activate'}:
                raise code_engine.CodingError('Supply module, task, examples and explicit activation.')
            return code_engine.learn(code_engine.CodeStore(directory), args['module'], args['task'],
                                     args['examples'], activate=args['activate'], authority=recheck)
        except (ValueError, RuntimeError) as error:
            return {'ok': False, 'error': str(error), 'active_changed': False}


class RunCodeTool(BaseTool):
    name = 'run_learned_code'
    description = 'Run an active tested coding module on explicit JSON input, in the isolated phone engine. No app files, credentials or device actions are exposed.'
    tags = {'read'}
    input_schema = {'type': 'object', 'additionalProperties': False, 'required': ['module', 'input'],
                    'properties': {'module': {'type': 'string'}, 'input': {}}}

    def execute(self, args):
        import code_engine
        import skill_agent
        try:
            row = code_engine.CodeStore(skill_agent.owner_directory()).read(args['module'])
            if row is None:
                raise code_engine.CodingError('No tested module is active.')
            return {'ok': True, 'version': row['version'], 'digest': row['digest'],
                    'output': code_engine.run_source(row['source'], args['input'])}
        except (ValueError, RuntimeError, KeyError) as error:
            return {'ok': False, 'error': str(error)}


class InspectCodeTool(BaseTool):
    name = 'inspect_learned_code'
    description = 'Read a coding module active version/control revision, or an exact historical version including source, tests and digest for improvement or rollback.'
    tags = {'read'}
    input_schema = {'type': 'object', 'additionalProperties': False, 'required': ['module'],
                    'properties': {'module': {'type': 'string'}, 'version': {'type': 'integer', 'minimum': 1}}}

    def execute(self, args):
        import code_engine
        import skill_agent
        try:
            store = code_engine.CodeStore(skill_agent.owner_directory())
            return {'ok': True, 'code': store.read(args['module'], args.get('version')), 'control': store.state(args['module'])}
        except (ValueError, KeyError) as error:
            return {'ok': False, 'error': str(error)}


class SelectCodeTool(BaseTool):
    name = 'select_learned_code'
    description = 'On an explicit owner activation or rollback request, retest and select an immutable coding version using the exact digest and current control revision from inspect_learned_code.'
    tags = {'write'}
    input_schema = {'type': 'object', 'additionalProperties': False,
        'required': ['module', 'version', 'digest', 'revision', 'confirm'], 'properties': {
            'module': {'type': 'string'}, 'version': {'type': 'integer', 'minimum': 1},
            'digest': {'type': 'string'}, 'revision': {'type': 'integer', 'minimum': 0},
            'confirm': {'type': 'boolean', 'enum': [True]}}}

    def execute(self, args):
        import code_engine
        import skill_agent
        try:
            if args.get('confirm') is not True:
                raise code_engine.CodingError('Explicit code selection confirmation is required.')
            directory = skill_agent.owner_directory()
            store = code_engine.CodeStore(directory)
            row = store.read(args['module'], args['version'])
            if row['digest'] != args['digest']:
                raise code_engine.CodingError('Source digest differs.')
            report = code_engine.test_source(row['source'], row['cases'])
            if not report['passed']:
                return {'ok': False, 'report': report, 'active_changed': False}
            if skill_agent.owner_directory() != directory:
                raise code_engine.CodingError('Coding owner changed.')
            return {'ok': True, 'selection': store.select(args['module'], args['version'], args['digest'], args['revision'])}
        except (ValueError, RuntimeError, KeyError) as error:
            return {'ok': False, 'error': str(error), 'active_changed': False}
