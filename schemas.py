from typing import Literal

from pydantic import BaseModel


class TaskRequest(BaseModel):
    task_title: str
    course_or_subject: str | None = None
    deadline: str | None = None
    available_hours_per_day: float | None = None
    notes: str | None = None


class SubtaskItem(BaseModel):
    step_order: int
    title: str
    estimated_minutes: int


class AITaskBreakdown(BaseModel):
    priority: Literal["High", "Medium", "Low"]
    priority_reason: str
    estimated_total_minutes: int
    subtasks: list[SubtaskItem]


class SavedTaskPlan(BaseModel):
    id: int
    task_title: str
    course_or_subject: str | None = None
    deadline: str | None = None
    priority: str
    priority_reason: str
    estimated_total_minutes: int
    subtasks: list[dict]
    created_at: str