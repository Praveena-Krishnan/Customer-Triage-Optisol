# In ai_analyzer.py

import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()

try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    print("AI Analyzer: Gemini model loaded successfully for Triage.")

except Exception as e:
    print(f"Error initializing Gemini: {e}")
    model = None

def triage_complaint(text):
    """
    Uses the Gemini API to perform intelligent triage, including priority assessment.
    """
    if not model or not text or not isinstance(text, str):
        return None

    # The new, more detailed prompt with priority rules
    prompt = f"""
    You are an expert AI Triage Specialist for a customer support center. Your primary role is to analyze incoming customer complaints and route them to the correct support team with an appropriate priority level.

    First, carefully review the team descriptions provided below.
    
     --- METADATA EXTRACTION ---
    Extract the following information from the complaint text. Look for common labels like 'Account Number' for 'user_id' and 'Invoice Number' for 'order_id'. If a piece of information is not present, use a value of "N/A".
    - user_id: The customer's unique user ID or account number.
    - order_id: The specific order or invoice number mentioned.
    - product_name: The name of the product or service being discussed usually under description in invoice.
    
     --- EXTRACTION EXAMPLE ---
    For a text containing "My account CUST-123 has an issue with invoice INV-ABC regarding the 'Pro Subscription' plan.", the output for extracted_metadata should be:
    {{
      "user_id": "CUST-123",
      "order_id": "INV-ABC",
      "product_name": "Pro Subscription"
    }}
    ---

    --- TEAM DESCRIPTIONS ---
    * **Billing Department**:
        * Handles all queries related to payments, invoices, subscriptions, account charges, overbilling, and refunds.
        * Examples: "My payment failed", "I need a refund", "I was charged twice", "Update my billing address".

    * **Technical Support Team**:
        * Handles all technical or software-related issues, such as login problems, error messages, feature malfunctions, bugs, or app crashes.
        * Examples: "I can’t log in", "The app isn’t loading", "Feature X stopped working", "Error code 503".

    * **Logistics & Shipping Department**:
        * Handles all queries about physical product delivery, including order tracking, late deliveries, lost or damaged packages, or incorrect shipments.
        * Examples: "My package hasn’t arrived", "Tracking shows delivered but I didn’t get it", "The item arrived damaged".

    * **Customer Relations Team**:
        * Handles all general inquiries, service feedback, and non-technical complaints about overall experience, policies, or staff interactions.
        * Examples: "I want to share feedback", "I’m unhappy with the service quality", "Who can I contact for support?".
    ---

    Next, assess the priority of the complaint based on the following rules.

    --- PRIORITY ASSESSMENT RULES ---
    * **Urgent**: The issue involves a security vulnerability, a system-wide outage, a safety concern, or a threat of legal action.
    * **High**: The customer is completely blocked from using a core feature, is experiencing a significant business impact, or is expressing extreme frustration.
    * **Medium**: A non-core feature is not working as expected, the customer has a time-sensitive question, or is experiencing a persistent but not critical issue.
    * **Low**: The customer is providing general feedback, asking a general question with no urgency, or pointing out a cosmetic issue.
    ---

    Now, analyze the following customer complaint.
    1. Determine the single most appropriate team.
    2. Determine the correct priority level.
    3. Provide a confidence score for your team assignment.
    4. **Explain your confidence score, citing specific keywords or sentiments from the complaint.**

    Respond ONLY with a valid JSON object in the following format:
    {{
      "assigned_team": "The name of the chosen team",
      "priority": "Urgent, High, Medium, or Low",
      "reasoning": "A brief, one-sentence explanation for your decision.",
      "confidence": a_score_from_0.0_to_1.0,
      "confidence_explanation": "A brief explanation for the confidence score, referencing the complaint text.",
      "extracted_metadata": {{
        "user_id": "extracted_user_id or N/A",
        "order_id": "extracted_order_id or N/A",
        "product_name": "extracted_product_name or N/A"
      }}
    }}

    --- CUSTOMER COMPLAINT ---
    {text}
    ---
    """

    try:
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        result_json = json.loads(cleaned_response)
        return result_json

    except Exception as e:
        print(f"An error occurred during Gemini API call or parsing: {e}")
        return None