# Task 4 – Maintenance RAG Assistant

An AI-powered industrial maintenance knowledge assistant built using Python, FastAPI, Google Gemini, and ChromaDB.

The application uses Retrieval-Augmented Generation (RAG) to answer maintenance-related questions using information retrieved from maintenance manuals.

## Live Deployment

- **Application:** https://opsflo-maintenance-ai-1.onrender.com/
- **Swagger API Documentation:** https://opsflo-maintenance-ai-1.onrender.com/docs
- **Health Check:** https://opsflo-maintenance-ai-1.onrender.com/health

## Overview

The Maintenance RAG Assistant helps users retrieve relevant information from industrial maintenance documentation.

Instead of generating answers from general model knowledge, the application retrieves relevant document chunks and supplies them as context to Gemini.

The generated response includes source citations so users can identify the maintenance manual and section supporting the answer.

When the available documents do not contain sufficient information, the application abstains rather than generating an unsupported answer.

## Features

- Loads maintenance manuals from Markdown files.
- Extracts document content and section metadata.
- Splits documents into smaller overlapping chunks.
- Generates document embeddings using Gemini.
- Stores embeddings and metadata in ChromaDB.
- Performs semantic similarity search.
- Retrieves relevant maintenance information for user questions.
- Generates context-grounded answers using Gemini.
- Validates citations against retrieved document sources.
- Supports insufficient-information handling.
- Exposes functionality through FastAPI REST endpoints.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| Google Gemini | Answer generation |
| Gemini 2.5 Flash | Generative AI model |
| Gemini Embedding 001 | Text embeddings |
| ChromaDB | Vector database |
| Pydantic | Data validation |
| Pytest | Automated testing |

## Architecture

The application follows a modular RAG architecture.

### 1. Document Ingestion

- Loads maintenance manuals from the document directory.
- Extracts document text.
- Identifies section headings.
- Preserves source filenames and metadata.

### 2. Text Chunking

- Divides large documents into smaller chunks.
- Uses overlapping content to preserve context between chunks.
- Maintains source and section information for each chunk.

### 3. Embedding Generation

- Uses Google's Gemini embedding model.
- Generates embeddings for maintenance document chunks.
- Generates query embeddings when users submit questions.
- Uses retrieval-specific task types for document and query embeddings.

### 4. Vector Storage

- Stores document embeddings in ChromaDB.
- Maintains associated text and metadata.
- Supports semantic similarity-based retrieval.

### 5. Retrieval

- Converts the user's question into an embedding.
- Searches ChromaDB for relevant document chunks.
- Returns matching content with source information.

### 6. Answer Generation

- Passes the retrieved document context to Gemini.
- Instructs the model to answer only using the provided context.
- Generates a structured response containing the answer and citations.
- Validates citations against the retrieved source sections.
- Returns an abstention response when information is insufficient.

## RAG Workflow

```text
Maintenance Manuals
        |
        v
Document Loading
        |
        v
Text Chunking
        |
        v
Gemini Embeddings
        |
        v
ChromaDB Vector Storage
        |
        |
User Question
        |
        v
Query Embedding
        |
        v
Semantic Retrieval
        |
        v
Relevant Document Chunks
        |
        v
Gemini Answer Generation
        |
        v
Citation Validation
        |
        v
Grounded Answer / Abstention
```

## Knowledge Base

The application uses maintenance documentation covering:

- Electric motor maintenance
- Industrial pump maintenance
- Industrial sensor maintenance
- Electrical safety and preventive maintenance

Each document is divided into chunks while preserving its source filename and section metadata.

## Example Usage

Submit a maintenance-related question through the API.

**Example question:**

```text
What should be checked when an electric motor overheats?
```

The application:

1. Generates an embedding for the question.
2. Retrieves relevant chunks from ChromaDB.
3. Sends the retrieved context to Gemini.
4. Generates an answer based on the maintenance manuals.
5. Returns the answer with validated source citations.

The response is grounded in the retrieved documentation.

### Insufficient Information Handling

If a question is unrelated to industrial maintenance or the retrieved documents do not contain sufficient information, the application returns:

```text
I don't have enough information in the maintenance manuals to answer this question reliably.
```

This helps prevent unsupported or fabricated maintenance instructions.

## Project Structure

```text
task4-maintenance-rag/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── embeddings/
│   ├── ingestion/
│   ├── retrieval/
│   ├── services/
│   └── main.py
│
├── data/
│   ├── maintenance-manuals/
│   └── chroma_db/
│
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

The generated ChromaDB directory is application data and does not need to be committed to Git if it is rebuilt from the source manuals.

## Prerequisites

- Python 3.11 or later
- Google Gemini API key

Generate an API key through Google AI Studio:

https://aistudio.google.com/apikey

## Local Installation

Navigate to the project directory:

```bash
cd task4-maintenance-rag
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your actual API key.

## Run the Application

```bash
uvicorn app.main:app --reload
```

The application runs at:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

The health endpoint reports the vector database status, indexed chunk count, and configured Gemini models.

Ensure the maintenance documents have been ingested and indexed before testing question-answering functionality.

## Running Tests

Execute the test suite:

```bash
python -m pytest -v
```

**Test result:** 64 tests passed.

## Deployment

The application is deployed as a Render Web Service.

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Configure the following environment variable in Render:

```text
GEMINI_API_KEY
```

The API key must be stored securely in the service environment, not in source code.

## Design Considerations

- Separates ingestion, embedding, retrieval, and generation responsibilities.
- Uses overlapping chunks to retain document context.
- Preserves document metadata for traceable citations.
- Uses Gemini embeddings for semantic retrieval.
- Restricts answer generation to retrieved maintenance documentation.
- Validates generated citations against retrieved sources.
- Includes an abstention mechanism for insufficient information.
- Uses automated tests to validate core functionality.

## Future Improvements

- Use persistent managed vector storage for production deployments.
- Implement incremental document ingestion and re-indexing.
- Add retrieval evaluation metrics such as precision and recall.
- Introduce answer quality and faithfulness evaluation.
- Add authentication and API rate limiting.
- Implement centralized logging and monitoring.
- Add support for PDF and other document formats.
- Introduce background processing for large document collections.

## Author

**Mounika Narem**

GitHub: https://github.com/Naremmounika

LinkedIn: https://linkedin.com/in/mounika-narem/