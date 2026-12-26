# Financial Research Agent

Ask questions about Infosys and get answers with page citations, calculations and charts. It combines retrieval over the Infosys Integrated Annual Report 2025-26 with share price data. Its tools are also available through an MCP server, so AI clients such as VS Code Copilot can use them.

## App Preview
<img width="1956" height="1289" alt="Get to know Infosys 2026" src="https://github.com/user-attachments/assets/542efdfc-3907-4ad0-aa0f-d16922ea963f" />
<img width="1775" height="1307" alt="• 15 14 based on a share price of 21,083 50 an 24 December 2035 and consolidated baske EPS of 171 58 for FY2025-36 lo  3440)" src="https://github.com/user-attachments/assets/671750b3-3742-44f5-823e-4dd132275b70" />
<img width="1778" height="1391" alt="a Should i Boy bedesys shares" src="https://github.com/user-attachments/assets/75c25941-eaaf-42c9-8e4c-edcbedbb38bd" />
<img width="1765" height="1540" alt="13,003 30" src="https://github.com/user-attachments/assets/b5c97e8c-a13f-4443-a403-5bc528c5f0e9" />
<img width="1805" height="1538" alt="TiNE Show revenve Dy business segment fe 172025 26 as a bar dat" src="https://github.com/user-attachments/assets/d6621aee-0e89-4e29-9c00-fd3d6c843bc9" />

## Features

- Searches the annual report and cites PDF page numbers
- Fetches share prices with `yfinance`
- Does arithmetic in Python rather than in the model
- Draws bar charts and price charts with short summaries
- Streamlit chat screen that shows the tools used
- MCP server exposing the search, price and calculation tools

## How it works

1. `ingest.py` splits the PDF into chunks and stores their embeddings in ChromaDB.
2. For each question, Gemini chooses which tools to call: report search, share price, calculations or charts.
3. It writes the answer from the tool results.
4. Alternatively, an MCP client calls the tools through `mcp_server.py`, and its own model writes the answer.

**Stack:** Python, Gemini API (`gemini-3.5-flash-lite`, `gemini-embedding-001`), ChromaDB, pdfplumber, yfinance, Streamlit, MCP Python SDK.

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

## MCP server

`mcp_server.py` exposes five tools: report search, share price, multiply, divide and percent change. Finish the setup and ingestion above first.

For VS Code, create `.vscode/mcp.json` with your own paths:

```json
{
  "servers": {
    "financial-research": {
      "type": "stdio",
      "command": "/path/to/project/.venv/bin/python",
      "args": ["/path/to/project/mcp_server.py"]
    }
  }
}
```

Start the server, open Copilot Chat in Agent mode and allow the tool calls when asked.

Answers depend on the client's model, which may not follow the project's rules. In one VS Code test, it gave TCS figures although no TCS data was loaded. Adding rules in `.github/copilot-instructions.md` fixed that case.

## Example questions

- What is Infosys's P/E ratio?
- How much did revenue grow in FY2025-26?
- Plot the share price over the last 5 years.
- Why did revenue fall in FY2025-26? (tests a false assumption)

## Project structure

| File | Purpose |
|---|---|
| `ingest.py` | Splits and embeds the report |
| `common.py` | Shared Gemini and ChromaDB setup |
| `ask.py` | Report search only, in the terminal |
| `research.py` | Agent and its tools |
| `app.py` | Streamlit chat and charts |
| `mcp_server.py` | Exposes the tools through MCP |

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
- MCP answers depend on the connected client's model
- For research and learning only, not investment advice

## Next steps

- Add TCS for comparisons
- Build a larger, hand-checked test set