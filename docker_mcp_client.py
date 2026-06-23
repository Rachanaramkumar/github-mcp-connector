"""Run the `github-mcp` docker image and call get_repo via stdin/stdout.

This script uses a simple JSON-RPC over subprocess pipes to talk to the server.
"""

import json
import subprocess
import sys


def send(obj, proc):
    raw = json.dumps(obj).encode() + b"\n"
    proc.stdin.write(raw)
    proc.stdin.flush()


def recv(proc):
    line = proc.stdout.readline()
    if not line:
        raise EOFError("No response from server")
    return json.loads(line)


def main():
    cmd = ["docker", "run", "--rm", "-i", "github-mcp"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # initialize
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}
    send(init, proc)
    print("Sent initialize")
    print("Init response:", recv(proc))

    # list tools
    ls = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
    send(ls, proc)
    tools_resp = recv(proc)
    print("Tools:", json.dumps(tools_resp, indent=2))

    # call get_repo
    call = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "get_repo", "arguments": {"owner": "microsoft", "repo": "vscode"}}
    }
    send(call, proc)
    result = recv(proc)
    print("Call result:", json.dumps(result, indent=2))

    proc.stdin.close()
    proc.terminate()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Error:", e, file=sys.stderr)
        sys.exit(1)
