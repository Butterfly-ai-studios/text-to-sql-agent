"""Models that turn a question into SQL.

``OpenAIModel`` sends the schema + question to any OpenAI-compatible
endpoint and extracts the SQL from the reply. ``TemplateModel`` is the
offline stand-in: it pattern-matches a handful of common question shapes
over the sample schema, so the demo and tests run with no key - and the
guard and execution layers get exercised for real.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request

from .db import SCHEMA

PROMPT = """You write SQLite queries. Given the schema below, write ONE
SELECT query that answers the question. Return only the SQL.

Schema:
{schema}

Question: {question}"""


class TemplateModel:
    name = "template-offline"

    def generate_sql(self, question: str) -> str:
        q = question.lower()
        if "how many" in q and "customer" in q:
            return "SELECT COUNT(*) AS customers FROM customers"
        if "top customer" in q or "most" in q and "spent" in q:
            return ("SELECT c.name, ROUND(SUM(p.price * o.quantity), 2) AS spent "
                    "FROM orders o JOIN customers c ON c.id = o.customer_id "
                    "JOIN products p ON p.id = o.product_id "
                    "GROUP BY c.name ORDER BY spent DESC LIMIT 1")
        if "revenue" in q or "total sales" in q:
            return ("SELECT ROUND(SUM(p.price * o.quantity), 2) AS revenue "
                    "FROM orders o JOIN products p ON p.id = o.product_id")
        if "best selling" in q or "most sold" in q:
            return ("SELECT p.name, SUM(o.quantity) AS units FROM orders o "
                    "JOIN products p ON p.id = o.product_id "
                    "GROUP BY p.name ORDER BY units DESC LIMIT 1")
        if "orders" in q and ("list" in q or "show" in q or "all" in q):
            return "SELECT * FROM orders ORDER BY ordered_on"
        if "customers" in q and "country" in q:
            m = re.search(r"from\s+([a-z]+)", q)
            if m:
                return f"SELECT name FROM customers WHERE LOWER(country) = '{m.group(1)}'"
            return "SELECT name, country FROM customers ORDER BY name"
        if "products" in q and ("cheap" in q or "under" in q or "less" in q):
            m = re.search(r"(\d+(?:\.\d+)?)", q)
            price = m.group(1) if m else "20"
            return f"SELECT name, price FROM products WHERE price < {price} ORDER BY price"
        raise ValueError(f"offline model cannot translate this question: {question!r} "
                         "(set LLM_API_KEY for the real model)")


class OpenAIModel:
    name = "openai-compatible"

    def __init__(self):
        self.model = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
        self.base = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.key = os.environ["LLM_API_KEY"]

    def generate_sql(self, question: str) -> str:
        body = json.dumps({"model": self.model, "temperature": 0, "messages": [
            {"role": "user", "content": PROMPT.format(schema=SCHEMA, question=question)}]}).encode()
        req = urllib.request.Request(
            f"{self.base}/chat/completions", data=body, method="POST",
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.key}"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            content = json.loads(resp.read())["choices"][0]["message"]["content"]
        match = re.search(r"```(?:sql)?\s*(.*?)```", content, re.S)
        return (match.group(1) if match else content).strip()


def default_model():
    return OpenAIModel() if os.environ.get("LLM_API_KEY") else TemplateModel()
