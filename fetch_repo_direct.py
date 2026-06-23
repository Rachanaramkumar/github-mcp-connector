import json
from server import get_repo

if __name__ == '__main__':
    res = get_repo('microsoft', 'vscode')
    print(json.dumps(res, indent=2))
