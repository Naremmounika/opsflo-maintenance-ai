# System Architecture – OpsFlo AI Developer Assessment

## 1. Overview

The OpsFlo assessment implementation consists of two independent Python applications:

1. **Intelligent Maintenance Agent (Task 1):** Processes natural-language maintenance complaints, classifies them using an LLM, and stores structured results in an SQL database.
2. **Maintenance RAG Assistant (Task 4):** Retrieves relevant information from maintenance manuals and generates answers grounded in the retrieved documentation.

Both applications use FastAPI for REST API development and Ollama for locally hosted language models.

The applications are independently executable and maintain separate responsibilities.

---

## 2. Task 1 – Intelligent Maintenance Agent

### 2.1 Architecture

The application follows a layered architecture:

- **API Layer:** Accepts HTTP requests and exposes complaint management endpoints.
- **Validation Layer:** Validates incoming complaint descriptions and structured classification results.
- **AI Processing Layer:** Uses an LLM to determine equipment category, priority, and reasoning.
- **Persistence Layer:** Stores classified complaints using SQLAlchemy.
- **Database:** SQLite provides persistent relational storage.

### 2.2 Processing Workflow

```text
User
 |
 | Maintenance complaint
 v
FastAPI Endpoint
 |
 v
Request Validation
 |
 v
LLM Classification Service
 |
 |-- Equipment Category
 |-- Priority
 |-- Reasoning
 |
 v
Structured Response Validation
 |
 v
SQLAlchemy Repository
 |
 v
SQLite Database
 |
 v
API Response
```

### 2.3 Classification Logic

The application accepts natural-language maintenance complaints and classifies them into the following categories:

| Category | Description |
|---|---|
| Electrical | Electrical supply, wiring, connections, and related faults |
| Mechanical | Motors, pumps, bearings, vibration, and mechanical faults |
| Sensor | Sensor readings, calibration, and communication issues |
| Unknown | Complaints that cannot be confidently assigned to another category |

Priority classification:

| Priority | Meaning |
|---|---|
| Low | Minor issue with limited operational impact |
| Medium | Issue requiring maintenance attention |
| High | Serious issue or potential safety risk requiring urgent attention |

The LLM also generates a short explanation supporting its classification.

This is implemented as a single LLM-powered decision workflow, not as multiple independent AI agents.

### 2.4 Data Persistence

After classification, the application stores the complaint in SQLite through SQLAlchemy.

The stored information includes:

- Complaint ID
- Original complaint description
- Equipment category
- Priority
- Classification reasoning
- Creation timestamp

The application exposes endpoints for creating complaints and retrieving stored complaint records.

---

## 3. Task 4 – Maintenance RAG Assistant

### 3.1 Architecture

The RAG application separates document ingestion, embedding generation, retrieval, and answer generation.

Its main components are:

- **Document Loader:** Reads Markdown maintenance manuals.
- **Chunking Service:** Extracts sections and splits content into overlapping chunks.
- **Embedding Service:** Generates document and query embeddings using Nomic Embed Text.
- **Vector Store:** Persists document vectors and metadata in ChromaDB.
- **Retrieval Service:** Finds relevant chunks using cosine similarity and a relevance threshold.
- **Generation Service:** Uses Qwen2.5 Instruct to generate answers from retrieved context.
- **API Layer:** Exposes the question-answering endpoint through FastAPI.

### 3.2 Document Ingestion Workflow

```text
Maintenance Manuals
        |
        v
Markdown Document Loader
        |
        v
Section Extraction
        |
        v
Text Chunking
        |
        v
Document Embedding Generation
        |
        v
ChromaDB Vector Store
```

The ingestion process:

1. Reads Markdown files from the maintenance manuals directory.
2. Extracts meaningful sections while preserving headings.
3. Divides content into overlapping chunks.
4. Generates embeddings for each chunk.
5. Stores chunk content, embeddings, and metadata in ChromaDB.

Each chunk maintains metadata such as its source filename, section, and chunk index.

### 3.3 Question Answering Workflow

```text
User Question
      |
      v
FastAPI /api/v1/ask
      |
      v
Query Embedding Generation
      |
      v
ChromaDB Similarity Search
      |
      v
Top-K Candidate Chunks
      |
      v
Similarity Threshold Filtering
      |
      +----------------------+
      |                      |
 Relevant Chunks       No Relevant Chunks
      |                      |
      v                      v
LLM Answer Generation    Abstention Response
      |
      v
Citation Validation
      |
      v
Grounded API Response
```

### 3.4 Retrieval Strategy

The application uses vector similarity search to identify maintenance information relevant to the user's question.

Current configuration:

| Parameter | Value |
|---|---:|
| Chunk size | 900 characters |
| Chunk overlap | 150 characters |
| Maximum retrieved candidates | 5 |
| Similarity threshold | 0.60 |
| Embedding model | nomic-embed-text:latest |
| Embedding dimensions | 768 |
| Vector database | ChromaDB |

Only chunks meeting the configured similarity threshold are passed to the generation service.

The threshold is an empirical configuration based on the current manuals and evaluation questions. It is not a universal relevance guarantee.

### 3.5 Grounded Answer Generation

The generation service uses Qwen2.5 Instruct through Ollama.

The model receives:

- The original question.
- Retrieved maintenance document content.
- Source filenames and section headings.
- Instructions restricting answers to the supplied context.

The model returns structured JSON containing:

- Generated answer.
- Insufficient-information indicator.
- Source citations.

The application validates citations against the retrieved source filename and section metadata.

If retrieval finds no relevant evidence, the application abstains without invoking the answer-generation LLM.

If the LLM reports insufficient information, the application also returns an abstention response.

Citation validation confirms that references exist in the retrieved evidence; it does not independently verify every factual statement in the generated answer.

### 3.6 API Response

The question-answering endpoint is:

`POST /api/v1/ask`

The response contains:

- Original question.
- Generated answer.
- Grounding status.
- Validated source references.
- Retrieved document chunks.
- Similarity scores.

This makes the retrieval process visible and supports debugging and evaluation.

---

## 4. Technology Architecture

| Layer | Task 1 | Task 4 |
|---|---|---|
| Programming language | Python | Python |
| API framework | FastAPI | FastAPI |
| LLM | Qwen2.5 Instruct | Qwen2.5 Instruct |
| AI runtime | Ollama | Ollama |
| Database | SQLite | ChromaDB |
| ORM / validation | SQLAlchemy / Pydantic | Pydantic |
| Embeddings | Not required | Nomic Embed Text |
| Testing | Pytest | Pytest |

---

## 5. Application Execution

Both applications are independently executable.

- Task 1 starts through its FastAPI application entry point.
- Task 4 requires maintenance document indexing before question answering, followed by starting its FastAPI application.

Ollama provides local model inference for both applications.

The applications use a shared Python virtual environment at the repository root during development, while maintaining separate dependency requirement files.

---

## 6. Reliability and Error Handling

The implementations include:

- Request validation.
- Input validation.
- Structured exception handling.
- Database operation error handling.
- LLM and embedding service error handling.
- Relevance filtering and abstention.
- Automated unit and API tests.

Task 4 returns appropriate service-unavailable responses for recognized generation, embedding, vector database, and knowledge-base failures.

---

## 7. Current Scope

The implementation is an assessment prototype designed to demonstrate AI integration, backend development, database persistence, retrieval, and grounded generation.

It uses locally hosted models and a limited set of illustrative maintenance manuals.

Production deployment would require additional security, monitoring, evaluation, scaling, and operational controls.