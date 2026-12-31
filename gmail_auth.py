from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
FOLDER = Path(__file__).parent
TOKEN = FOLDER / "token.json"
CREDENTIALS = FOLDER / "credentials.json"


def get_gmail_service(allow_login=False):
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not allow_login:
                raise RuntimeError("Sign in first: uv run python gmail_auth.py")
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)


if __name__ == "__main__":
    profile = get_gmail_service(allow_login=True).users().getProfile(userId="me").execute()
    print("Connected to:", profile["emailAddress"])