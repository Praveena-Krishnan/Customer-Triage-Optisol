# In gmail_client.py

import os
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

# This function remains the same
def get_gmail_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

# --- NEW: Recursive helper function to parse all parts ---
def _parse_email_parts(service, msg_id, parts, email_data):
    """Recursively search for body and attachments in email parts."""
    for part in parts:
        mime_type = part.get("mimeType")
        filename = part.get("filename")
        
        if mime_type == "text/plain" and not filename:
            # Found the plain text body
            data = part.get('body', {}).get('data', '')
            if data:
                email_data["body"] = base64.urlsafe_b64decode(data).decode("utf-8")

        elif filename:
            # Found an attachment
            attachment_id = part['body'].get('attachmentId')
            if filename and attachment_id:
                print(f"Found attachment: {filename}")
                # Fetch the attachment data
                attachment = service.users().messages().attachments().get(
                    userId='me', messageId=msg_id, id=attachment_id
                ).execute()
                
                file_data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))
                
                if not os.path.exists("attachments"):
                    os.makedirs("attachments")
                    
                path = os.path.join("attachments", filename)
                with open(path, "wb") as f:
                    f.write(file_data)
                
                email_data["attachments"].append(filename)
        
        # If a part is a container for other parts, recurse into it
        if "parts" in part:
            _parse_email_parts(service, msg_id, part["parts"], email_data)


def get_latest_unread_email(service):
    """
    Gets the most recent unread email, robustly parsing it for content and attachments.
    """
    try:
        result = service.users().messages().list(userId="me", q="is:unread", maxResults=1).execute()
        messages = result.get("messages", [])
        if not messages:
            return None

        msg_id = messages[0]['id']
        txt = service.users().messages().get(userId="me", id=msg_id).execute()
        
        payload = txt.get("payload", {})
        headers = payload.get("headers", [])

        # Initialize the dictionary to hold our final data
        email_data = {
            "sender": "No Sender",
            "subject": "No Subject",
            "body": "",
            "attachments": []
        }

        for d in headers:
            if d["name"] == "Subject": email_data["subject"] = d["value"]
            if d["name"] == "From": email_data["sender"] = d["value"]

        # Start the recursive parsing process
        if "parts" in payload:
            _parse_email_parts(service, msg_id, payload["parts"], email_data)
        else: # Handle simple, non-multipart emails
            data = payload.get('body', {}).get('data', '')
            if data:
                email_data["body"] = base64.urlsafe_b64decode(data).decode("utf-8")

        return email_data

    except HttpError as error:
        print(f"An error occurred: {error}")
        return None