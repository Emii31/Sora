# Phase 38 evidence

2026-12-02; baseline 922926378c0e8923d29e4ffccdcc551450e0aa03.

```bash
# Fresh temporary DATA_DIR and PYTHONPATH=. for pytest
.venv/bin/python -m pytest -q tests/test_local_contacts.py tests/test_local_contacts_api.py tests/test_local_phone_actions.py tests/test_local_phone_actions_api.py tests/test_skill_agent.py tests/test_phone_drafts.py tests/test_auth_delete.py
PYTHONPATH=. .venv/bin/python scripts/qualify_local_contacts.py --output docs/verification/backend_38/http_qualification.json
```

Both exit 0. Canonical test_results.txt: 106 passed. Canonical real HTTP/separate-process/restart booleans: http_qualification.json. Used only disposable accounts and synthetic contact names/numbers; no Android provider or personal contacts. Verified explicit import confirmation, Unicode aliases, masked lookup fields, visible ambiguity, stale revision rejection, immutable phone snapshots and preservation of edits/tombstones across import retries/restart. Additional earlier passing subset output stays outside Git in recovery/backend_38/early_evidence.

The existing isolated Python 3.12 interpreter at recovery/phase_phone_02/toolchain/python/bin/python3.12 also passed a temporary-data standard-library smoke for Unicode lookup, labelled request preparation, confirmation and one-time release. Full Android APK/device/native-label rendering and live LLM tool selection were not tested. Python compilation, secret scanner, whitespace and append-only history checked before checkpoint.

Future native selected-phone-row work should follow the [Android selected contact-data intent contract](https://developer.android.com/guide/components/intents-common#Contacts), then be qualified against synthetic fixtures. This phase implements no native provider access and grants no permission to read real contacts.

## Python 3.12 reproduction

The following exact smoke command exited 0 with the success line below. Interpreter version: Python 3.12.16. Temporary data only; no model or device needed.

```bash
PYTHONPATH=. /mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 - <<'PY'
import tempfile
from uuid import uuid4
from local_contacts import ContactStore,prepare_contact_request
from local_phone_actions import PhoneActionStore
with tempfile.TemporaryDirectory(prefix='sora-contacts-py312-') as directory:
 store=ContactStore(directory)
 row,_=store.create(str(uuid4()),'Synthetic Amma','+12025550100',['মা'])
 assert store.lookup('মা')['resolution']=='single'
 request,_=prepare_contact_request(directory,str(uuid4()),'sms','Synthetic tea',row['id'],1,query='মা')
 assert request['recipient_label']=='Synthetic Amma' and request['state']=='draft'
 phone=PhoneActionStore(directory)
 assert phone.transition(request['id'],'confirm',1,request['digest'])['request']['state']=='confirmed'
 assert phone.transition(request['id'],'release',2,request['digest'])['released']
 print('Python 3.12 selected-contact lookup, labelled draft and release: PASS (temporary data only)')
PY
```

Output: Python 3.12 selected-contact lookup, labelled draft and release: PASS (temporary data only).
