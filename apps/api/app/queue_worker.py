from __future__ import annotations

import queue
import threading

from .processing import JobProcessor


class JobQueueWorker:
    def __init__(self, processor: JobProcessor) -> None:
        self.processor = processor
        self._queue: queue.Queue[str] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name="goatocr-worker")
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._queue.put("__STOP__")
        if self._thread:
            self._thread.join(timeout=2)

    def enqueue(self, job_id: str) -> None:
        self._queue.put(job_id)

    def _run(self) -> None:
        while not self._stop.is_set():
            job_id = self._queue.get()
            if job_id == "__STOP__":
                return
            try:
                self.processor.process(job_id)
            finally:
                self._queue.task_done()

