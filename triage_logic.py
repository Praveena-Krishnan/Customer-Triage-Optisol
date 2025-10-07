# In triage_logic.py

import os
import time
import re
import gmail_client
import ai_analyzer
import attachment_parser
import email_sender
import database_manager # NEW: Import the database manager

def process_latest_complaint():
    """
    Main function to run the email processing workflow and save the result to a database.
    """
    service = gmail_client.get_gmail_service()
    if not service:
        return {"error": "Could not connect to Gmail."}

    email_content = gmail_client.get_latest_unread_email(service)
    if email_content is None:
        return None 

    full_complaint_text = email_content['body']
    attachments = email_content.get("attachments", [])
    if attachments:
        attachment_text = ""
        for filename in attachments:
            file_path = os.path.join("attachments", filename)
            if filename.lower().endswith(".pdf"):
                attachment_text += attachment_parser.extract_text_from_pdf(file_path)
        if attachment_text:
            full_complaint_text += "\n\n--- ATTACHMENT CONTENT ---\n" + attachment_text
    
    triage_result = ai_analyzer.triage_complaint(full_complaint_text)
    
    if not triage_result:
        return {"error": "Could not analyze email with AI."}

    # Prepare and send the acknowledgment email
    my_email_address = service.users().getProfile(userId='me').execute()['emailAddress']
    customer_email_match = re.search(r'<(.+?)>', email_content['sender'])
    customer_email = customer_email_match.group(1) if customer_email_match else email_content['sender']
    
    team = triage_result.get('assigned_team', 'N/A')
    priority = triage_result.get('priority', 'N/A') # NEW: Get priority for the database
    user_id = triage_result.get('extracted_metadata', {}).get('user_id', 'N/A')
    order_id = triage_result.get('extracted_metadata', {}).get('order_id', 'N/A')
    
    complaint_id = f"CMPT-{int(time.time())}"
    subject = f"We've Received Your Complaint [ID: {complaint_id}]"
    body = f"""
Dear Customer,
Thank you for contacting us.
We have received your complaint and have opened a ticket with the following details:
- Complaint ID: {complaint_id}
- Assigned Department: {team}
- User ID: {user_id}
- Order/Invoice ID: {order_id}
Our team will review your case and get back to you shortly.
Regards,
Customer Support
    """
    
    message = email_sender.create_message(my_email_address, customer_email, subject, body)
    email_sender.send_email(service, 'me', message)
    
    # --- NEW: Save the results to the database ---
    db_data = {
        "complaint_id": complaint_id,
        "sender": email_content.get('sender'),
        "subject": email_content.get('subject'),
        "assigned_team": team,
        "priority": priority,
        "user_id": user_id,
        "order_id": order_id
    }
    database_manager.insert_complaint(db_data)
    # ---------------------------------------------

    # Add the acknowledgment email content to the final return dictionary
    return {
        "email_details": email_content,
        "triage_details": triage_result,
        "acknowledgment_email": {
            "recipient": customer_email,
            "subject": subject,
            "body": body
        }
    }