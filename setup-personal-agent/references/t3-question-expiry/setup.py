"""Restore only the local T3 question-expiry job, never T3 itself."""
import argparse
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument('--dry-run', action='store_true')
mode.add_argument('--apply', action='store_true')
args = parser.parse_args()
home = Path.home()
root = home / '.t3'
source = Path(__file__).parent
folder = home / '.local/share/t3-question-expiry'
label = 'local.dot.t3-question-expiry'
plist = home / 'Library/LaunchAgents' / (label + '.plist')
domain = f'gui/{os.getuid()}'
bun = shutil.which('bun')
if sys.platform != 'darwin' or not bun or os.getuid() == 0:
    sys.exit('Requires macOS, Bun and a non-root GUI user.')
server = json.loads((root / 'userdata/server-runtime.json').read_text())
if (server.get('serverVersion') != '0.1.18' or
        server.get('origin') != f"http://127.0.0.1:{server['port']}" or
        not os.access(root / 'runtime/versions/0.1.18/t3', os.X_OK) or
        not (root / 'userdata/statev2.sqlite').is_file()):
    sys.exit('Unsupported T3 runtime; revalidate before installing.')
os.kill(server['pid'], 0)
log = str(folder / 'status.log')
job = dict(Label=label, ProgramArguments=[bun, str(folder / 'expire.js')],
           EnvironmentVariables=dict(HOME=str(home), PATH=str(Path(bun).parent) + ':/usr/bin:/bin:/usr/sbin:/sbin'),
           KeepAlive=True, ThrottleInterval=15, ProcessType='Background',
           StandardOutPath=log, StandardErrorPath=log)
files = {folder / 'expire.js': (source / 'expire.js').read_bytes()}
files[plist] = plistlib.dumps(job)
missing = []
for path, data in files.items():
    if path.is_symlink():
        sys.exit(f'Refusing symlink: {path}')
    if not path.exists():
        missing.append(path)
    elif (plistlib.loads(path.read_bytes()) != job if path == plist else path.read_bytes() != data):
        sys.exit(f'Existing file differs; review before migration: {path}')

def loaded():
    return subprocess.run(['launchctl', 'list', label], capture_output=True).returncode == 0

active = loaded()
if active and (plist in missing or folder / 'expire.js' in missing):
    sys.exit('Loaded job conflicts with missing files; inspect before migration.')
print('Loaded:' if active else 'Would bootstrap:', label)
for path in missing:
    print('Missing:', path)
if args.apply:
    os.umask(0o077)
    for path in missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as output:
            output.write(files[path])
    if not active:
        subprocess.run(['launchctl', 'bootstrap', domain, str(plist)], check=True)
    if not loaded():
        sys.exit('Job did not load.')
