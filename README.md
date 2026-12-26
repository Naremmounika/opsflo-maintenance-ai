# OpsFlo – AI Developer Technical Assessment

This repository contains my solutions for the OpsFlo AI Developer Technical Assessment. It includes two AI-powered applications built using Python, FastAPI, and Google's Gemini API.

## Applications

### Task 1 – Intelligent Maintenance Agent

**Live Application:** https://opsflo-maintenance-ai.onrender.com/

An AI-powered maintenance complaint classification API that analyzes industrial maintenance complaints and categorizes them based on their issue type and priority.

**Key Features**
- Accepts maintenance complaints through a REST API.
- Uses Google Gemini to classify maintenance issues.
- Identifies the maintenance category and priority.
- Generates reasoning for the classification.
- Validates structured AI responses.
- Stores complaint records using SQLAlchemy and SQLite.
- Provides API documentation through Swagger UI.

**Technology Stack**
- Python
- FastAPI
- Google Gemini API (`gemini-2.5-flash`)
- SQLAlchemy
- SQLite
- Pydantic
- Pytest

### Task 4 – Maintenance RAG Assistant

**Live Application:** https://opsflo-maintenance-ai-1.onrender.com/

An AI-powered Retrieval-Augmented Generation (RAG) application that answers industrial maintenance questions using a collection of maintenance manuals.

**Key Features**
- Loads maintenance knowledge from Markdown documents.
- Splits documents into smaller chunks with overlapping content.
- Preserves source filenames and section metadata.
- Generates document embeddings using Gemini.
- Stores and searches vector embeddings using ChromaDB.
- Retrieves relevant document chunks based on user questions.
- Generates answers grounded in retrieved maintenance information.
- Provides source citations for generated answers.
- Abstains when the available documents do not contain sufficient information.
- Exposes REST API endpoints through FastAPI.

**Knowledge Base**

The knowledge base contains four maintenance manuals covering:
- Electric motor maintenance
- Industrial pump maintenance
- Industrial sensor maintenance
- Electrical safety and preventive maintenance

**Technology Stack**
- Python
- FastAPI
- Google Gemini API (`gemini-2.5-flash`)
- Gemini Embeddings (`gemini-embedding-001`)
- ChromaDB
- Pydantic
- Pytest

## Architecture

### Task 1 – Maintenance Complaint Classification

1. The client submits a maintenance complaint through the API.
2. FastAPI validates the incoming request.
3. The classification service sends the complaint to the Gemini model.
4. Gemini returns a structured classification containing the category, priority, and reasoning.
5. The application validates the response.
6. SQLAlchemy stores the classification in the SQLite database.
7. The API returns the classification result.

### Task 4 – Retrieval-Augmented Generation

1. Maintenance manuals are loaded from the document directory.
2. The document loader extracts the content and section information.
3. The chunking process divides the documents into smaller overlapping chunks.
4. Gemini generates embeddings for the document chunks.
5. ChromaDB stores the embeddings and associated metadata.
6. When a user submits a question, Gemini generates its query embedding.
7. ChromaDB retrieves the most relevant document chunks.
8. The retrieved content is passed to Gemini as context.
9. Gemini generates an answer using the supplied maintenance information.
10. The application validates the citations against the retrieved sources and returns the answer with source information.
11. If the retrieved information is insufficient, the application returns an abstention response instead of inventing an answer.

## Repository Structure

```text
opsflo-maintenance-ai-assessment/
│
├── task1-maintenance-agent/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── task4-maintenance-rag/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── embeddings/
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   ├── services/
│   │   └── main.py
│   ├── data/
│   │   └── maintenance-manuals/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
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

## Prerequisites

- Python 3.11 or later
- Git
- Google Gemini API key

Create a Gemini API key through Google AI Studio:

https://aistudio.google.com/apikey

## Local Setup and Execution

Clone the repository:

```bash
git clone https://github.com/Naremmounika/opsflo-maintenance-ai.git
cd opsflo-maintenance-ai
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

### Run Task 1

Navigate to the Task 1 directory:

```bash
cd task1-maintenance-agent
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the `task1-maintenance-agent` directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the application:

```bash
uvicorn app.main:app --reload
```

Application URLs:

- API: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

### Run Task 4

Open another terminal and activate the virtual environment. Navigate to the Task 4 directory:

```bash
cd task4-maintenance-rag
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the `task4-maintenance-rag` directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the application:

```bash
uvicorn app.main:app --reload
```

Application URLs:

- API: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

**Note:** Run Task 1 and Task 4 on different ports if both applications are running simultaneously. For example, use `--port 8001` for Task 4.

## API Documentation

FastAPI provides interactive Swagger documentation for testing the API endpoints.

| Application | Swagger Documentation |
|---|---|
| Task 1 – Maintenance Agent | https://opsflo-maintenance-ai.onrender.com/docs |
| Task 4 – Maintenance RAG Assistant | https://opsflo-maintenance-ai-1.onrender.com/docs |

Task 4 also exposes a health endpoint:

https://opsflo-maintenance-ai-1.onrender.com/health

The health response reports the vector database, indexed chunk count, and configured Gemini models.

## Running Tests

Tests are implemented using Pytest.

### Task 1

```bash
cd task1-maintenance-agent
python -m pytest -v
```

**Result:** 15 tests passed.

### Task 4

```bash
cd task4-maintenance-rag
python -m pytest -v
```

**Result:** 64 tests passed.

**Total: 79 tests passed.**

## Deployment

Both applications are deployed as separate Render Web Services.

| Application | Platform | Deployment URL |
|---|---|---|
| Task 1 – Maintenance Agent | Render | https://opsflo-maintenance-ai.onrender.com/ |
| Task 4 – Maintenance RAG Assistant | Render | https://opsflo-maintenance-ai-1.onrender.com/ |

Both services use the following deployment configuration:

**Build Command**
```bash
pip install -r requirements.txt
```

**Start Command**
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

The Gemini API key is configured as an environment variable in the Render service settings. API keys are not stored in the source code.

## Design Considerations

- Uses structured API request and response validation.
- Separates API routes, business logic, and service implementations.
- Keeps model configuration outside application logic.
- Uses document metadata to preserve source traceability.
- Validates generated citations against retrieved document sources.
- Includes abstention handling to reduce unsupported answers.
- Uses automated tests to verify application behavior.

## Production Improvements

Potential improvements for a production environment include:

- Use persistent managed databases instead of local SQLite storage.
- Use persistent or managed vector storage for ChromaDB.
- Add authentication and role-based access control.
- Implement API rate limiting and request monitoring.
- Add structured logging and centralized observability.
- Introduce background document ingestion for larger knowledge bases.
- Add evaluation datasets to measure retrieval quality and answer grounding.
- Improve error monitoring and model usage tracking.

## Author

**Mounika Narem**

GitHub: https://github.com/Naremmounika

LinkedIn: https://linkedin.com/in/mounika-narem/
