# In streamlit_app.py

import streamlit as st
from triage_logic import process_latest_complaint
import database_manager # NEW: Import the database manager
database_manager.init_db()

st.set_page_config(
    page_title="AI Complaint Triage",
    page_icon="📧",
    layout="wide"
)

st.title("📧 AI Customer Complaint Triage System")
st.write("Click the button below to fetch the latest unread email, process it with AI, and send an acknowledgment.")

if st.button("Process Latest Unread Email", type="primary"):
    
    with st.spinner("Processing... Fetching email, running AI analysis, and sending acknowledgment..."):
        results = process_latest_complaint()

    if results is None:
        st.success("✅ No new unread emails found.")
    elif "error" in results:
        st.error(f"An error occurred: {results['error']}")
    else:
        st.success("🎉 Triage complete and acknowledgment email sent!")
        
        email = results['email_details']
        triage = results['triage_details']

        st.divider()
        st.subheader("Original Complaint")
        with st.expander(f"From: {email['sender']} | Subject: {email['subject']}"):
            st.text(email['body'])
            if email['attachments']:
                st.write("**Attachments:**")
                for att in email['attachments']:
                    st.info(att)

        st.divider()
        st.subheader("AI Triage Analysis")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Assigned Department", triage.get('assigned_team', 'N/A'))
        col2.metric("Priority Level", triage.get('priority', 'N/A'))
        col3.metric("AI Confidence", f"{triage.get('confidence', 0):.2%}")

        with st.expander("View AI Reasoning"):
            st.write("**Triage Rationale:**")
            st.info(triage.get('reasoning', 'N/A'))
            st.write("**Confidence Rationale:**")
            st.info(triage.get('confidence_explanation', 'N/A'))

        st.divider()
        st.subheader("Extracted Information")
        meta = triage.get('extracted_metadata', {})
        col1, col2, col3 = st.columns(3)
        col1.metric("User ID", meta.get('user_id', 'N/A'))
        col2.metric("Order / Invoice ID", meta.get('order_id', 'N/A'))
        col3.metric("Product Name", meta.get('product_name', 'N/A'))

        # --- NEW: Display the Acknowledgment Email ---
        ack_email = results.get("acknowledgment_email")
        if ack_email:
            st.divider()
            st.subheader("Acknowledgment Email Sent")
            with st.expander("Click to view the email sent to the customer"):
                st.write(f"**To:** {ack_email['recipient']}")
                st.write(f"**Subject:** {ack_email['subject']}")
                st.divider()
                # Use st.code to preserve the formatting of the email body
                st.code(ack_email['body'], language=None)