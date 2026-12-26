# Intelligent Maintenance Agent

## Overview

An AI-powered industrial maintenance complaint classification system developed using Python, FastAPI, Ollama, and SQLite.

The application accepts natural-language maintenance complaints, identifies the equipment category and priority, generates a short explanation, and persists the classification in a relational database.

## Features

- Natural-language complaint processing.
- AI-based equipment category classification.
- Priority classification: Low, Medium, High.
- Equipment categories: Electrical, Mechanical, Sensor, Unknown.
- Structured JSON output validated using Pydantic.
- SQLite database persistence using SQLAlchemy.
- REST API endpoints built with FastAPI.
- Complaint history and individual complaint retrieval.
- Error handling and automated tests.

## Architecture

1. **API Layer:** Accepts requests and exposes REST endpoints.
2. **Classification Service:** Uses the Ollama Qwen model to analyze complaints.
3. **Validation Layer:** Validates model output against a strict Pydantic schema.
4. **Repository Layer:** Handles SQL database operations.
5. **Database Layer:** Stores complaint details using SQLite.

## Technology Stack

- Python 3.11
- FastAPI
- Ollama
- Qwen 2.5 3B Instruct
- Pydantic
- SQLAlchemy
- SQLite
- Pytest

## Project Structure

```text
task1-maintenance-agent/
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── data/
├── sample_inputs/
├── sample_outputs/
├── tests/
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11+
- Ollama installed and running
- Git

## Setup

From the repository root, activate the shared virtual environment:

```bash
source .venv/Scripts/activate
```

Install dependencies:

```bash
python -m pip install -r task1-maintenance-agent/requirements.txt
```

Download the model:

```bash
ollama pull qwen2.5:3b-instruct
```

## Run the Application

Navigate to the application directory:

```bash
cd task1-maintenance-agent
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/api/v1/complaints` | Classify and save a complaint |
| GET | `/api/v1/complaints` | Retrieve complaint history |
| GET | `/api/v1/complaints/{id}` | Retrieve a complaint by ID |

## Example Request

```json
{
  "description": "The main motor is overheating and producing smoke during operation."
}
```

## Example Response

```json
{
  "id": 1,
  "description": "The main motor is overheating and producing smoke during operation.",
  "category": "Mechanical",
  "priority": "High",
  "reasoning": "The main motor overheating and producing smoke indicates a severe mechanical issue that poses an immediate safety risk.",
  "created_at": "2026-12-25T15:07:46.384417"
}
```

## Run Tests

From the application directory:

```bash
python -m pytest tests/ -v
```

## Assumptions

- Complaints are supplied as natural-language text.
- Classification is limited to the four defined equipment categories.
- Priority is limited to Low, Medium, and High.
- Insufficient information results in the Unknown category.
- AI-generated classifications are validated before database persistence.

## Trade-offs

- A locally hosted LLM avoids dependency on paid external APIs.
- SQLite provides simple relational persistence for this assessment.
- Structured model output and Pydantic validation improve consistency.
- The current classification workflow uses a single LLM rather than a complex multi-agent architecture.

## Potential Production Improvements

- Human review and escalation for high-priority complaints.
- Authentication and role-based access control.
- Database migrations and PostgreSQL deployment.
- Model evaluation using a labeled industrial maintenance dataset.
- Monitoring classification accuracy and model latency.
- Retry policies and resilient model-service handling.

## Testing

The current automated test suite contains 15 passing tests covering schema validation, API behavior, database repository operations, and error handling.

A separate local Ollama integration check verifies actual model classification.