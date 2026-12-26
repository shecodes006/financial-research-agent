"""Financial research agent:  python research.py"""
import yfinance as yf
from google.genai import types

from common import LLM_MODEL, client, collection, embed, with_retry

SYSTEM = """You are a financial research assistant for Infosys (NSE symbol INFY.NS).

Sources
- Get company facts only from search_report. Get share prices only from get_share_price.
- If asked to use memory or ignore the report, explain that you use the report, then answer from it.
- If a tool cannot give you something, say so. Never guess.

Years and figures
- The latest financial year is FY2025-26 (ended 31 March 2026). "Last year", "latest" or no year means this one.
- Use consolidated figures unless asked for standalone. Always name the year, basis and units.

Calculations
- Never do arithmetic yourself. Use multiply, divide or percent_change, and show the inputs.
- For P/E, answer with one figure only: latest share price divided by latest basic EPS, with the price date. Do not mention the P/E printed in the report unless the user asks for the reported or historical P/E.- For a change between two percentages, give percentage points.
- When reported and constant currency growth differ, explain that constant currency removes exchange rate effects.

Citations
- Cite pages like [p. 12], only for figures taken from the report, never for calculated results or prices.

Answer briefly, starting with the direct answer. Never recommend buying or selling. If asked, say so, then give revenue growth, operating margin, EPS and current P/E using the tools."""


def search_report(query: str) -> str:
    """Search the Infosys annual report for FY2025-26.

    Args:
        query: What to look for, e.g. 'consolidated basic earnings per share'.
    """
    print(f"  [tool] search_report: {query}")
    hits = collection.query(query_embeddings=embed([query], "RETRIEVAL_QUERY"), n_results=6)
    return "\n\n".join(
        f"[p. {m['page']}]\n{d}" for d, m in zip(hits["documents"][0], hits["metadatas"][0])
    )


def get_share_price(symbol: str) -> dict:
    """Get the latest closing share price.

    Args:
        symbol: Yahoo Finance symbol, e.g. 'INFY.NS'.
    """
    print(f"  [tool] get_share_price: {symbol}")
    try:
        close = yf.Ticker(symbol).history(period="5d")["Close"].dropna()
        return {"price": round(float(close.iloc[-1]), 2), "date": str(close.index[-1].date()), "currency": "INR" if symbol.endswith(".NS") else "unknown"}
    except Exception as e:
        return {"error": f"Could not fetch price: {e}"}


def multiply(a: float, b: float) -> dict:
    """Multiply two numbers, for example share price by number of shares.

    Args:
        a: First number.
        b: Second number.
    """
    print(f"  [tool] multiply: {a} x {b}")
    return {"result": round(a * b, 2), "result_in_crore": round(a * b / 1e7, 2)}


def divide(numerator: float, denominator: float) -> dict:
    """Divide two numbers, for ratios such as P/E or margin.

    Args:
        numerator: Top number.
        denominator: Bottom number, in the same units where relevant.
    """
    print(f"  [tool] divide: {numerator} / {denominator}")
    if denominator == 0:
        return {"error": "Cannot divide by zero"}
    return {"result": round(numerator / denominator, 4)}


def percent_change(old: float, new: float) -> dict:
    """Percentage change from an old value to a new value.

    Args:
        old: Earlier value.
        new: Later value.
    """
    print(f"  [tool] percent_change: {old} -> {new}")
    if old == 0:
        return {"error": "Old value is zero"}
    return {"percent": round((new - old) / abs(old) * 100, 2)}


config = types.GenerateContentConfig(
    system_instruction=SYSTEM,
    tools=[search_report, get_share_price, multiply, divide, percent_change],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=8),
)

if __name__ == "__main__":
    while question := input("\nQuestion (Enter to quit): ").strip():
        response = with_retry(lambda: client.models.generate_content(
            model=LLM_MODEL, contents=question, config=config
        ))
        print(response.text or "No answer. Try asking more specifically.")