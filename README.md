![Ask Your Database](banner.png)

# text-to-sql-agent

**Ask a database questions in plain English — the generated SQL is shown, safety-checked, and only ever allowed to read.**

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

Text-to-SQL demos usually stop at "look, it wrote a query." The interesting
part is everything around that moment: the schema the model sees, the guard
that decides whether its query may run at all, and showing the SQL so a
human can audit it. This project builds all three around a tiny SQLite
sales database. The guard enforces a single SELECT-only statement, blocks
write keywords, and clamps LIMIT — and the query is printed before the
results, always. Runs offline with a template model for common question
shapes; with an API key, a real model writes the SQL.

## What it does

- Translates questions like "Who is the top customer by money spent?" into SQL
- **Safety guard**: single statement, SELECT/WITH only, write keywords blocked, LIMIT enforced
- Prints the exact SQL that ran, then the rows it returned
- Ships a sample sales database (customers, products, orders) built in code

## Demo

```console
$ python main.py "Who is the top customer by money spent?"
SQL: SELECT c.name, ROUND(SUM(p.price * o.quantity), 2) AS spent
     FROM orders o JOIN customers c ON c.id = o.customer_id
     JOIN products p ON p.id = o.product_id
     GROUP BY c.name ORDER BY spent DESC LIMIT 1

{'name': 'Rahim Uddin', 'spent': 106.49}

$ python main.py "What is the total revenue?"
SQL: SELECT ROUND(SUM(p.price * o.quantity), 2) AS revenue
     FROM orders o JOIN products p ON p.id = o.product_id LIMIT 100

{'revenue': 305.47}
```

## Architecture

```mermaid
flowchart LR
    A[Question] --> B[Model<br/>schema + question → SQL]
    B --> C{Guard<br/>SELECT only?<br/>one statement?<br/>LIMIT ok?}
    C -->|unsafe| X[Rejected]
    C -->|safe| D[SQLite<br/>sample sales DB]
    D --> E[SQL + rows<br/>shown together]
```

## Quick start

```bash
git clone https://github.com/Butterfly-ai-studios/text-to-sql-agent.git
cd text-to-sql-agent
python main.py "How many customers are there?"
python -m unittest discover -s tests
```

With `LLM_API_KEY` set (see `.env.example`), questions are translated by a
real OpenAI-compatible model instead of the offline templates.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `LLM_API_KEY` | *(empty = offline templates)* | Enables a real chat model |
| `LLM_BASE_URL` | `https://api.openai.com/v1` | Any OpenAI-compatible endpoint |
| `CHAT_MODEL` | `gpt-4o-mini` | Chat model |

## How this maps to a production system

Natural-language querying is the feature behind the analytics questions in
my SaaS work. Production hardens every layer shown here:

- **Read-only database user** at the connection level, so the guard is a second wall, not the only one
- **Schema linking** — retrieve only the relevant tables for big schemas instead of pasting the whole DDL
- **Self-correction** — on a SQL error, feed the error back to the model once before giving up
- **Query cost limits** — timeouts and row caps per tenant, with every generated query logged for audit

## Project structure

```
sqlagent/
  db.py      sample database + the schema string shown to the model
  guard.py   SELECT-only safety guard with LIMIT enforcement
  model.py   OpenAI-compatible model + offline template model
  agent.py   generate → guard → execute → report
main.py      CLI
tests/       guard tests (blocked writes, clamped limits) + agent answers
```

## License

MIT — see [LICENSE](LICENSE).

---
Built by [Masud Hossen](https://github.com/Butterfly-ai-studios) — AI product builder (VOOQIO, Foundqio). Part of a 10-project AI engineering portfolio.
