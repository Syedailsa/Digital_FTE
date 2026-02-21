import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from pathlib import Path

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
VAULT_PATH = Path(".")
NEEDS_ACTION = VAULT_PATH / "Needs_Action"

def get_gmail_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('gcp-oauth.keys.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def check_gmail():
    service = get_gmail_service()
    # Query for unread emails in the 'Important' category
    results = service.users().messages().list(userId='me', q='is:read label:important').execute()
    messages = results.get('messages', [])

    for msg in messages:
        m = service.users().messages().get(userId='me', id=msg['id']).execute()
        headers = m['payload']['headers']
        subject = next(h['value'] for h in headers if h['name'] == 'Subject')
        sender = next(h['value'] for h in headers if h['name'] == 'From')
        
        print(f"📧 Found Email: {subject}")
        
        # Create the markdown task for Claude
        task_file = NEEDS_ACTION / f"EMAIL_{msg['id']}.md"
        content = f"---\ntype: email\nfrom: {sender}\nsubject: {subject}\nstatus: pending\n---\n\n{m['snippet']}\n\n[Action Required]: Read this email and determine if a reply is needed."
        task_file.write_text(content, encoding='utf-8')

if __name__ == "__main__":
    check_gmail()