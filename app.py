
import sys
import json
import pandas as pd
import streamlit as st

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO

def create_chat_pdf(chat_history):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "AI Healthcare Assistant - Chat Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 0.3 * inch))

    for message in chat_history:

        role = message.get("role", "").title()
        content = message.get("content", "")

        story.append(
            Paragraph(
                f"<b>{role}:</b>",
                styles["Heading3"]
            )
        )

        safe_content = (
            str(content)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        story.append(
            Paragraph(
                safe_content,
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 0.2 * inch))

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            "Educational information only. "
            "This report is not a medical diagnosis "
            "or treatment recommendation.",
            styles["Italic"]
        )
    )

    document.build(story)

    pdf_data = buffer.getvalue()

    buffer.close()

    return pdf_data
# ==========================================
# PROJECT PATH
# ==========================================

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "src"))

from answer_generator import generate_answer
from document_summarizer import extract_text_from_pdf, summarize_text


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Healthcare AI Assistant",
    page_icon="🏥",
    layout="wide"
)


# ==========================================
# CUSTOM CSS
# ==========================================

css_path = ROOT / "assets" / "style.css"

if css_path.exists():

    with open(css_path, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🏥 Healthcare AI")
st.sidebar.caption("Your Medical Information Assistant")


page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Healthcare Chatbot",
        "Document Summarization",
        "Healthcare Analytics",
        "System Architecture"
    ]
)


st.sidebar.divider()

st.sidebar.info(
    "This application provides educational "
    "healthcare information using a medical "
    "knowledge database."
)


# ==========================================
# HOME PAGE
# ==========================================

if page == "Home":

    st.title("🏥 Healthcare AI Assistant")

    st.write(
        "Welcome to your AI-powered healthcare "
        "information platform."
    )

    st.info(
        "Explore healthcare information, ask questions, "
        "summarize medical documents and view analytics."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Main Modules", "4")

    with col2:
        st.metric("Knowledge Source", "MedlinePlus")

    with col3:
        st.metric("Platform", "Python + Streamlit")

    st.divider()

    st.subheader("Available Features")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 💬 Healthcare Chatbot")
        st.write(
            "Ask healthcare questions and retrieve "
            "relevant information from medical documents."
        )

        st.markdown("### 📄 Document Summarization")
        st.write(
            "Upload PDF documents and generate "
            "short text summaries."
        )

    with col2:
        st.markdown("### 📊 Healthcare Analytics")
        st.write(
            "Explore available medical knowledge "
            "and source information."
        )

        st.markdown("### 📚 Trusted Sources")
        st.write(
            "Access original MedlinePlus information "
            "through source links."
        )


# ==========================================
# HEALTHCARE CHATBOT
# ==========================================

elif page == "Healthcare Chatbot":

    st.title("💬 Advanced Healthcare AI Chatbot")

    st.write(
        "Ask healthcare questions and explore "
        "information from your medical knowledge database."
    )

    st.info(
        "Educational information only. This chatbot "
        "does not provide medical diagnosis or treatment."
    )

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Chat controls
    col1, col2 = st.columns([5, 1])

    with col2:

        if st.button("🗑️ Clear Chat", use_container_width=True):

            st.session_state.chat_history = []
            st.rerun()

    st.divider()

    # Suggested questions
    st.subheader("Suggested Questions")

    suggestions = [
        "What is diabetes?",
        "What are the types of diabetes?",
        "What is gestational diabetes?"
    ]

    suggestion_cols = st.columns(3)

    for i, suggestion in enumerate(suggestions):

        with suggestion_cols[i]:

            if st.button(
                suggestion,
                key=f"suggestion_{i}",
                use_container_width=True
            ):

                st.session_state.pending_question = suggestion

    # Display previous conversation
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":

                for source in message.get("sources", []):

                    st.markdown(
                        f"**{source.get('title', 'Medical Source')}**"
                    )

                    st.caption(
                        source.get(
                            "publisher",
                            "Publisher unavailable"
                        )
                    )

                    if source.get("url"):

                        st.markdown(
                            f"[Read original information]({source['url']})"
                        )

    # Chat input
    question = st.chat_input(
        "Ask your healthcare question..."
    )

    # Handle suggested question
    if "pending_question" in st.session_state:

        question = st.session_state.pop("pending_question")

    # Process new question
    if question:

        # Save user message
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        # Display user message
        with st.chat_message("user"):
            st.markdown(question)

        # Generate assistant response
        with st.chat_message("assistant"):

            with st.spinner("Searching medical information..."):

                try:

                    response = generate_answer(
    question,
    chat_history=st.session_state.chat_history
)

                    answer = response.get(
                        "answer",
                        "No answer could be generated."
                    )

                    sources = response.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        st.markdown("### Trusted Sources")

                        for source in sources:

                            st.markdown(
                                f"**{source.get('title', 'Medical Source')}**"
                            )

                            st.caption(
                                source.get(
                                    "publisher",
                                    "Publisher unavailable"
                                )
                            )

                            if source.get("url"):

                                st.markdown(
                                    f"[Read original information]({source['url']})"
                                )

                    # Save assistant response
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except Exception as error:

                    error_message = (
                        f"Unable to generate answer: {error}"
                    )

                    st.error(error_message)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": error_message,
                        "sources": []
                    })


    # ==========================================
    # DOWNLOAD CHAT HISTORY
    # ==========================================

    st.divider()

    st.subheader("Export Conversation")

    if st.session_state.chat_history:

        conversation_text = ""

        for message in st.session_state.chat_history:

            role = message["role"].upper()

            conversation_text += (
                f"\n{role}:\n{message['content']}\n"
            )

            if message["role"] == "assistant":

                for source in message.get("sources", []):

                    conversation_text += (
                        f"Source: {source.get('title', 'Medical Source')}\n"
                    )

                    conversation_text += (
                        f"Publisher: {source.get('publisher', 'Unknown')}\n"
                    )

                    conversation_text += (
                        f"URL: {source.get('url', 'Unavailable')}\n"
                    )

        st.download_button(
            label="📥 Download Chat History",
            data=conversation_text,
            file_name="healthcare_chat_history.txt",
            mime="text/plain",
            use_container_width=True
        )

    else:

        st.info("Start a conversation to download chat history.")

    # ==========================================
    # PDF CHAT REPORT DOWNLOAD
    # ==========================================

    st.divider()

    st.subheader("📄 Download Chat Report")

    if st.session_state.chat_history:

        pdf_file = create_chat_pdf(
            st.session_state.chat_history
        )

        st.download_button(
            label="📥 Download PDF Report",
            data=pdf_file,
            file_name="healthcare_chat_report.pdf",
            mime="application/pdf"
        )

    else:

        st.info(
            "Ask a question first to generate your PDF report."
        )
    # ==========================================
    # CHATBOT FEEDBACK SYSTEM
    # ==========================================

    st.divider()

    st.subheader("⭐ Rate Your Chatbot Experience")

    if "chat_feedback" not in st.session_state:
        st.session_state.chat_feedback = {}

    if st.session_state.chat_history:

        for i, message in enumerate(st.session_state.chat_history):

            if message["role"] == "assistant":

                st.write(f"Response {i // 2 + 1}")

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "👍 Helpful",
                        key=f"helpful_{i}"
                    ):

                        st.session_state.chat_feedback[i] = "Helpful"

                        st.success("Thank you for your feedback!")

                with col2:

                    if st.button(
                        "👎 Not Helpful",
                        key=f"not_helpful_{i}"
                    ):

                        st.session_state.chat_feedback[i] = "Not Helpful"

                        st.info("Thank you. We will use this feedback to improve.")

                if i in st.session_state.chat_feedback:

                    st.caption(
                        f"Your rating: {st.session_state.chat_feedback[i]}"
                    )

    else:

        st.info("Ask a question first to rate a chatbot response.")

# ==========================================
# DOCUMENT SUMMARIZATION
# ==========================================

elif page == "Document Summarization":

    st.title("📄 Medical Document Summarization")

    st.write(
        "Upload medical PDF documents, extract their text, "
        "generate summaries and review your document history."
    )

    # Initialize document history
    if "document_history" not in st.session_state:
        st.session_state.document_history = []

    st.subheader("📤 Upload Medical Document")

    uploaded_file = st.file_uploader(
        "Upload your PDF document",
        type=["pdf"]
    )

    if uploaded_file:

        with st.spinner("Extracting document text..."):

            try:

                extracted_text = extract_text_from_pdf(
                    uploaded_file
                )

                if extracted_text:

                    st.success(
                        "PDF text extracted successfully!"
                    )

                    summary = summarize_text(extracted_text)

                    st.subheader("📋 Document Summary")

                    st.write(summary)

                    # Avoid adding the same upload repeatedly
                    file_id = (
                        uploaded_file.name,
                        len(extracted_text),
                        summary
                    )

                    existing_ids = [
                        item["file_id"]
                        for item in st.session_state.document_history
                    ]

                    if file_id not in existing_ids:

                        st.session_state.document_history.append({
                            "file_id": file_id,
                            "filename": uploaded_file.name,
                            "summary": summary,
                            "text": extracted_text
                        })

                    st.divider()

                    st.subheader("📖 Full Extracted Text")

                    with st.expander("View document text"):

                        st.text(extracted_text)

                    st.download_button(
                        "📥 Download Summary",
                        data=summary,
                        file_name="medical_summary.txt",
                        mime="text/plain",
                        key="download_current_summary"
                    )

                else:

                    st.warning(
                        "No readable text was found in this PDF."
                    )

            except Exception as error:

                st.error(
                    f"Unable to process PDF: {error}"
                )

    # Document history
    st.divider()

    st.subheader("🗂️ Document Processing History")

    history = st.session_state.document_history

    st.metric(
        "Documents Processed",
        len(history)
    )

    if history:

        for index, document in enumerate(history):

            with st.expander(
                f"📄 {document['filename']}"
            ):

                st.write("**Generated Summary:**")

                st.write(document["summary"])

                st.download_button(
                    "Download This Summary",
                    data=document["summary"],
                    file_name=f"summary_{index + 1}.txt",
                    mime="text/plain",
                    key=f"history_download_{index}"
                )

        if st.button("🗑️ Clear Document History"):

            st.session_state.document_history = []

            st.success("Document history cleared.")

            st.rerun()

    else:

        st.info(
            "No documents processed yet. Upload a PDF to get started."
        )

# ==========================================
# HEALTHCARE ANALYTICS
# ==========================================

    
elif page == "Healthcare Analytics":

    st.title("📊 Healthcare Knowledge Analytics")

    st.markdown(
        "Explore the medical knowledge database, "
        "healthcare topics, publishers and data records."
    )

    metadata_path = (
        ROOT / "database" / "vector_store" / "metadata.json"
    )

    if metadata_path.exists():

        with open(
            metadata_path,
            "r",
            encoding="utf-8"
        ) as file:

            metadata = json.load(file)

        df = pd.DataFrame(metadata)

        # Clean database columns
        if not df.empty:

            for column in ["title", "publisher", "topic", "source"]:
                if column in df.columns:
                    df[column] = (
                        df[column]
                        .fillna("Unknown")
                        .astype(str)
                    )

        st.subheader("📌 Database Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Records",
                len(df)
            )

        with col2:
            publisher_count = (
                df["publisher"].nunique()
                if "publisher" in df.columns else 0
            )

            st.metric(
                "Trusted Publishers",
                publisher_count
            )

        with col3:
            topic_count = (
                df["topic"].nunique()
                if "topic" in df.columns else
                df["title"].nunique()
                if "title" in df.columns else 0
            )

            st.metric(
                "Healthcare Topics",
                topic_count
            )

        with col4:
            source_count = (
                df["source"].nunique()
                if "source" in df.columns else 0
            )

            st.metric(
                "Unique Sources",
                source_count
            )

        st.divider()

        # Healthcare topic distribution
        st.subheader("📈 Healthcare Topic Distribution")

        topic_column = (
            "topic" if "topic" in df.columns
            else "title" if "title" in df.columns
            else None
        )

        if topic_column:

            topic_counts = (
                df[topic_column]
                .value_counts()
                .reset_index()
            )

            topic_counts.columns = [
                "Healthcare Topic",
                "Record Count"
            ]

            st.bar_chart(
                topic_counts.set_index("Healthcare Topic")
            )

            st.dataframe(
                topic_counts,
                use_container_width=True
            )

        else:
            st.info("No topic information is available.")

        st.divider()

        # Publisher distribution
        st.subheader("🏥 Publisher Distribution")

        if "publisher" in df.columns:

            publisher_counts = (
                df["publisher"]
                .value_counts()
                .reset_index()
            )

            publisher_counts.columns = [
                "Publisher",
                "Record Count"
            ]

            st.bar_chart(
                publisher_counts.set_index("Publisher")
            )

            st.dataframe(
                publisher_counts,
                use_container_width=True
            )

        st.divider()

        # Search medical records
        
        # Advanced medical knowledge search and filters
        st.subheader("🔍 Advanced Medical Knowledge Search")

        col1, col2 = st.columns(2)

        with col1:

            search_text = st.text_input(
                "Search by medical topic or keyword"
            )

        with col2:

            if "publisher" in df.columns:

                publishers = sorted(
                    df["publisher"].dropna().unique().tolist()
                )

                selected_publisher = st.selectbox(
                    "Filter by Publisher",
                    ["All Publishers"] + publishers
                )

            else:
                selected_publisher = "All Publishers"

        if topic_column:

            topics = sorted(
                df[topic_column].dropna().unique().tolist()
            )

            selected_topic = st.selectbox(
                "Filter by Healthcare Topic",
                ["All Topics"] + topics
            )

        else:
            selected_topic = "All Topics"

        # Apply filters
        filtered_df = df.copy()

        if search_text:

            searchable_columns = [
                column for column in [
                    "title",
                    "topic",
                    "publisher",
                    "content"
                ]
                if column in filtered_df.columns
            ]

            mask = pd.Series(
                False,
                index=filtered_df.index
            )

            for column in searchable_columns:

                mask = mask | filtered_df[column].astype(
                    str
                ).str.contains(
                    search_text,
                    case=False,
                    na=False,
                    regex=False
                )

            filtered_df = filtered_df[mask]

        if selected_publisher != "All Publishers":

            filtered_df = filtered_df[
                filtered_df["publisher"] == selected_publisher
            ]

        if selected_topic != "All Topics" and topic_column:

            filtered_df = filtered_df[
                filtered_df[topic_column] == selected_topic
            ]

        st.write(
            f"Matching records: {len(filtered_df)}"
        )

        st.dataframe(
            filtered_df,
            use_container_width=True
        )

        # Download filtered results
        filtered_csv = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Filtered Records",
            data=filtered_csv,
            file_name="filtered_healthcare_records.csv",
            mime="text/csv"
        )

        # Complete database records
        st.subheader("📚 Medical Knowledge Records")

        st.dataframe(
            df,
            use_container_width=True
        )

        # CSV download
        csv_data = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Analytics CSV",
            data=csv_data,
            file_name="healthcare_analytics.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "Medical knowledge metadata file was not found."
        )
   


# ==========================================
# SYSTEM ARCHITECTURE
# ==========================================

elif page == "System Architecture":

    st.title("🏗️ System Architecture")

    st.write(
        "Understand how the Healthcare AI Assistant works."
    )

    st.subheader("Application Workflow")

    st.markdown("""
    **1. User Interface**
    - Streamlit provides the web interface.

    **2. Healthcare Chatbot**
    - Accepts healthcare questions.
    - Retrieves information using BM25-style keyword ranking.
    - Generates extractive answers.
    - Displays trusted medical sources.

    **3. Document Summarization**
    - Accepts PDF uploads.
    - Extracts text using PyPDF.
    - Generates extractive summaries.

    **4. Healthcare Analytics**
    - Reads metadata.json.
    - Displays healthcare statistics.
    - Provides charts, filters and data exports.
    """)

    st.info(
        "All healthcare information is provided for educational purposes only."
    )

st.subheader("System Architecture Diagram")

st.image(
    "assets/architecture.png",
    caption="Architecture of AI Healthcare Assistant",
    use_container_width=True
)
# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:10px;">
        <b>AI Healthcare Assistant</b><br>
        Powered by Python and Streamlit<br>
        <small>
        For educational purposes only.
        Not a substitute for professional medical advice.
        </small>
    </div>
    """,
    unsafe_allow_html=True
)
