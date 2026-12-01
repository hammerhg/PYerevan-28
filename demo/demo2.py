#!/usr/bin/env python3
"""Slide 21: offline signature + identity policy model (not Sigstore/PEP 740)."""
import json, shutil, tempfile
from pathlib import Path
from common import wheel, sha, run, pause

def main():
    if not shutil.which('openssl'): raise SystemExit('OpenSSL CLI required.')
    with tempfile.TemporaryDirectory(prefix='pycon-demo2-') as tmp:
        root=Path(tmp); artifact=wheel(root,'1.0.0'); private=root/'demo-private.pem'; public=root/'demo-public.pem'; statement=root/'statement.json'; sig=root/'statement.sig'
        # Dedicated disposable local demo key; never a real publisher identity.
        run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',private],quiet=True)
        run(['openssl','pkey','-in',private,'-pubout','-out',public])
        expected='https://github.com/example-training-org/demo-widget'
        workflow='.github/workflows/publish.yml'; ref='refs/tags/v1.0.0'
        payload={'artifact':artifact.name,'sha256':sha(artifact),'source_repository':expected,'workflow':workflow,'ref':ref}
        statement.write_text(json.dumps(payload,indent=2)+'\n')
        print('\n=== SIGNED LOCAL TRAINING STATEMENT (NOT A PYPI ATTESTATION) ===\n'+statement.read_text())
        run(['openssl','dgst','-sha256','-sign',private,'-out',sig,statement])
        def verify(expected_repo, expected_workflow=workflow):
            print('\nPolicy expects: '+expected_repo+' / '+expected_workflow)
            run(['openssl','dgst','-sha256','-verify',public,'-signature',sig,statement])
            data=json.loads(statement.read_text())
            digest_ok=data['artifact']==artifact.name and data['sha256']==sha(artifact)
            print('Artifact digest:', 'PASS' if digest_ok else 'FAIL')
            policy_ok=digest_ok and data['source_repository']==expected_repo and data['workflow']==expected_workflow and data['ref']==ref
            print('Identity policy:', 'PASS' if policy_ok else 'DENIED — unexpected source identity')
            return policy_ok
        assert verify(expected)
        pause()
        assert not verify('https://github.com/example-training0rg/demo-widget')
        print('\nSame valid signature, same wheel. Different expected repository → denied.')
        print('TAKEAWAY: integrity is not authorization. This local model is not a production attestation verifier.')
if __name__=='__main__': main()
