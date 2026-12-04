# Study Tracker

Hi! This is a full-stack study tracker where you can log study sessions, see your total hours and a breakdown by subject, and get a short AI coaching summary of your study habits.

![Dashboard](docs/dashboard.png)

## Features

- Log a study session with a subject, hours, and optional notes
- View, delete, and edit sessions
- See total hours and total sessions
- See hours broken down by subject
- Get an AI-generated study summary (runs locally with Ollama)

## Tech stack

- **Backend:** FastAPI, SQLModel, SQLite
- **Frontend:** HTML, CSS, and vanilla JavaScript (no framework)
- **Testing:** pytest
- **AI:** Ollama running `llama3.2`

## Getting started

### 1. Install dependencies

```bash
python -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlmodel httpx python-dotenv pytest
```

### 2. Run the app

```bash
uvicorn main:app --reload
```

Then open:

- Dashboard: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs

The database file `study.db` is created automatically the first time the app runs.

### 3. Set up the AI summary (optional)

The summary button calls Ollama on your own computer at `http://127.0.0.1:11434`. To use it:

1. Install [Ollama](https://ollama.com).
2. Download the model:
   ```bash
   ollama pull llama3.2
   ```
3. Keep the Ollama app open while you use the summary button.

The summary only works on the machine running Ollama. If Ollama isn't running, the button shows an error message and the rest of the app still works.

## Running tests

```bash
pytest
```

## API endpoints

| Method | Path | What it does |
| ------ | ---- | ------------ |
| GET | `/sessions` | List all sessions (optional `?subject=` filter) |
| GET | `/sessions/{id}` | Get one session |
| POST | `/sessions` | Create a session |
| PUT | `/sessions/{id}` | Update a session |
| DELETE | `/sessions/{id}` | Delete a session |
| GET | `/total-hours` | Total hours and total session count |
| GET | `/stats` | Hours per subject |
| GET | `/summary` | AI study summary from Ollama |

## Project structure

```
study-tracker/
├── main.py          # FastAPI routes
├── models.py        # Session data shapes (SQLModel)
├── database.py      # SQLite connection and table setup
├── test_main.py     # pytest tests
└── static/
    ├── index.html   # Dashboard page
    └── styles.css   # Dashboard styles
```
