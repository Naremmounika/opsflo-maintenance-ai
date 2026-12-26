# Task 1 – Intelligent Maintenance Agent

An AI-powered industrial maintenance complaint classification API built using Python, FastAPI, Google Gemini, SQLAlchemy, and SQLite.

## Live Deployment

- **Application:** https://opsflo-maintenance-ai.onrender.com/
- **Swagger API Documentation:** https://opsflo-maintenance-ai.onrender.com/docs
- **Health Check:** https://opsflo-maintenance-ai.onrender.com/health

## Overview

The Intelligent Maintenance Agent analyzes industrial maintenance complaints and automatically classifies them based on their category and priority.

It uses Google's Gemini model to understand complaint descriptions and generate structured classification results with explanations.

## Features

- Accepts industrial maintenance complaints through REST APIs.
- Uses Google Gemini for AI-powered complaint classification.
- Identifies maintenance categories such as Mechanical and Electrical.
- Assigns priority levels based on the reported issue.
- Generates reasoning to explain classification decisions.
- Validates structured AI responses.
- Persists complaint records using SQLAlchemy and SQLite.
- Provides interactive API documentation through Swagger UI.
- Handles invalid requests and classification errors.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| Google Gemini | Complaint classification |
| Gemini 2.5 Flash | Generative AI model |
| SQLAlchemy | Database ORM |
| SQLite | Complaint persistence |
| Pydantic | Request and response validation |
| Pytest | Automated testing |

## Application Architecture

The application follows a modular architecture:

1. **API Layer:** Receives maintenance complaints and handles HTTP requests.
2. **Schema Layer:** Validates incoming requests and structures responses using Pydantic.
3. **Service Layer:** Communicates with Gemini and processes classification results.
4. **Database Layer:** Uses SQLAlchemy to store and retrieve complaint records.
5. **Core Configuration:** Manages application settings and environment variables.

### Classification Workflow

1. The user submits a maintenance complaint.
2. FastAPI validates the incoming request.
3. The classification service sends the complaint to Gemini.
4. Gemini analyzes the complaint and returns structured classification data.
5. The application validates the generated response.
6. The complaint and classification details are saved in SQLite.
7. The API returns the classification result.

## Example

**Input:**

```json
{
  "description": "The main motor is overheating and producing smoke during operation."
}
```

**Example classification result:**

```json
{
  "category": "Mechanical",
  "priority": "High",
  "reasoning": "The motor overheating and producing smoke indicates a severe mechanical issue and an immediate safety risk."
}
```

The exact reasoning may vary depending on the model response.

## Project Structure

```text
task1-maintenance-agent/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.11 or later
- Google Gemini API key

Generate an API key through Google AI Studio:

https://aistudio.google.com/apikey

## Local Installation

Navigate to the project directory:

```bash
cd task1-maintenance-agent
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Do not commit the `.env` file or expose your API key.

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

## Running Tests

Execute the test suite:

```bash
python -m pytest -v
```

**Test result:** 15 tests passed.

## Deployment

The application is deployed on Render.

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

The Gemini API key is configured through Render environment variables.

## Future Improvements

- Introduce PostgreSQL for persistent production storage.
- Add authentication and authorization.
- Implement structured logging and monitoring.
- Add retry mechanisms for external AI API failures.
- Introduce classification evaluation metrics.
- Add request rate limiting and improved API security.

## Author

**Mounika Narem**

GitHub: https://github.com/Naremmounika

LinkedIn: https://linkedin.com/in/mounika-narem/