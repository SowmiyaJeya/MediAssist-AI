# MediAssist AI

A lightweight medical assistant API built with Python, FastAPI, SQLAlchemy, and Groq-powered agent tooling.

## Project overview

MediAssist AI is a proof-of-concept medical assistant service that uses tool-enabled language model reasoning to:
- look up patient records
- book appointments
- suggest symptom guidance

The backend exposes a FastAPI endpoint and runs a tool-oriented agent loop that can invoke internal helpers for database access and symptom analysis.

## Features

- FastAPI REST endpoint for asking questions
- Tool-driven agent loop with Groq `ChatGroq`
- SQLAlchemy database access layer for patient and appointment operations
- Built-in symptom checker
- JSON-only assistant responses for structured output

## Tech stack

- Python 3.x
- FastAPI
- SQLAlchemy
- Groq / LangChain Groq integration
- PostgreSQL (via SQLAlchemy)

## Installation

1. Clone the repository:

```bash
git clone <repo-url>
cd backend
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary langchain-groq
```

> If your project has a `requirements.txt`, use:
>
> ```bash
> pip install -r requirements.txt
> ```

## Environment setup

Create a `.env` file in the repository root and add your real secrets there. Do not commit `.env`.

Example variables:

```env
GROQ_API_KEY=your-groq-api-key
DATABASE_URL=postgresql://username:password@localhost:5432/hospital_db
```

Use `.env.example` to share the variable names without values.

## How to run the project locally

Start the FastAPI app with Uvicorn:

```bash
uvicorn main:app --reload
```

Then send requests to:

- `POST /ask`

Example request body:

```json
{
  "question": "Book appointment for John with Dr. Smith tomorrow"
}
```

## Folder structure

```text
backend/
├── agent.py          # agent and tool orchestration
├── db.py             # database connection and helper
├── main.py           # FastAPI app entrypoint
├── .env              # local secrets (ignored)
├── .env.example      # example env variable template
├── .gitignore        # ignored files and folders
├── venv/             # local virtual environment
└── __pycache__/      # Python bytecode cache
```

## Best practices / notes

- Keep secrets out of Git by using `.env` and `.env.example`.
- Store production API keys and DB credentials in a secure secret manager.
- Avoid hard-coding API keys or database URLs in `agent.py` or `db.py`.
- Use `.env` values in code via a configuration loader like `python-dotenv`.
- For debugging, use `print` sparingly and prefer logging for production.

## Suggested improvements

- Replace the hardcoded Groq API key with `os.getenv("GROQ_API_KEY")`
- Replace the hardcoded `DB_URL` with `os.getenv("DATABASE_URL")`
- Add request validation and error handling
- Add tests for tool functions and API routes
