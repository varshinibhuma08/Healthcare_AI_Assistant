# Healthcare AI Assistant

## 1. Project Overview
Healthcare AI Assistant is a Python-based web application that provides healthcare-related information using a Retrieval-Augmented Generation (RAG)-style pipeline.

It retrieves relevant information from a medical knowledge database and presents answers with trusted source links.

## 2. Objectives
- Provide access to healthcare information.
- Retrieve relevant medical knowledge.
- Display trusted information sources.
- Summarize uploaded PDF documents.
- Visualize medical knowledge through an analytics dashboard.

## 3. Technologies Used
- Python
- Streamlit
- Pandas and NumPy
- Scikit-learn
- FAISS
- TF-IDF
- PyPDF

## 4. Dataset
The project uses healthcare information collected from MedlinePlus, a service of the National Library of Medicine.

Topics include:
- Diabetes
- Asthma
- Anemia
- Heart Health
- Nutrition

## 5. Main Features

### Healthcare Chatbot
Accepts healthcare questions and retrieves relevant information with trusted source links.

### PDF Document Summarization
Extracts text from uploaded PDF documents and generates a basic extractive summary.

### Analytics Dashboard
Displays medical knowledge statistics, topic distribution, publisher information, and database records.

## 6. Project Workflow
1. Collect medical information.
2. Preprocess and clean the text.
3. Divide documents into smaller chunks.
4. Convert text into TF-IDF vectors.
5. Store vectors in FAISS.
6. Retrieve relevant information based on user questions.
7. Generate an extractive answer using retrieved content.
8. Display answers and trusted sources through Streamlit.

## 7. How to Run

Open the project folder in VS Code and run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## 8. Limitations
- Answers depend on the available medical knowledge database.
- The current answer generator uses extractive sentence selection, not a large language model.
- PDF summaries use basic sentence extraction.
- The application is for educational information only and does not replace professional medical advice.

## 9. Future Enhancements
- Integrate advanced language models.
- Improve semantic search.
- Support more medical datasets.
- Improve document summarization.
- Add user authentication and chat history.

## 10. Conclusion
Healthcare AI Assistant demonstrates how information retrieval, text processing, vector search, and Streamlit can be combined to build an interactive healthcare information application.