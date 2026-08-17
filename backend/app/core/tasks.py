"""Background task manager.

A single asyncio worker loop polls the ``tasks`` table for pending jobs and runs
them on a thread pool, broadcasting progress to connected WebSocket clients.
Job implementations live in :mod:`app.services.jobs` and are registered in a
dispatch table — adding a new background job is a one-liner there.
"""
import asyncio
import logging

from app.db.base import utcnow
from app.db.session import SessionLocal
from app.models.analytics import Task

log = logging.getLogger("tasks")


class TaskManager:
    def __init__(self) -> None:
        self.clients: set = set()
        self._worker: asyncio.Task | None = None

    def start(self) -> None:
        if self._worker is None or self._worker.done():
            self._worker = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if self._worker:
            self._worker.cancel()

    async def _loop(self) -> None:
        while True:
            await asyncio.sleep(1)
            try:
                db = SessionLocal()
                pending = (
                    db.query(Task)
                    .filter(Task.status == "pending")
                    .order_by(Task.id)
                    .limit(5)
                    .all()
                )
                for task in pending:
                    task.status = "running"
                    db.commit()
                    asyncio.create_task(asyncio.to_thread(self._execute, task.id))
                db.close()
            except Exception:  # pragma: no cover
                log.exception("task loop iteration failed")

    def _execute(self, task_id: int) -> None:
        from app.services.jobs import dispatch

        db = SessionLocal()
        try:
            task = db.get(Task, task_id)
            if task is None:
                return

            def progress(pct: int, message: str = "") -> None:
                task.progress = int(pct)
                task.message = message
                db.commit()

            result = dispatch(task.type, task.payload, db, progress)
            task.result = result or {}
            task.status = "completed"
            task.progress = 100
            task.message = "Completed"
        except Exception as exc:  # pragma: no cover
            log.exception("task %s failed", task_id)
            task = db.get(Task, task_id)
            if task is not None:
                task.status = "failed"
                task.error = str(exc)
        finally:
            task = db.get(Task, task_id)
            if task is not None:
                task.finished_at = utcnow()
                db.commit()
            db.close()
            self._broadcast(task_id)

    def _broadcast(self, task_id: int) -> None:
        asyncio.get_event_loop().create_task(self._send(task_id))

    async def _send(self, task_id: int) -> None:
        for ws in list(self.clients):
            try:
                await ws.send_json({"type": "task_update", "task_id": task_id})
            except Exception:
                self.clients.discard(ws)


task_manager = TaskManager()
