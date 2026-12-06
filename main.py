"""CLI: python main.py "Who is the top customer by money spent?" """
import json
import sys

from sqlagent.agent import TextToSqlAgent

if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Who is the top customer by money spent?"
    agent = TextToSqlAgent()
    try:
        result = agent.ask(question)
    except Exception as exc:
        print(f"Could not answer: {exc}")
        raise SystemExit(1)
    print(f"SQL: {result['sql']}\n")
    for row in result["rows"]:
        print(row)
