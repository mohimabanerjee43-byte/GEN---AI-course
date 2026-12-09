
AI-Powered Customer Service Chatbot

An end-to-end customer service chatbot developed using Python, Streamlit, LangChain, FAISS and Generative AI technologies.

The application helps users find course information, ask questions, upload supporting documents, create support tickets and interact in multiple languages.

Features

- FAQ-based question answering using the company-provided dataset.
- Knowledge-base document processing and maintenance.
- Multimodal support using OCR and PDF text extraction.
- Customer support ticket creation, validation, prioritization and escalation.
- Retrieval-Augmented Generation (RAG) knowledge assistant with citations.
- Sentiment analysis, confidence scoring and risk detection.
- Multilingual language detection and translation.
- Sensitive information masking and session management.
- Streamlit-based user interface.

Six Internship Tasks

Task 1: Knowledge Pipeline

Document scanning, validation, duplicate detection, versioning, quality evaluation, retry planning, maintenance windows and rollback management.

Task 2: Multimodal Support

Image and PDF validation, OCR, document processing, evidence extraction and comparison, upload management and background processing.

Task 3: Ticket Management

Ticket extraction and validation, priority calculation, duplicate detection, support-agent routing, SLA monitoring and escalation.

Task 4: RAG Knowledge Assistant

Document loading, chunking, embeddings, vector search, access filtering, metadata management, grounding checks and citation generation.

Task 5: Sentiment and Risk Analysis

Language detection, sentiment analysis, frustration and urgency detection, confidence scoring, risk detection and escalation rules.

Task 6: Multilingual Support

Language detection, mixed-language handling, translation, conversation context, session management, authentication, authorization and data masking.

Technologies Used

- Python 3.11
- Streamlit
- LangChain
- FAISS
- Hugging Face
- Sentence Transformers
- Google Generative AI
- Pytest
- OCR and PDF processing libraries

Project Structure

customer_service_chatbot_LLM/
├── dataset/
│   └── dataset.csv
├── src/
│   ├── config/
│   ├── integration/
│   ├── storage/
│   ├── task1_knowledge_pipeline/
│   ├── task2_multimodal_support/
│   ├── task3_ticket_management/
│   ├── task4_rag_knowledge_assistant/
│   ├── task5_sentiment_analysis/
│   ├── task6_multilingual_support/
│   ├── tests/
│   ├── langchain_helper.py
│   └── main.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt

Installation

1. Install Python 3.11.

2. Open the project directory in VS Code.

3. Create and activate a virtual environment:

python -m venv venv
.\venv\Scripts\Activate.ps1

4. Install the required dependencies:

python -m pip install -r requirements.txt

5. Create a ".env" file in the project root and configure your required API key:

GOOGLE_API_KEY=your_google_api_key_here

Replace the placeholder with your valid API key. Never commit your ".env" file.

Run the Application

From the project root, activate the virtual environment and execute:

python -m streamlit run src/main.py

The Streamlit application will open in your browser.

Run Tests

Execute the complete automated test suite:

python -m pytest -v

Latest Test Results

The latest recorded full test run reported:

- Total tests: 180
- Passed: 180
- Failed: 0
- Warnings: 1

Supported Languages

- English
- Hindi
- Bengali
- Tamil
- Telugu

Data and Security

- The company-provided FAQ dataset is maintained in "dataset/dataset.csv".
- API credentials and environment-specific files must remain private.
- The ".env" file must not be committed to version control.
- The ".env.example" file contains placeholder configuration only.

Project Status

Developed as an internship training project integrating six customer service and Generative AI tasks.

Automated test success does not by itself establish production readiness. Deployment requires appropriate configuration, security review and operational monitoring.