import os

import httpx
from dotenv import load_dotenv
from mcp.server import MCPServer

from gmail_auth import get_drive_service, get_gmail_service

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


@mcp.tool()
def get_latest_emails(limit: int = 5) -> str:
    """Get the sender, subject and date of the latest emails in my Gmail inbox."""
    try:
        gmail = get_gmail_service()
        result = gmail.users().messages().list(
            userId="me", labelIds=["INBOX"], maxResults=limit
        ).execute()

        lines = []
        for item in result.get("messages", []):
            message = gmail.users().messages().get(
                userId="me", id=item["id"], format="metadata",
                metadataHeaders=["From", "Subject", "Date"],
            ).execute()
            headers = {h["name"].lower(): h["value"] for h in message["payload"]["headers"]}
            lines.append(
                f"{headers.get('from', 'Unknown')} | "
                f"{headers.get('subject', '(no subject)')} | {headers.get('date', '')}"
            )
    except Exception as error:
        return f"Gmail request failed: {error}"

    return "\n".join(lines) or "No emails found."
@mcp.tool()
def get_recent_files(limit: int = 5) -> str:
    """Get the most recently modified files in my Google Drive."""
    try:
        result = get_drive_service().files().list(
            pageSize=limit,
            orderBy="modifiedTime desc",
            q="trashed = false",
            fields="files(name, modifiedTime, webViewLink)",
        ).execute()
    except Exception as error:
        return f"Drive request failed: {error}"

    lines = [
        f"{f['name']} | {f['modifiedTime']} | {f['webViewLink']}"
        for f in result.get("files", [])
    ]
    return "\n".join(lines) or "No files found."

if __name__ == "__main__":
    mcp.run()