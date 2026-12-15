import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from schemas import AITaskBreakdown, SavedTaskPlan, TaskRequest


DB_PATH = Path(__file__).with_name("task_plans.db")


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _row_to_plan(row: sqlite3.Row) -> SavedTaskPlan:
    return SavedTaskPlan(
        id=row["id"],
        task_title=row["task_title"],
        course_or_subject=row["course_or_subject"],
        deadline=row["deadline"],
        priority=row["priority"],
        priority_reason=row["priority_reason"],
        estimated_total_minutes=row["estimated_total_minutes"],
        subtasks=json.loads(row["subtasks_json"]),
        created_at=row["created_at"],
    )


def init_db() -> None:
    with closing(_connect()) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS task_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_title TEXT NOT NULL,
                course_or_subject TEXT,
                deadline TEXT,
                priority TEXT NOT NULL,
                priority_reason TEXT NOT NULL,
                estimated_total_minutes INTEGER NOT NULL,
                subtasks_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def save_plan(task_req: TaskRequest, breakdown: AITaskBreakdown) -> SavedTaskPlan:
    subtasks = [
        {**subtask.model_dump(), "completed": False}
        for subtask in breakdown.subtasks
    ]
    created_at = datetime.now(timezone.utc).isoformat()

    with closing(_connect()) as connection, connection:
        cursor = connection.execute(
            """
            INSERT INTO task_plans (
                task_title,
                course_or_subject,
                deadline,
                priority,
                priority_reason,
                estimated_total_minutes,
                subtasks_json,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task_req.task_title,
                task_req.course_or_subject,
                task_req.deadline,
                breakdown.priority,
                breakdown.priority_reason,
                breakdown.estimated_total_minutes,
                json.dumps(subtasks),
                created_at,
            ),
        )
        plan_id = cursor.lastrowid

    return SavedTaskPlan(
        id=plan_id,
        task_title=task_req.task_title,
        course_or_subject=task_req.course_or_subject,
        deadline=task_req.deadline,
        priority=breakdown.priority,
        priority_reason=breakdown.priority_reason,
        estimated_total_minutes=breakdown.estimated_total_minutes,
        subtasks=subtasks,
        created_at=created_at,
    )


def get_all_plans() -> list[SavedTaskPlan]:
    with closing(_connect()) as connection:
        rows = connection.execute(
            "SELECT * FROM task_plans ORDER BY id DESC"
        ).fetchall()
    return [_row_to_plan(row) for row in rows]


def toggle_subtask(plan_id: int, step_order: int) -> SavedTaskPlan | None:
    with closing(_connect()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT * FROM task_plans WHERE id = ?",
            (plan_id,),
        ).fetchone()
        if row is None:
            return None

        subtasks = json.loads(row["subtasks_json"])
        for subtask in subtasks:
            if subtask["step_order"] == step_order:
                subtask["completed"] = not subtask["completed"]
                break
        else:
            return None

        connection.execute(
            "UPDATE task_plans SET subtasks_json = ? WHERE id = ?",
            (json.dumps(subtasks), plan_id),
        )

        return SavedTaskPlan(
            id=row["id"],
            task_title=row["task_title"],
            course_or_subject=row["course_or_subject"],
            deadline=row["deadline"],
            priority=row["priority"],
            priority_reason=row["priority_reason"],
            estimated_total_minutes=row["estimated_total_minutes"],
            subtasks=subtasks,
            created_at=row["created_at"],
        )


def delete_plan(plan_id: int) -> bool:
    with closing(_connect()) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM task_plans WHERE id = ?",
            (plan_id,),
        )
        return cursor.rowcount > 0
