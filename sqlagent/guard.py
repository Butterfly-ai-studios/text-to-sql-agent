"""The safety guard: deciding whether a generated query may run at all.

Text-to-SQL is only safe behind a guard like this. The rules here:

  1. Exactly one statement (no semicolon chains).
  2. It must start with SELECT or WITH ... SELECT.
  3. No write/DDL keywords anywhere (INSERT, UPDATE, DELETE, DROP, ...).
  4. A LIMIT is enforced - appended when the model forgot one.

Plus the database connection itself is opened read-only, so even a guard
bug cannot write. Defence in depth, in that order.
"""
from __future__ import annotations

import re

FORBIDDEN = ("insert", "update", "delete", "drop", "alter", "create",
             "replace", "truncate", "attach", "pragma", "vacuum", "grant")
MAX_LIMIT = 100


class UnsafeQueryError(ValueError):
    pass


def guard(sql: str) -> str:
    """Return the cleaned SQL if it is safe, raise UnsafeQueryError if not."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise UnsafeQueryError("empty query")
    if ";" in cleaned:
        raise UnsafeQueryError("multiple statements are not allowed")
    lowered = cleaned.lower()
    if not (lowered.startswith("select") or lowered.startswith("with")):
        raise UnsafeQueryError("only SELECT queries are allowed")
    for word in FORBIDDEN:
        if re.search(rf"\b{word}\b", lowered):
            raise UnsafeQueryError(f"forbidden keyword: {word}")
    limit = re.search(r"\blimit\s+(\d+)", lowered)
    if limit:
        if int(limit.group(1)) > MAX_LIMIT:
            cleaned = re.sub(r"\blimit\s+\d+", f"LIMIT {MAX_LIMIT}", cleaned, flags=re.I)
    else:
        cleaned = f"{cleaned} LIMIT {MAX_LIMIT}"
    return cleaned
