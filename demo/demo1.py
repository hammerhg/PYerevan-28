#!/usr/bin/env python3
"""Slide 12: real uv resolution and pip hash enforcement, on inert local wheels."""
import datetime as dt, http.server, json, os, shutil, sys, tempfile, threading, tomllib, zipfile
from pathlib import Path
from common import wheel, sha, run, clean_env, pause


def main():
    if not shutil.which('uv'): raise SystemExit('Install uv on your clean rehearsal machine first.')
    env = clean_env(); env['NO_PROXY'] = env['no_proxy'] = '127.0.0.1,localhost'; env['PIP_CONFIG_FILE'] = os.devnull
    with tempfile.TemporaryDirectory(prefix='pycon-demo1-') as tmp:
        root = Path(tmp); env['HOME'] = str(root/'home'); env['XDG_CONFIG_HOME'] = str(root/'config'); env['XDG_CACHE_HOME'] = str(root/'cache'); wheels = root/'wheels'; old = wheel(wheels,'1.0.0'); new = wheel(wheels,'1.1.0')
        now = dt.datetime.now(dt.timezone.utc)
        def timestamp(days): return (now-dt.timedelta(days=days)).isoformat(timespec='seconds').replace('+00:00','Z')
        class Index(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_HEAD(self): self.do_GET()
            def do_GET(self):
                if self.path.rstrip('/') == '/simple/pycon-demo-widget':
                    items = [{'filename':p.name,'url':'/files/'+p.name,'hashes':{'sha256':sha(p)},'requires-python':'>=3.10','yanked':False,'upload-time':timestamp(days),'size':p.stat().st_size,'core-metadata':False} for p,days in [(old,10),(new,0)]]
                    data = json.dumps({'meta':{'api-version':'1.1'},'name':'pycon-demo-widget','files':items}).encode(); typ='application/vnd.pypi.simple.v1+json'
                elif self.path in ['/files/'+old.name,'/files/'+new.name]:
                    data=(wheels/self.path.split('/')[-1]).read_bytes(); typ='application/octet-stream'
                else: self.send_error(404); return
                self.send_response(200); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(data))); self.end_headers()
                if self.command != 'HEAD': self.wfile.write(data)
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Index); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            url=f'http://127.0.0.1:{server.server_port}/simple/'
            project=root/'project'; project.mkdir(); pyproject=project/'pyproject.toml'
            config='[project]\nname = "pycon-rehearsal"\nversion = "0.1.0"\nrequires-python = ">=3.10"\ndependencies = ["pycon-demo-widget"]\n'
            cmd=['uv','lock','--python',sys.executable,'--no-python-downloads','--no-cache','--default-index',url,'--allow-insecure-host','127.0.0.1']
            print('=== LOCAL INDEX: 1.0.0 is 10 days old; 1.1.0 was uploaded today ===')
            for cooldown,expected in [(False,'1.1.0'),(True,'1.0.0')]:
                pyproject.write_text(config+ ('\n[tool.uv]\nexclude-newer = "P3D"\n' if cooldown else ''))
                (project/'uv.lock').unlink(missing_ok=True)
                print('\n'+pyproject.read_text())
                run(cmd,cwd=project,env=env)
                lock=tomllib.loads((project/'uv.lock').read_text()); selected=next(x['version'] for x in lock['package'] if x['name']=='pycon-demo-widget')
                print(f'SELECTED: {selected} (expected {expected})'); assert selected==expected; pause()
            print('\n=== APPROVED SHA-256: pip verifies exact artifact bytes ===')
            req=root/'requirements.txt'; req.write_text(f'pycon-demo-widget==1.0.0 --hash=sha256:{sha(old)}\n'); print(req.read_text())
            pip=[sys.executable,'-m','pip','--isolated','--disable-pip-version-check','install','--dry-run','--ignore-installed','--no-index','--no-deps','--no-cache-dir','--find-links',wheels,'--require-hashes','-r',req]
            run(pip,env=env); print('PASS: approved original wheel; dry-run only.'); pause()
            print('\nChange only the ZIP comment (inert metadata). Keep the approved hash unchanged.')
            with zipfile.ZipFile(old,'a') as z: z.comment=b'Benign rehearsal modification'
            failed=run(pip,expect='failure',env=env); assert 'hashes' in failed.stdout.lower() and 'expected' in failed.stdout.lower(), 'Expected a hash mismatch, not an unrelated error'
            print('PASS: altered bytes rejected; nothing installed.')
        finally:
            server.shutdown(); server.server_close()
    print('\nTAKEAWAY: delay upgrades AND approve immutable hashes. Security fixes need a controlled exception.')

if __name__=='__main__': main()
