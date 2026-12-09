import streamlit as st
import tempfile
from pathlib import Path

from langchain_helper import create_vector_db, get_qa_chain
from integration.chatbot_services import ChatbotServices
from integration.ticket_services import TicketServices
from integration.document_services import DocumentServices
from integration.rag_services import RAGServices


st.set_page_config(
    page_title="Customer Service Chatbot",
    page_icon="🤖"
)

st.title("🤖 Customer Service Chatbot")
st.write("Ask questions about courses, services and support.")


# Initialize services
if "chatbot_services" not in st.session_state:
    st.session_state.chatbot_services = ChatbotServices()

if "ticket_services" not in st.session_state:
    st.session_state.ticket_services = TicketServices()

if "document_services" not in st.session_state:
    st.session_state.document_services = DocumentServices()

if "rag_services" not in st.session_state:
    st.session_state.rag_services = RAGServices()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "support_tickets" not in st.session_state:
    st.session_state.support_tickets = []


services = st.session_state.chatbot_services
ticket_service = st.session_state.ticket_services
document_service = st.session_state.document_services
rag_service = st.session_state.rag_services


# Existing FAQ knowledge base
st.subheader("📚 FAQ Knowledge Base")

if st.button("Create FAQ Knowledgebase"):
    with st.spinner("Creating FAQ knowledge base..."):
        try:
            create_vector_db()
            st.success("FAQ knowledge base created successfully!")
        except Exception as e:
            st.error(f"FAQ error: {e}")


# Existing FAQ chatbot with multilingual support
st.divider()
st.subheader("💬 Chat with us")

question = st.text_input(
    "Enter your question:",
    key="question_input"
)

if st.button("Ask FAQ Question"):

    if question.strip():

        try:
            # Analyze the customer's message
            analysis = services.analyze_message(question)
            language_code = analysis["language"]["language"]
            if language_code == "unknown" and question.isascii():
                language_code = "en"

# Use English as the fallback for unknown language detection
            if language_code not in ["en", "hi", "bn", "ta", "te"]:
                language_code = "en"

            with st.spinner("Processing your question..."):

                # Translate the customer's question into English
                # for searching the existing FAQ knowledge base.
                faq_question = services.translate_for_faq(
                    question,
                    language_code
                )

                # Search the existing FAQ knowledge base
                chain = get_qa_chain()

                response = chain({"query": faq_question})

                answer = response.get(
                    "result",
                    "The FAQ does not contain that information."
                )

                # Translate the FAQ answer back into
                # the customer's detected language.
                if answer != "The FAQ does not contain that information.":
                    answer = services.translate_faq_answer(
                        answer,
                        language_code
                    )

            # Save conversation
            st.session_state.chat_history.append({
                "question": question,
                "answer": answer,
                "sentiment": analysis["sentiment"]["sentiment"],
                "language": analysis["language"]["language_name"],
                "high_risk": analysis["risk"]["high_risk"]
            })

            # Display answer
            st.markdown("**Your question:**")
            st.write(question)

            st.markdown("**Chatbot answer:**")
            st.write(answer)

            if analysis["risk"]["escalation_required"]:
                st.warning(
                    "This message may require additional support."
                )

            st.success("FAQ answer generated successfully!")

        except Exception as e:
            st.error(f"FAQ error: {e}")

    else:
        st.warning("Please enter a question.")
# Task 4: RAG Knowledge Assistant
st.divider()
st.header("📖RAG Knowledge Assistant")

st.write(
    "Upload TXT, Markdown or PDF knowledge documents, "
    "build a searchable knowledge base, and ask questions."
)

rag_uploads = st.file_uploader(
    "Upload knowledge documents",
    type=["txt", "md", "pdf"],
    accept_multiple_files=True,
    key="rag_uploads"
)

if st.button("Save RAG Documents"):

    if not rag_uploads:
        st.warning("Please select at least one document.")

    else:
        try:
            rag_service.documents_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            saved_count = 0

            for uploaded in rag_uploads:

                safe_name = Path(uploaded.name).name

                if safe_name in ("", ".", ".."):
                    continue

                destination = (
                    rag_service.documents_directory / safe_name
                )

                destination.write_bytes(
                    uploaded.getvalue()
                )

                saved_count += 1

            st.success(
                f"{saved_count} document(s) saved successfully."
            )

        except Exception as e:
            st.error(f"Document save error: {e}")


if st.button("Build RAG Knowledge Base"):

    with st.spinner("Loading documents and building FAISS index..."):

        try:
            result = rag_service.build_knowledge_base()

            st.success("RAG knowledge base built successfully!")

            st.write(
                "Documents loaded:",
                result["documents_loaded"]
            )

            st.write(
                "Chunks created:",
                result["chunks_created"]
            )

        except Exception as e:
            st.error(f"RAG build error: {e}")


rag_question = st.text_input(
    "Ask a question about your RAG documents:",
    key="rag_question"
)

if st.button("Ask RAG Question"):

    if not rag_question.strip():

        st.warning("Please enter a question.")

    else:

        try:
            with st.spinner("Searching documents and generating answer..."):

                result = rag_service.answer_question(
                    rag_question,
                    user_context={"role": "guest"}
                )

            if result["success"]:

                st.markdown("**RAG Answer:**")
                st.write(result["answer"])

                grounding = result.get("grounding")

                if grounding:

                    st.write(
                        "Grounding confidence:",
                        grounding["confidence"]
                    )

                    if grounding["grounded"]:
                        st.success("Grounding check passed.")
                    else:
                        st.warning(
                            "The answer did not pass the grounding check."
                        )

                citations = result.get("citations", [])

                if citations:

                    st.markdown("**Sources:**")

                    for citation in citations:

                        source_text = (
                            f"[{citation['citation_id']}] "
                            f"{citation['filename']}"
                        )

                        if citation.get("page"):
                            source_text += (
                                f", Page {citation['page']}"
                            )

                        st.write(source_text)

            else:
                st.warning("No answer could be generated.")

        except Exception as e:
            st.error(f"RAG question error: {e}")


# Conversation history
st.divider()
st.subheader("Conversation History")

for chat in st.session_state.chat_history:

    st.markdown("**You:** " + chat["question"])
    st.markdown("**Chatbot:** " + chat["answer"])

    with st.expander("Message Analysis"):

        st.write("Sentiment:", chat["sentiment"])
        st.write("Language:", chat["language"])
        st.write("High Risk:", chat["high_risk"])

    st.divider()


# Task 2: Document and image evidence processing
st.divider()
st.subheader("📄 Upload Supporting Document")

st.write(
    "Upload an invoice, screenshot or PDF related to your issue. "
    "The system will extract text and compare available details."
)

customer_message = st.text_area(
    "Describe your issue for evidence comparison:",
    key="document_customer_message",
    placeholder="Example: My order number is 123456 and the amount is ₹500."
)

uploaded_file = st.file_uploader(
    "Choose an image or PDF",
    type=["png", "jpg", "jpeg", "webp", "pdf"],
    key="evidence_upload"
)

if st.button("Process Document"):

    if uploaded_file is None:

        st.warning("Please upload a document first.")

    elif not customer_message.strip():

        st.warning("Please describe your issue first.")

    else:

        temp_path = None

        try:
            suffix = Path(uploaded_file.name).suffix.lower()

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:

                temp_file.write(uploaded_file.getbuffer())
                temp_path = temp_file.name

            with st.spinner("Extracting and comparing evidence..."):

                result = document_service.process_document(
                    temp_path,
                    customer_message
                )

            if result["success"]:

                st.success("Document processed successfully!")

                st.write("Filename:", result["filename"])

                comparison = result["comparison"]

                st.write("**Evidence comparison status:**")
                st.info(comparison["status"])

                st.write("**Matching details:**")
                st.json(comparison["matches"])

                st.write("**Conflicting details:**")
                st.json(comparison["conflicts"])

                st.write("**Missing details:**")
                st.json(comparison["missing"])

                if comparison["requires_clarification"]:

                    st.warning(
                        "Some information is missing or conflicting. "
                        "Please check the document or provide clarification."
                    )

                if result.get("processing_warning"):
                    st.warning(result["processing_warning"])

                with st.expander("View extracted document text"):

                    st.text(
                        result.get("extracted_text")
                        or "No text could be extracted."
                    )

                st.caption(
                    "Text matching does not verify whether a document "
                    "is genuine or authentic."
                )

            else:

                st.error(result["message"])

        except Exception as e:

            st.error(f"Document processing error: {e}")

        finally:

            if temp_path and Path(temp_path).exists():
                Path(temp_path).unlink()


# Task 3: Support ticket section
st.divider()
st.subheader("🎫 Create a Support Ticket")

with st.form("ticket_form"):

    ticket_message = st.text_area(
        "Describe your issue:",
        placeholder="Example: My order has not arrived."
    )

    email = st.text_input("Email address")
    phone = st.text_input("10-digit phone number")

    submitted = st.form_submit_button("Create Support Ticket")

    if submitted:

        if not ticket_message.strip():

            st.warning("Please describe your issue.")

        else:

            try:
                result = ticket_service.create_ticket(
                  ticket_message,
                  email=email.strip() or None,
                  phone=phone.strip() or None,
                  existing_tickets=[
                      item["ticket"]
                      for item in st.session_state.support_tickets
                    ],
                    sentiment="neutral"
                )
                

                if result["success"]:

                    ticket = result["ticket"]

                    support_agents = [
                       {
                          "agent_id": "AGENT001",
                          "name": "Support Agent 1",
                          "skills": ["general", "course_access", "payment", "orders"],
                          "available": True,
                          "workload": 2
                       },
                       {
                           "agent_id": "AGENT002",
                            "name": "Support Agent 2",
                            "skills": ["general", "technical", "course_access"],
                            "available": True,
                            "workload": 1
                       },
                       {
                            "agent_id": "AGENT003",
                            "name": "Support Agent 3",
                            "skills": ["orders", "payment"],
                            "available": False,
                            "workload": 0
                       }
                    ]

                    routing = ticket_service.route_support_ticket(
                       ticket,
                       agents=support_agents
                    )

                    st.session_state.support_tickets.append({
                        "ticket": ticket,
                        "routing": routing
                    })

                    st.success("Support ticket created!")

                    st.write("Ticket ID:", ticket["ticket_id"])
                    st.write("Priority:", ticket["priority"])
                    st.write("Status:", ticket["status"])

                    st.write(
                        "Duplicate:",
                        ticket["duplicate_check"]["duplicate"]
                    )

                    st.write(
                        "SLA deadline:",
                        ticket["sla"]["deadline"]
                    )

                    st.info(routing["message"])

                else:

                    st.error(result["message"])
                    st.write(result["validation"]["errors"])

            except Exception as e:

                st.error(f"Ticket error: {e}")


# Display created tickets
if st.session_state.support_tickets:

    st.divider()
    st.subheader("Created Support Tickets")

    for item in st.session_state.support_tickets:

        ticket = item["ticket"]

        st.write("Ticket ID:", ticket["ticket_id"])
        st.write("Issue:", ticket["issue"])
        st.write("Priority:", ticket["priority"])
        st.write("Status:", ticket["status"])
        st.write("Routing:", item["routing"]["message"])

        st.divider()


# Clear chat history
if st.button("Clear Chat History"):

    st.session_state.chat_history = []
    st.experimental_rerun()