from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
import requests
import os
import sys

load_dotenv()

mcp = FastMCP("GitHub Connector")


def _get_request_headers() -> dict[str, str]:
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


@mcp.tool()
def get_repo(owner: str, repo: str):
    """Get repository information"""

    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, headers=_get_request_headers())

    if response.status_code != 200:
        return {"error": response.text}

    data = response.json()

    return {
        "name": data["name"],
        "owner": data["owner"]["login"],
        "description": data["description"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "language": data["language"]
    }


@mcp.tool()
def list_issues(owner: str, repo: str):
    """List repository issues"""

    url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    response = requests.get(url, headers=_get_request_headers())

    if response.status_code != 200:
        return {"error": response.text}

    issues = response.json()

    return [
        {
            "title": issue["title"],
            "number": issue["number"]
        }
        for issue in issues[:10]
    ]


@mcp.tool()
def list_pull_requests(owner: str, repo: str):
    """List pull requests"""

    url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    response = requests.get(url, headers=_get_request_headers())

    if response.status_code != 200:
        return {"error": response.text}

    prs = response.json()

    return [
        {
            "title": pr["title"],
            "number": pr["number"]
        }
        for pr in prs[:10]
    ]


if __name__ == "__main__":
    print("GitHub MCP Server Started", file=sys.stderr)
    mcp.run()
