from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from database import delete_plan, get_all_plans, init_db, save_plan, toggle_subtask
from llm_service import generate_task_breakdown
from schemas import SavedTaskPlan, TaskRequest


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
INDEX_PATH = Path(__file__).parent / "static" / "index.html"


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(INDEX_PATH)


@app.post("/api/tasks/generate", response_model=SavedTaskPlan)
def create_task_plan(task: TaskRequest) -> SavedTaskPlan:
    try:
        breakdown = generate_task_breakdown(task)
    except ValueError as exc:
        if "GEMINI_API_KEY" in str(exc):
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate task breakdown: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate task breakdown: {exc}",
        ) from exc

    return save_plan(task, breakdown)


@app.get("/api/tasks", response_model=list[SavedTaskPlan])
def list_task_plans() -> list[SavedTaskPlan]:
    return get_all_plans()


@app.patch(
    "/api/tasks/{plan_id}/subtasks/{step_order}/toggle",
    response_model=SavedTaskPlan,
)
def toggle_task_subtask(plan_id: int, step_order: int) -> SavedTaskPlan:
    plan = toggle_subtask(plan_id, step_order)
    if plan is None:
        raise HTTPException(status_code=404, detail="Task plan or subtask not found")
    return plan


@app.delete("/api/tasks/{plan_id}")
def remove_task_plan(plan_id: int) -> dict[str, bool]:
    if not delete_plan(plan_id):
        raise HTTPException(status_code=404, detail="Task plan not found")
    return {"deleted": True}
