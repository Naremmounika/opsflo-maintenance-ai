# Design Decisions – OpsFlo AI Developer Assessment

## 1. Overview

This document explains the major technical decisions made while implementing the Intelligent Maintenance Agent (Task 1) and Maintenance RAG Assistant (Task 4).

The choices prioritize simplicity, modularity, local execution, maintainability, and clear separation of responsibilities.

---

## 2. Python as the Primary Language

**Decision:** Use Python for both applications.

**Reasoning:**
- Strong ecosystem for AI and machine learning integration.
- Libraries for API development, database access, embeddings, and testing.
- Good integration with locally hosted language models.
- Supports rapid development of modular backend applications.

---

## 3. FastAPI for REST APIs

**Decision:** Use FastAPI for both applications.

**Reasoning:**
- Provides request and response validation through Pydantic.
- Automatically generates interactive API documentation.
- Supports clear endpoint organization through routers.
- Provides structured HTTP exception handling.
- Suitable for building lightweight Python backend services.

---

## 4. Ollama for Local LLM Inference

**Decision:** Use Ollama to run language models locally.

**Reasoning:**
- Avoids requiring a paid hosted LLM API.
- Provides a consistent interface for local model inference.
- Allows the same model runtime to be used during development and testing.
- Reduces dependence on external inference services.

**Selected model:** `qwen2.5:3b-instruct`

The model is used for maintenance complaint classification in Task 1 and grounded answer generation in Task 4.

---

## 5. SQLite and SQLAlchemy for Task 1

**Decision:** Use SQLite with SQLAlchemy.

**Reasoning:**
- SQLite provides persistent relational storage without requiring a separate database server.
- SQLAlchemy separates database operations from API logic.
- ORM-based operations improve maintainability.
- The relational structure fits complaint records and their associated classification results.

For the assessment prototype, SQLite provides sufficient persistence without additional infrastructure.

---

## 6. ChromaDB for Task 4

**Decision:** Use ChromaDB as the vector database.

**Reasoning:**
- Supports persistent storage of embeddings and document metadata.
- Provides similarity search over vector representations.
- Integrates with Python-based RAG pipelines.
- Avoids the need to deploy a separate vector database server for this prototype.

The collection uses cosine distance for similarity-based retrieval.

---

## 7. Nomic Embed Text for Embeddings

**Decision:** Use `nomic-embed-text:latest` for document and query embeddings.

**Reasoning:**
- Provides a dedicated embedding model rather than using the generative LLM for vectorization.
- Supports semantic similarity retrieval.
- Runs locally through Ollama.
- Keeps embedding generation independent from answer generation.

The implementation uses:
- `search_document:` prefix for document embeddings.
- `search_query:` prefix for query embeddings.

The returned embedding vectors have 768 dimensions.

---

## 8. Section-Aware Document Chunking

**Decision:** Extract Markdown sections before splitting documents into overlapping chunks.

**Configuration:**
- Chunk size: 900 characters.
- Chunk overlap: 150 characters.

**Reasoning:**
- Smaller chunks provide focused retrieval context.
- Overlap helps preserve information across chunk boundaries.
- Section metadata makes source references more meaningful.
- Avoiding heading-only chunks improves retrieval quality.

The chunking process also preserves source filenames and chunk indexes.

---

## 9. Similarity Threshold Filtering

**Decision:** Apply a configurable similarity threshold of 0.60 after vector retrieval.

**Reasoning:**
- Top-K retrieval alone always returns candidates when the collection is populated, even for unrelated questions.
- Threshold filtering helps reject weak matches.
- It provides an additional safeguard before sending retrieved content to the LLM.
- It enables an abstention response when no sufficiently relevant evidence is available.

The value was selected through experiments using the current maintenance manuals and sample questions.

It is a heuristic and should be recalibrated when the knowledge base changes.

---

## 10. Grounded Generation and Citation Validation

**Decision:** Restrict the generation model to retrieved document context and validate its citations.

**Reasoning:**
- Reduces unsupported answers.
- Makes the response traceable to source documents.
- Helps distinguish grounded responses from abstentions.
- Makes retrieval results available for inspection through the API.

The application verifies that cited source filenames and section headings exist in the retrieved evidence.

This validation does not independently prove that every generated statement is factually supported.

---

## 11. Abstention Instead of Guessing

**Decision:** Return an insufficient-information response when relevant evidence is unavailable.

**Reasoning:**
- A maintenance assistant should not invent procedures or specifications.
- Unrelated questions should not receive fabricated maintenance guidance.
- Returning an explicit abstention is safer than generating an unsupported answer.

The application also abstains when the LLM reports insufficient information despite retrieving relevant chunks.

---

## 12. Modular Project Structure

**Decision:** Separate API routes, schemas, services, database operations, ingestion, embeddings, and retrieval into dedicated modules.

**Reasoning:**
- Keeps responsibilities independent.
- Improves readability and maintainability.
- Makes individual components easier to test.
- Allows services to evolve without unnecessarily changing API routes.

---

## 13. Pytest for Automated Testing

**Decision:** Use Pytest for both applications.

**Reasoning:**
- Supports isolated unit tests.
- Supports API testing through FastAPI's test client.
- Allows dependency and service behavior to be mocked.
- Helps verify validation, successful operations, and failure handling.

The current verified results are:

| Application | Tests Passed |
|---|---:|
| Task 1 – Intelligent Maintenance Agent | 15 |
| Task 4 – Maintenance RAG Assistant | 64 |
| Total | 79 |

---

## 14. Summary

The selected technologies and design decisions aim to provide a modular, testable, locally executable AI backend implementation.

The architecture keeps complaint classification, relational persistence, document ingestion, vector retrieval, and answer generation as distinct responsibilities while maintaining straightforward integration through FastAPI.