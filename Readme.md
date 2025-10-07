# AI Customer Complaint Triage System

## Modular Python Architecture for Automated Processing

This project implements an AI-powered system designed to automatically process customer complaints received via email, triage them, and notify relevant internal teams. Built with a modular Python architecture, it leverages Google's Gemini LLM for intelligent decision-making and Streamlit for an intuitive user interface.

---

## 🚀 Features

* **Automated Email Ingestion:** Fetches the latest unread customer complaint emails from a designated Gmail inbox.
* **Attachment Parsing:** Extracts text content from PDF attachments to provide comprehensive context for the AI.
* **Intelligent Triage:** Utilizes Google Gemini LLM to analyze complaint text and classify it by:
    * Assigning to the `assigned_team` (e.g., Technical Support, Billing, Product).
    * Determining `priority` (e.g., High, Medium, Low).
    * Providing `reasoning` for the triage decision.
    * Extracting key `metadata` (e.g., User ID, Order ID).
* **Automated Acknowledgement:** Sends a personalized acknowledgment email back to the customer.
* **Internal Notifications:** Dispatches a real-time alert with triage details to a designated Slack channel.
* **Complaint Database:** Stores a record of all processed complaints and their triage results in an SQLite database.
* **Interactive UI:** A Streamlit-based web interface for triggering the process and reviewing results.

---

## 🛠️ Technologies Used

* **AI Model:** Google Gemini LLM (via API)
    * **Rationale:** Chosen for its advanced natural language understanding capabilities, enabling multi-task inference (classification, sentiment, NER, summarization) from unstructured text in a single pass. The use of prompt engineering offers flexibility and avoids costly model fine-tuning.
* **Backend & Logic:** Python 3.x
* **Email Communication:** Gmail API
* **PDF Parsing:** `PyPDF2` library
* **Database:** SQLite (serverless, zero-configuration, ideal for small-scale deployment)
* **User Interface:** Streamlit (rapid web app development with pure Python)
* **Internal Notifications:** Slack API (via `slack_sdk`)
* **Dependency Management:** `pip`

---

## 🏗️ System Architecture

The application follows a modular Python architecture, with each component having a distinct responsibility. The `Triage Logic` acts as the central orchestrator.

![AI Customer Complaint Triage System Architecture](https://i.imgur.com/your-diagram-image-link-here.png)
*(Replace `https://i.imgur.com/your-diagram-image-link-here.png` with the actual URL/path to your architecture diagram image once it's hosted)*

### Components:

* **Streamlit UI (`streamlit_app.py`):** The web-based front-end, providing a trigger button and displaying results.
* **Triage Logic (`triage_logic.py`):** The central orchestrator, managing the workflow by calling other modules sequentially.
* **Gmail Client (`gmail_client.py`):** Handles all interactions with the Gmail API (authentication, fetching emails/attachments).
* **Attachment Parser (`attachment_parser.py`):** Extracts text content from attached PDF files using `PyPDF2`.
* **AI Analyzer (`ai_analyzer.py`):** The core AI component, responsible for constructing prompts and communicating with the Google Gemini API.
* **Database Manager (`database_manager.py`):** Manages persistence, saving processed complaint records to an SQLite database.
* **Email Sender (`email_sender.py`):** Constructs and sends automated acknowledgment emails via the Gmail API.
* **Slack Notifier (`slack_notifier.py`):** Formats and sends real-time triage summaries to a designated Slack channel.

---

## 🚶‍♂️ Data Flow & Step-by-Step Workflow

The entire process is initiated by a user action and follows a clear, sequential data flow:

1.  **Trigger:** The user clicks the "Process Latest Unread Email" button in the **Streamlit UI**.
2.  **Fetch Email:** The UI calls `process_latest_complaint` in `triage_logic.py`, which then uses the **Gmail Client** to fetch the single most recent unread email, including attachments.
3.  **Extract Attachment Content:** If a PDF attachment is found, `triage_logic.py` passes its file path to the **Attachment Parser**, which extracts the raw text.
4.  **Assemble Full Context:** The email body and the extracted text from any attachments are combined into a single, comprehensive text block (`full_complaint_text`).
5.  **AI Decision-Making:** This `full_complaint_text` is passed to the **AI Analyzer**. This module inserts the text into a carefully engineered prompt and sends it to the **Google Gemini API**.
6.  **Receive Structured Data:** The Gemini API processes the prompt and returns a structured JSON object containing `assigned_team`, `priority`, `reasoning`, `confidence`, and `extracted_metadata` (e.g., User ID, Order ID).
7.  **Send Customer Acknowledgment:** `triage_logic.py` uses the AI's output and the original sender's email address to construct a personalized acknowledgment email. It then calls the **Email Sender** to send it via the Gmail API.
8.  **Internal Slack Alert:** `triage_logic.py` formats the AI's structured output into a concise message and calls the **Slack Notifier** to send an alert to the internal support channel.
9.  **Store Record:** `triage_logic.py` gathers all key information (Complaint ID, assigned team, priority, metadata) and passes it to the **Database Manager** to be saved as a new row in the `complaints.db` SQLite database.
10. **Display Results:** The final triage results are returned to the `streamlit_app.py` front-end and displayed in a formatted dashboard for the user to review.

---

## ⚙️ Setup and Installation

### Prerequisites

* Python 3.8+
* A Google Cloud Project with the Gemini API enabled.
* A Gmail account configured for API access (OAuth 2.0 or Service Account).
* A Slack workspace with an app configured for incoming webhooks or bot token.

### 1\. Clone the Repository

```bash
git clone [https://github.com/Praveena-Krishnan/Customer-Triage-Optisol.git](https://github.com/Praveena-Krishnan/Customer-Triage-Optisol.git)
cd Customer-Triage-Optisol