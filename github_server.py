import os
import httpx
from dotenv import load_dotenv
from mcp.server import MCPServer

load_dotenv()
mcp = MCPServer("my-assistant")


@mcp.tool()
async def get_my_pull_requests(limit: int = 5) -> str:
    """Get the latest GitHub pull requests created by me."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return "GITHUB_TOKEN is missing."

    url = "https://api.github.com/search/issues"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "my-assistant-mcp",
    }
    params = {"q": "is:pr author:@me", "sort": "created", "per_page": limit}

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
        except httpx.HTTPError as error:
            return f"GitHub request failed: {error}"

    pull_requests = response.json()["items"]
    if not pull_requests:
        return "No pull requests found."

    lines = [f"{pr['title']} | {pr['state']} | {pr['html_url']}" for pr in pull_requests]
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()