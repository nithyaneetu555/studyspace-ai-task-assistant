import os
import time

from dotenv import load_dotenv
from google import genai
from pydantic import ValidationError

from schemas import AITaskBreakdown, TaskRequest


MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-4-hydrogen"]
RETRY_DELAY_SECONDS = 1.5


def _is_high_demand_error(error: Exception) -> bool:
    code = getattr(error, "code", None)
    if code in (429, 503):
        return True

    error_text = f"{getattr(error, 'status', '')} {error}".upper()
    return any(
        marker in error_text
        for marker in ("429", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED")
    )


def _parse_breakdown(response: object) -> AITaskBreakdown:
    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, AITaskBreakdown):
        return parsed

    text = getattr(response, "text", None)
    if not isinstance(text, str) or not text:
        raise ValueError("Gemini returned no structured task breakdown.")
    try:
        return AITaskBreakdown.model_validate_json(text)
    except ValidationError as exc:
        raise ValueError("Gemini returned an invalid task breakdown.") from exc


def generate_task_breakdown(task: TaskRequest) -> AITaskBreakdown:
    load_dotenv()
    if not os.getenv("GEMINI_API_KEY", "").strip():
        raise ValueError("GEMINI_API_KEY is missing. Set it in the environment or .env file.")

    client = genai.Client()
    available_hours = (
        str(task.available_hours_per_day)
        if task.available_hours_per_day is not None
        else "Not specified"
    )
    prompt = (
        "You are a student study-planning assistant. Break the task into logical, "
        "actionable study/work subtasks with realistic estimates in minutes. Assign "
        "a priority of High, Medium, or Low and give a concise reason.\n"
        f"Task: {task.task_title}\n"
        f"Course or subject: {task.course_or_subject or 'Not specified'}\n"
        f"Deadline: {task.deadline or 'Not specified'}\n"
        f"Available hours per day: {available_hours}\n"
        f"Notes: {task.notes or 'None'}"
    )

    last_error: Exception | None = None
    for model in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": AITaskBreakdown,
                    },
                )
            except Exception as exc:
                last_error = exc
                if _is_high_demand_error(exc) and attempt == 0:
                    time.sleep(RETRY_DELAY_SECONDS)
                    continue
                break
            return _parse_breakdown(response)

    raise RuntimeError(
        f"Unable to generate a task breakdown: all configured Gemini models failed. "
        f"Last error: {last_error}"
    ) from last_error
