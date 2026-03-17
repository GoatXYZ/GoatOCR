from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class PageRecord:
    page_number: int
    status: str
    text: str | None
    source: str | None
    quality_flag: str | None
    error_message: str | None


class Database:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    status TEXT NOT NULL,
                    page_count INTEGER NOT NULL DEFAULT 0,
                    completed_pages INTEGER NOT NULL DEFAULT 0,
                    error_message TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
                    page_number INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    text_content TEXT,
                    source TEXT,
                    quality_flag TEXT,
                    error_message TEXT,
                    UNIQUE(job_id, page_number)
                );
                """
            )
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(jobs)").fetchall()}
            if "page_count" not in columns:
                conn.execute("ALTER TABLE jobs ADD COLUMN page_count INTEGER NOT NULL DEFAULT 0")
            if "completed_pages" not in columns:
                conn.execute("ALTER TABLE jobs ADD COLUMN completed_pages INTEGER NOT NULL DEFAULT 0")
            page_columns = {row["name"] for row in conn.execute("PRAGMA table_info(pages)").fetchall()}
            if "quality_flag" not in page_columns:
                conn.execute("ALTER TABLE pages ADD COLUMN quality_flag TEXT")

    def create_job(self, job_id: str, filename: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO jobs(id, filename, status, page_count, completed_pages, created_at, updated_at)
                VALUES (?, ?, 'queued', 0, 0, ?, ?)
                """,
                (job_id, filename, now, now),
            )

    def update_job_status(self, job_id: str, status: str, error_message: str | None = None) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = ?, error_message = ?, updated_at = ?
                WHERE id = ?
                """,
                (status, error_message, utc_now_iso(), job_id),
            )

    def update_job_progress(self, job_id: str, page_count: int, completed_pages: int) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET page_count = ?, completed_pages = ?, updated_at = ?
                WHERE id = ?
                """,
                (page_count, completed_pages, utc_now_iso(), job_id),
            )

    def upsert_page(self, job_id: str, page: PageRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO pages(job_id, page_number, status, text_content, source, quality_flag, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id, page_number) DO UPDATE SET
                    status = excluded.status,
                    text_content = excluded.text_content,
                    source = excluded.source,
                    quality_flag = excluded.quality_flag,
                    error_message = excluded.error_message
                """,
                (job_id, page.page_number, page.status, page.text, page.source, page.quality_flag, page.error_message),
            )

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
            if row is None:
                return None
            return dict(row)

    def list_pages(self, job_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT page_number, status, text_content, source, quality_flag, error_message
                FROM pages
                WHERE job_id = ?
                ORDER BY page_number ASC
                """,
                (job_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def list_jobs(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM jobs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def get_job_with_pages(self, job_id: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
        job = self.get_job(job_id)
        if job is None:
            return None, []
        return job, self.list_pages(job_id)
