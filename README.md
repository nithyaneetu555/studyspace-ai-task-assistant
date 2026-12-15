# Studyspace — AI-Powered Student Task Assistant

Studyspace helps students turn assignments and study goals into clear, manageable plans. Describe a task, add useful context, and get an actionable breakdown you can track from start to finish.

## Overview & key features

- **AI task breakdown:** Turn a large assignment into logical, actionable subtasks with estimated completion times.
- **Dynamic priority classification:** Get a High, Medium, or Low priority with a concise explanation.
- **Structured output:** Validate Gemini responses as Pydantic v2 models for consistent JSON data.
- **Gemini API integration:** Try configured Gemini models in sequence, with a brief retry for transient high-demand errors.
- **SQLite persistence:** Save plans locally and retrieve them between sessions.
- **Interactive progress tracking:** Mark subtasks complete, see progress update immediately, and remove plans when they are no longer needed.

## Screenshots

### High priority task

![Studyspace high priority task](docs/High%20priority%20task.png)

### Medium priority task

![Studyspace medium priority task](docs/Medium%20Priority%20task.png)

### Low priority task

![Studyspace low priority task](docs/Low%20priority%20task.png)

## Tech stack

| Area | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Data validation | Pydantic v2 |
| AI | Google GenAI SDK |
| Persistence | SQLite |
| Frontend | Tailwind CSS CDN, vanilla JavaScript |

## Setup & run

### Prerequisites

- Python 3.10 or later
- A Gemini API key

### Install dependencies

Create and activate a virtual environment:

```shell
python -m venv .venv
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```shell
source .venv/bin/activate
```

Install the project dependencies:

```shell
pip install -r requirements.txt
```

### Configure Gemini

Copy `.env.example` to `.env` and add your Gemini API key:

```text
GEMINI_API_KEY=your_actual_gemini_api_key
```

Keep `.env` private; it is excluded from Git.

### Start the application

```shell
python -m uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) to use Studyspace. FastAPI's interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/tasks/generate` | Generate a task breakdown and save the plan. |
| `GET` | `/api/tasks` | List saved task plans, newest first. |
| `PATCH` | `/api/tasks/{plan_id}/subtasks/{step_order}/toggle` | Toggle a subtask's completion status. |
| `DELETE` | `/api/tasks/{plan_id}` | Delete a saved task plan. |

## Project structure

```text
.
├── database.py       # SQLite setup and task-plan persistence
├── llm_service.py    # Gemini prompt, model fallback, and response validation
├── main.py           # FastAPI application and API routes
├── schemas.py        # Pydantic request and response models
├── requirements.txt  # Python dependencies
├── static/
│   └── index.html    # Tailwind and vanilla JavaScript frontend
└── docs/             # Priority-level screenshots
```
