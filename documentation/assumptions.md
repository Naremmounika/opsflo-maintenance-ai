# Assumptions – OpsFlo AI Developer Assessment

## 1. Overview

This document describes the assumptions made while implementing the Intelligent Maintenance Agent (Task 1) and Maintenance RAG Assistant (Task 4).

The applications are assessment prototypes intended to demonstrate AI integration, backend development, data persistence, and retrieval-based answer generation.

---

## 2. Task 1 – Intelligent Maintenance Agent

### 2.1 Input Assumptions

- Users submit maintenance complaints as natural-language text.
- Each request contains one primary complaint.
- Complaint descriptions should contain enough information for classification.
- Empty or invalid descriptions are rejected through request validation.
- The application processes one complaint per API request.

### 2.2 Equipment Category Assumptions

The application supports four categories:

| Category | Assumption |
|---|---|
| Electrical | Electrical equipment, wiring, power supply, and connection-related issues |
| Mechanical | Motors, pumps, bearings, vibration, and mechanical equipment |
| Sensor | Sensor faults, inconsistent readings, calibration, and communication issues |
| Unknown | Insufficient information or an issue that cannot be confidently assigned to another category |

The categories are predefined for the assessment. The model is expected to select the most appropriate category based on the complaint.

### 2.3 Priority Assumptions

The application supports three priority levels:

- **Low:** Minor issues with limited operational impact.
- **Medium:** Issues requiring maintenance attention.
- **High:** Serious faults or potential safety risks requiring urgent attention.

The LLM determines priority from the complaint description and provides reasoning.

Priority classification is an AI-generated assessment, not a substitute for a facility's approved safety or escalation policy.

### 2.4 Persistence Assumptions

- SQLite is sufficient for the assessment environment.
- Each complaint is stored as a separate record.
- Stored records include the original description and classification result.
- The database is intended for local prototype execution.

---

## 3. Task 4 – Maintenance RAG Assistant

### 3.1 Knowledge Base Assumptions

- The initial knowledge base contains Markdown maintenance manuals.
- Documents are assumed to contain useful text and meaningful section headings.
- Each source file is treated as an independent maintenance reference.
- The included manuals provide illustrative general maintenance information.
- Manufacturer-specific instructions and facility-approved procedures take precedence over general reference material.

### 3.2 Document Processing Assumptions

- Markdown headings identify meaningful document sections.
- Text is split into chunks using a configured maximum size of 900 characters.
- A 150-character overlap helps retain context between neighboring chunks.
- Source filenames, section headings, and chunk indexes are preserved as metadata.
- The current implementation uses local document files rather than external document repositories.

### 3.3 Embedding Assumptions

- The Nomic embedding model is available through Ollama.
- Document and query embeddings are generated using the same model.
- Document embeddings use the `search_document:` prefix.
- Query embeddings use the `search_query:` prefix.
- Embedding vectors have 768 dimensions.

### 3.4 Retrieval Assumptions

- ChromaDB is used for persistent local vector storage.
- Cosine distance is used to compare query and document embeddings.
- The system retrieves up to five candidate chunks.
- A similarity threshold of 0.60 is used to filter weak matches.
- The threshold is based on initial experiments with the included manuals and sample questions.

The threshold is a heuristic, not a universal measure of answer correctness.

### 3.5 Answer Generation Assumptions

- The Qwen2.5 Instruct model is available through Ollama.
- The LLM receives only the retrieved document context and the user's question.
- The model is instructed not to use unsupported external knowledge.
- Generated answers should cite source filenames and section headings.
- Citations are accepted only when their source and section match retrieved evidence.
- The citation validation checks reference existence but does not independently verify every factual statement.

### 3.6 Abstention Assumptions

The assistant should abstain when:

- No retrieved chunk meets the configured similarity threshold.
- The LLM indicates that the retrieved context is insufficient.
- The question is unrelated to the available maintenance documentation.

The abstention response communicates that the available manuals do not contain enough information to answer reliably.

---

## 4. Environment Assumptions

- Python 3.11 or later is available.
- Ollama is installed and running locally.
- Required Ollama models have been downloaded.
- Dependencies are installed using the task-specific requirements files.
- The applications run independently through their FastAPI entry points.
- The RAG knowledge base is indexed before users submit questions.
- The shared development virtual environment is located at the repository root.

---

## 5. Scope and Limitations

The assessment focuses on demonstrating the selected AI and backend capabilities.

The current implementation does not assume:

- Production-scale concurrent workloads.
- Multi-user authentication or authorization.
- Real-time industrial equipment monitoring.
- Automatic integration with industrial control systems.
- Manufacturer-specific maintenance recommendations unless present in the indexed documents.
- Guaranteed correctness of LLM-generated classifications or answers.
- Complete protection against hallucinations through prompt instructions or citation checks alone.

Human review and approved maintenance procedures remain necessary for operational decisions.

---

## 6. Conclusion

These assumptions define the boundaries of the assessment implementation and help keep its behavior predictable and understandable.

Changes to the knowledge base, classification rules, models, or deployment environment may require additional configuration, evaluation, and testing.