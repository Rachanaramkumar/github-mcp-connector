import json
import os
import subprocess
from pathlib import Path

# Load GITHUB_TOKEN from .env if available
env = os.environ.copy()
dotenv = Path('.env')
if dotenv.exists():
    with dotenv.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                if key not in env:
                    env[key] = val

if 'GITHUB_TOKEN' not in env or not env['GITHUB_TOKEN']:
    raise SystemExit('Missing GITHUB_TOKEN in environment or .env')

cmd = [
    'docker',
    'run',
    '--rm',
    '-i',
    '-e',
    f'GITHUB_TOKEN={env["GITHUB_TOKEN"]}',
    'github-mcp',
]
print('Running:', ' '.join(cmd))
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

messages = [
    {
        'jsonrpc': '2.0',
        'id': 1,
        'method': 'initialize',
        'params': {
            'protocolVersion': '2.0',
            'capabilities': {},
            'clientInfo': {'version': 'github-mcp-client'},
        },
    },
    {
        'jsonrpc': '2.0',
        'method': 'notifications/initialized',
        'params': None,
    },
    {
        'jsonrpc': '2.0',
        'id': 3,
        'method': 'tools/call',
        'params': {
            'name': 'get_repo',
            'arguments': {
                'owner': 'microsoft',
                'repo': 'vscode',
            },
        },
    },
]

for msg in messages:
    text = json.dumps(msg, separators=(',', ':'))
    print('SEND:', text)
    assert proc.stdin is not None
    proc.stdin.write(text + '\n')
    proc.stdin.flush()

# read responses until process exits or timeout
responses = []
while True:
    line = proc.stdout.readline()
    if line == '':
        break
    line = line.strip()
    if not line:
        continue
    print('RECV:', line)
    responses.append(line)
    if len(responses) >= 3:
        break

proc.stdin.close()
stderr = proc.stderr.read()
if stderr:
    print('STDERR:', stderr)

if proc.poll() is None:
    proc.terminate()
    proc.wait(timeout=5)

print('Done. exit', proc.returncode)
