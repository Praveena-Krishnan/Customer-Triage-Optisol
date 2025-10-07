# In main.py

import os
import gmail_client
import ai_analyzer
import attachment_parser # Make sure this is imported
from email.mime.text import MIMEText
import email_sender
import re
import time


def process_latest_complaint():
    """Main function to run the email processing workflow."""
    print("\n--- Starting Complaint Triage Process ---")
    
    service = gmail_client.get_gmail_service()
    if not service:
        print("Could not connect to Gmail. Exiting.")
        return
    
    # Get user's own email address to use as the "from" address
    user_profile = service.users().getProfile(userId='me').execute()
    my_email_address = user_profile['emailAddress']

    print("Checking for new emails...")
    email_content = gmail_client.get_latest_unread_email(service)

    if email_content is None:
        print("No new unread emails found.")
        print("--- Process Finished ---")
        return

    print("\n--- New Email Received ---")
    print(f"From: {email_content['sender']}")
    print(f"Subject: {email_content['subject']}")

    # --- THIS IS THE CORRECTED LOGIC ---
    # It combines the body and text from any PDF attachments
    email_body = email_content['body']
    full_complaint_text = email_body # Start with the email body
    
    attachments = email_content.get("attachments", [])
    if attachments:
        print("\n--- Processing Attachments ---")
        attachment_text = ""
        for filename in attachments:
            file_path = os.path.join("attachments", filename)
            
            # Check if the attachment is a PDF and parse it
            if filename.lower().endswith(".pdf"):
                attachment_text += attachment_parser.extract_text_from_pdf(file_path)
        
        if attachment_text:
            print("Combining email body with attachment text for full context...")
            # Append the PDF text to the email body
            full_complaint_text += "\n\n--- ATTACHMENT CONTENT ---\n" + attachment_text

    print(f"\nFull Context for Analysis: {full_complaint_text[:400]}...")

    print("\n--- AI Triage Analysis ---")
    # Pass the COMBINED text to the AI
    triage_result = ai_analyzer.triage_complaint(full_complaint_text) 
    
    if triage_result:
        # Triage & Priority Info
        team = triage_result.get('assigned_team', 'N/A')
        priority = triage_result.get('priority', 'Medium')
        reason = triage_result.get('reasoning', 'No reason provided.')
        confidence = triage_result.get('confidence', 0)
        confidence_exp = triage_result.get('confidence_explanation', 'No explanation provided.')
        
        print(f"Decision: Route to ==> {team}")
        print(f"Priority Level: {priority}")
        print(f"Reasoning: {reason}")
        print(f"Confidence: {confidence:.2f}")
        print(f"Confidence Rationale: {confidence_exp}")

        # Extracted Metadata
        metadata = triage_result.get('extracted_metadata', {})
        user_id = metadata.get('user_id', 'N/A')
        order_id = metadata.get('order_id', 'N/A')
        product_name = metadata.get('product_name', 'N/A')

        print("\n--- Extracted Information ---")
        print(f"User ID: {user_id}")
        print(f"Order ID: {order_id}")
        print(f"Product Name: {product_name}")
        
        print("\n--- Sending Acknowledgment Email ---")
        
        # 1. Generate a unique complaint ID
        complaint_id = f"CMPT-{int(time.time())}"
        
        # 2. Extract the customer's email address
        customer_email = re.search(r'<(.+?)>', email_content['sender'])
        if customer_email:
            customer_email = customer_email.group(1)
        else:
            customer_email = email_content['sender'] # Fallback for simple email addresses

        # 3. Construct the email content
        subject = f"We've Received Your Complaint [ID: {complaint_id}]"
        body = f"""
Dear Customer,

Thank you for contacting us.

We have received your complaint and have opened a ticket with the following details:
- Complaint ID: {complaint_id}
- Assigned Department: {team}

Here is a summary of the information we've logged:
- User ID: {user_id}
- Order/Invoice ID: {order_id}

Our team will review your case and get back to you as soon as possible. Your patience is appreciated.

Regards,
Customer Support
        """
        
        # 4. Create and send the email
        message = email_sender.create_message(my_email_address, customer_email, subject, body)
        email_sender.send_email(service, 'me', message)
        
    else:
        print("Could not analyze email.")
        
    print("\n--- Process Finished ---")

if __name__ == "__main__":
    process_latest_complaint()