"""Ask a question: generate SQL, guard it, run it, show both."""
from __future__ import annotations

import sqlite3

from .db import build_sample_db
from .guard import guard
from .model import default_model


class TextToSqlAgent:
    def __init__(self, conn: sqlite3.Connection | None = None, model=None):
        self.conn = conn or build_sample_db()
        self.model = model or default_model()

    def ask(self, question: str) -> dict:
        raw_sql = self.model.generate_sql(question)
        safe_sql = guard(raw_sql)  # raises UnsafeQueryError on anything unsafe
        cursor = self.conn.execute(safe_sql)
        columns = [d[0] for d in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        return {"question": question, "sql": safe_sql, "columns": columns, "rows": rows}
