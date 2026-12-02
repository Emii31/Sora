"""Package an existing short-lived invitation for native owner review.

The public CA fingerprint is printed separately for independent verification.
No owner/scoped credential is exported and no network connection is opened.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from replica_enrollment import invitation,certificate_data,atomic_private
from replica_transport import private_origin


def prepare(invite_file,origin,ca_file,output):
    private_origin(origin)
    invite=invitation(invite_file);pem,fingerprint=certificate_data(ca_file)
    bundle={'version':1,'origin':origin,'invitation':invite,'ca_pem':pem}
    encoded=(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n').encode()
    if len(encoded)>192*1024:raise ValueError('Native invitation bundle too large')
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    atomic_private(output,encoded)
    return {'ok':True,'ca_sha256':fingerprint,'expires_at':invite['expires_at']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ('invite','ca-file','out'):parser.add_argument('--'+field,type=Path,required=True)
    parser.add_argument('--origin',required=True);args=parser.parse_args()
    try:result=prepare(args.invite,args.origin,args.ca_file,args.out)
    except (OSError,ValueError,TypeError,KeyError):parser.exit(1,'Native invitation preparation failed; check the invitation, CA, private origin and fresh output path.\n')
    print(json.dumps(result))


if __name__=='__main__':main()
