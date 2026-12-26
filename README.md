# Financial Research Agent

Ask questions about Infosys and get answers with page citations, calculations and charts. It combines retrieval over the Infosys Integrated Annual Report 2025-26 with share price data.

## App Preview 

<!-- Drag your 5-6 images onto the line below in GitHub's editor -->

## Features

- Searches the annual report and cites PDF page numbers
- Fetches share prices with `yfinance`
- Does arithmetic in Python rather than in the model
- Draws bar charts and price charts with short summaries
- Streamlit chat screen that shows the tools used

## How it works

1. `ingest.py` splits the PDF into chunks and stores their embeddings in ChromaDB.
2. For each question, Gemini chooses which tools to call: report search, share price, calculations or charts.
3. It writes the answer from the tool results.

**Stack:** Python, Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-001`), ChromaDB, pdfplumber, yfinance, Streamlit.

## Setup

Needs Python 3.10 or newer and a free Gemini API key from Google AI Studio.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then paste your key into .env
```

Download the [Infosys Integrated Annual Report 2025-26](https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf), save it as `report.pdf`, then run:

```bash
python ingest.py report.pdf   # once; slow on the free tier
streamlit run app.py
```

For terminal use, run `python research.py` (agent) or `python ask.py` (report search only).

## Testing

I asked 12 deliberately tricky questions (false premises, vague years, calculations, requests for advice).

| Version | Behaved well |
|---|---|
| First agent | 6 of 12 |
| After adding a multiply tool and prompt rules | The 6 failed or partial cases passed on rerun |

Main problems found: wrong mental arithmetic in market capitalisation, the wrong year for "last year", and an older P/E quoted first.

This is a small test, and the fixes were checked on the same questions used to find them. It does not measure accuracy on new questions, and not every figure or citation has been checked by hand.

## Limitations

- One company and one report
- `yfinance` is unofficial and can fail
- Table extraction from PDFs can scramble figures, so check important numbers
- Free-tier limits can cause delays or errors
- For research and learning only, not investment advice

## Next steps

- Add TCS for comparisons
- Build a larger, hand-checked test set
- Expose the tools through an MCP server