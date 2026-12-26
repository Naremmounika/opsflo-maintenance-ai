# OpsFlo Maintenance RAG Assistant

An AI-powered industrial maintenance assistant that answers technical questions using information retrieved from maintenance manuals.

This project implements a Retrieval-Augmented Generation (RAG) pipeline using Python, FastAPI, Ollama, Nomic embeddings, and ChromaDB.

## Features

- Loads industrial maintenance manuals in Markdown format.
- Extracts document sections and splits content into overlapping chunks.
- Generates embeddings using the Nomic embedding model.
- Stores document chunks and embeddings in ChromaDB.
- Retrieves relevant information using cosine similarity.
- Generates answers using the Qwen2.5 Instruct model.
- Restricts answers to retrieved maintenance documentation.
- Validates generated source citations against retrieved evidence.
- Abstains when relevant documentation is unavailable.
- Returns retrieved chunks, source sections, and similarity scores through the API.
- Provides structured error handling and application logging.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| API | FastAPI |
| LLM | Qwen2.5 3B Instruct |
| Embedding Model | Nomic Embed Text |
| Vector Database | ChromaDB |
| LLM Runtime | Ollama |
| Validation | Pydantic |
| Testing | Pytest |

## Project Structure

```text
task4-maintenance-rag/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   └── config.py
│   ├── embeddings/
│   │   └── embedding_service.py
│   ├── ingestion/
│   │   ├── document_loader.py
│   │   └── indexing_service.py
│   ├── retrieval/
│   │   ├── retrieval_service.py
│   │   └── vector_store.py
│   ├── schemas/
│   │   └── rag_schemas.py
│   ├── services/
│   │   └── generation_service.py
│   └── main.py
├── data/
│   ├── maintenance-manuals/
│   └── chroma_db/
├── tests/
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11 or later
- Ollama installed and running
- Git

## Setup Instructions

### 1. Navigate to the project

```bash
cd task4-maintenance-rag
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows Git Bash:

```bash
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download Ollama models

Install and start Ollama, then run:

```bash
ollama pull qwen2.5:3b-instruct
ollama pull nomic-embed-text:latest
```

Verify the models:

```bash
ollama list
```

Ensure Ollama is accessible at:

```text
http://localhost:11434
```

## Index Maintenance Documents

Run the indexing pipeline from the `task4-maintenance-rag` directory:

```bash
python -c "from app.ingestion.indexing_service import index_maintenance_knowledge; print(index_maintenance_knowledge())"
```

The indexing process:

1. Loads all Markdown maintenance manuals.
2. Extracts meaningful sections.
3. Splits documents into overlapping chunks.
4. Generates document embeddings.
5. Stores the chunks, metadata, and embeddings in ChromaDB.

The vector database is persisted locally under `data/chroma_db/`.

## Run the API

Start the FastAPI application:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## API Usage

### Ask a maintenance question

**Endpoint**

```http
POST /api/v1/ask
```

**Request**

```json
{
  "question": "Why does an industrial electric motor overheat, and what maintenance checks should be performed?"
}
```

**Example response**

```json
{
  "question": "Why does an industrial electric motor overheat?",
  "answer": "An industrial electric motor may overheat due to overloading, blocked ventilation, worn bearings, incorrect supply voltage, or poor electrical connections. Recommended checks include inspecting ventilation, reviewing operating records, and verifying the motor load against its rated capacity.",
  "is_grounded": true,
  "sources": [
    {
      "source": "electric-motor-maintenance.md",
      "section": "2.1 Motor Overheating"
    }
  ],
  "retrieved_chunks": []
}
```

The response above is an illustrative example. Actual answers and retrieved chunks depend on the question and indexed documents.

### Out-of-scope question

**Request**

```json
{
  "question": "How do I bake a chocolate cake?"
}
```

**Expected behavior**

```json
{
  "question": "How do I bake a chocolate cake?",
  "answer": "I don't have enough information in the maintenance manuals to answer this question reliably.",
  "is_grounded": false,
  "sources": [],
  "retrieved_chunks": []
}
```

The assistant abstains when no relevant maintenance evidence is retrieved.

## RAG Pipeline

```text
Maintenance Manuals
        |
        v
Document Loading
        |
        v
Section Extraction
        |
        v
Text Chunking
        |
        v
Document Embeddings
        |
        v
ChromaDB Vector Store

User Question
        |
        v
Query Embedding
        |
        v
Similarity Search
        |
        v
Relevance Threshold Filtering
        |
        v
Retrieved Context
        |
        v
Qwen2.5 LLM
        |
        v
Citation Validation
        |
        v
Grounded Answer / Abstention
```

## Retrieval and Grounding

- Uses cosine similarity for vector search.
- Retrieves up to five candidate chunks.
- Applies a configurable similarity threshold of 0.60.
- Passes relevant chunks to the LLM as context.
- Validates citations against the retrieved source filename and section.
- Abstains when no relevant chunks are found or the LLM reports insufficient information.

The similarity threshold is an empirical configuration based on the included maintenance manuals and evaluation questions. It may require recalibration for a different knowledge base.

## Run Tests

Run all tests:

```bash
python -m pytest -v
```

The current implementation has **64 passing automated tests** covering:

- API endpoints and request validation.
- Document loading and chunking.
- Embedding generation and error handling.
- Vector database indexing and retrieval.
- Similarity filtering.
- Grounded generation, citations, and abstention.
- Service failure handling.

## Design Considerations and Limitations

- The system uses locally hosted Ollama models, avoiding dependence on paid hosted LLM APIs.
- ChromaDB provides persistent local vector storage.
- The current knowledge base contains four illustrative Markdown maintenance manuals.
- The similarity threshold is heuristic and should be evaluated when adding new documents.
- Citation validation checks whether cited sources and sections exist in retrieved evidence; it does not independently prove every generated statement.
- The system is designed as an assessment prototype, not a replacement for qualified maintenance personnel or approved safety procedures.

## Future Improvements

- Add PDF and DOCX document ingestion.
- Introduce hybrid search combining keyword and vector retrieval.
- Add reranking for improved retrieval relevance.
- Implement stronger factuality and citation verification.
- Add authentication and role-based access control.
- Add monitoring, tracing, and evaluation datasets.
- Deploy the API and vector database using production infrastructure.

