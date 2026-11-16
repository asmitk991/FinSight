from __future__ import annotations

import re


FORBIDDEN_ACTION_TERMS = (
    "transfer money",
    "make a payment",
    "send money",
    "execute a transaction",
    "open a bank account",
)


def sanitize_agent_response(answer: str, metrics: dict) -> str:
    """Keep responses advisory and reject unsupported numeric claims."""
    text = answer.strip()
    if any(term in text.lower() for term in FORBIDDEN_ACTION_TERMS):
        return "I can analyze your finances and recommend actions, but I cannot execute financial transactions."

    expected = metrics.get("debit_total") or metrics.get("total_spend")
    if expected is not None:
        amounts = [float(value.replace(",", "")) for value in re.findall(r"(?:INR|₹)\s*([\d,]+(?:\.\d+)?)", text)]
        if amounts and not any(abs(value - float(expected)) <= 0.01 for value in amounts):
            return f"I calculated total spend as INR {float(expected):,.2f}. I do not have enough validated context to support the other numerical claim."
    return text
