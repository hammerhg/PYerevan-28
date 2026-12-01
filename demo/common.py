"""Trusted demo helpers. Creates only inert, local training artifacts."""
import base64, csv, hashlib, io, os, subprocess, sys, zipfile
from pathlib import Path

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def wheel(directory, version):
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    name = 'pycon_demo_widget'; dist = f'{name}-{version}.dist-info'
    file = directory / f'{name}-{version}-py3-none-any.whl'
    contents = {
        f'{name}/__init__.py': f'__version__ = {version!r}\n'.encode(),
        f'{dist}/METADATA': f'Metadata-Version: 2.1\nName: pycon-demo-widget\nVersion: {version}\nRequires-Python: >=3.10\n\nInert conference demo.\n'.encode(),
        f'{dist}/WHEEL': b'Wheel-Version: 1.0\nGenerator: pycon-demo\nRoot-Is-Purelib: true\nTag: py3-none-any\n',
    }
    record = io.StringIO(); writer = csv.writer(record, lineterminator='\n')
    for filename, data in contents.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
        writer.writerow([filename, 'sha256='+digest, len(data)])
    writer.writerow([f'{dist}/RECORD','','']); contents[f'{dist}/RECORD'] = record.getvalue().encode()
    with zipfile.ZipFile(file, 'w', zipfile.ZIP_DEFLATED) as z:
        for filename, data in contents.items():
            z.writestr(zipfile.ZipInfo(filename, (2025, 1, 1, 0, 0, 0)), data)
    return file

def run(args, cwd=None, expect=0, env=None, quiet=False):
    print('\n$ ' + ' '.join(map(str,args)), flush=True)
    p = subprocess.run(list(map(str,args)), cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if not quiet or p.returncode != 0:
        print(p.stdout.rstrip(), flush=True)
    if expect == 'failure':
        if p.returncode == 0: raise RuntimeError('Unexpected success!')
    elif p.returncode != expect:
        raise RuntimeError(f'Command exited {p.returncode}; expected {expect}')
    return p

def clean_env():
    return {k:v for k,v in os.environ.items() if not k.startswith(('UV_', 'PIP_')) and k not in ('PYTHONPATH','PYTHONHOME','VIRTUAL_ENV','CONDA_PREFIX')}


def pause():
    if "--pause" in sys.argv:
        input("\n[Press Enter to continue] ")
