# OpsFlo – AI Developer Technical Assessment

This repository contains my implementation of two selected tasks from the OpsFlo AI Developer Technical Assessment.

The project demonstrates practical implementation of AI-powered backend applications using Python, FastAPI, SQL databases, Large Language Models (LLMs), embeddings, and Retrieval-Augmented Generation (RAG).

## Selected Tasks

### Task 1 – Intelligent Maintenance Agent

An AI-powered maintenance complaint classification system that processes natural-language complaints and converts them into structured records.

**Features:**
- Accepts maintenance complaints in natural language.
- Uses an LLM to identify equipment categories: Electrical, Mechanical, Sensor, or Unknown.
- Classifies complaint priority as Low, Medium, or High.
- Generates reasoning for classification decisions.
- Stores structured complaint records in an SQL database.
- Provides REST APIs to create and retrieve complaints.

**Technology Stack:**
- Python
- FastAPI
- Ollama – Qwen2.5 Instruct
- SQLAlchemy
- SQLite
- Pydantic

**Project Location:** `task1-maintenance-agent/`

### Task 4 – Maintenance RAG Assistant

A Retrieval-Augmented Generation application that answers industrial maintenance questions using information retrieved from maintenance manuals.

**Features:**
- Loads and processes Markdown maintenance manuals.
- Extracts document sections and creates overlapping text chunks.
- Generates embeddings using the Nomic embedding model.
- Stores document embeddings and metadata in ChromaDB.
- Retrieves relevant information using cosine similarity.
- Generates context-grounded responses using an LLM.
- Validates generated citations against retrieved documents.
- Abstains when sufficient supporting information is unavailable.
- Returns retrieved chunks, source sections, and similarity scores.
- Includes structured error handling and logging.

**Technology Stack:**
- Python
- FastAPI
- Ollama – Qwen2.5 Instruct
- Nomic Embed Text
- ChromaDB
- Pydantic
- Pytest

**Project Location:** `task4-maintenance-rag/`

## Repository Structure

```text
opsflo-maintenance-ai-assessment/
│
├── task1-maintenance-agent/
│   ├── app/
│   ├── data/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── task4-maintenance-rag/
│   ├── app/
│   ├── data/
│   │   └── maintenance-manuals/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── documentation/
│   ├── architecture.md
│   ├── assumptions.md
│   ├── design-decisions.md
│   └── production-improvements.md
│
├── .gitignore
└── README.md
```

```text
opsflo-maintenance-ai-assessment/
│
├── task1-maintenance-agent/
│   ├── app/
│   ├── data/
│   ├── sample_inputs/
│   ├── sample_outputs/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── task4-maintenance-rag/
│   ├── app/
│   ├── data/
│   │   └── maintenance-manuals/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── documentation/
│   ├── architecture.md
│   ├── assumptions.md
│   ├── design-decisions.md
│   └── production-improvements.md
│
├── scripts/
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11 or later
- Git
- Ollama installed and running
- Required Ollama models downloaded

## Environment Setup

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd opsflo-maintenance-ai-assessment
```

Create a shared virtual environment:

```bash
python -m venv .venv
```

Activate it in Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Install dependencies for Task 1:

```bash
cd task1-maintenance-agent
python -m pip install -r requirements.txt
```

Install dependencies for Task 4:

```bash
cd ../task4-maintenance-rag
python -m pip install -r requirements.txt
```

Both tasks use the shared virtual environment at the repository root.

## Ollama Model Setup

Start Ollama and download the required models:

```bash
ollama pull qwen2.5:3b-instruct
ollama pull nomic-embed-text:latest
```

Verify the installed models:

```bash
ollama list
```

Ollama should be accessible at:

```text
http://localhost:11434
```

## Running the Applications

Refer to the individual task README files for complete setup, execution, and API usage instructions.

### Task 1

From the `task1-maintenance-agent` directory:

```bash
python -m uvicorn app.main:app --reload
```

### Task 4

From the `task4-maintenance-rag` directory, first index the maintenance manuals:

```bash
python -c "from app.ingestion.indexing_service import index_maintenance_knowledge; print(index_maintenance_knowledge())"
```

Then start the API:

```bash
python -m uvicorn app.main:app --reload
```

Both applications use FastAPI and expose interactive API documentation at `/docs` on their respective server ports.

## Testing

Run tests separately from each task directory.

Task 1:

```bash
python -m pytest -v
```

Task 4:

```bash
python -m pytest -v
```

**Latest verified test results:**

| Task | Passing Tests |
|---|---:|
| Task 1 – Intelligent Maintenance Agent | 15 |
| Task 4 – Maintenance RAG Assistant | 64 |
| **Total** | **79** |

## Architecture and Documentation

Additional documentation is available in the `documentation/` directory:

- `architecture.md` – System architecture and application workflows.
- `assumptions.md` – Assumptions made during implementation.
- `design-decisions.md` – Technical choices and their reasoning.
- `production-improvements.md` – Potential improvements for production readiness.

## Key Engineering Considerations

- Modular application structure with separation of responsibilities.
- RESTful API design and request validation.
- Local LLM inference using Ollama.
- Persistent SQL and vector database storage.
- Error handling and input validation.
- Automated tests for core functionality and API behavior.
- Grounded answer generation with an abstention mechanism.

## Limitations

These applications are assessment prototypes. Their models, knowledge bases, retrieval thresholds, and validation mechanisms have not been evaluated to production standards. The RAG citation checks verify source references against retrieved evidence but do not independently guarantee factual correctness.

## Author

**Mounika Narem**  
