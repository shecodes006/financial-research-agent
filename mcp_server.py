"""MCP server for the financial research tools.

Print the Claude Desktop settings:  python mcp_server.py --config
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

if "--config" in sys.argv:
    print(json.dumps({"mcpServers": {"financial-research": {
        "command": sys.executable,
        "args": [str(HERE / "mcp_server.py")],
    }}}, indent=2))
    sys.exit()

# Claude Desktop starts the server from another folder, so move here first
# to find .env and chroma_db
os.chdir(HERE)

from mcp.server import MCPServer

from research import divide, get_share_price, multiply, percent_change, search_report

mcp = MCPServer(
    "financial-research",
    instructions=(
        "Research Infosys (NSE: INFY.NS). Get company facts from search_report and cite "
        "page numbers. The latest financial year is FY2025-26. Use consolidated figures "
        "unless asked otherwise. Do not recommend buying or selling."
    ),
)

for tool in (search_report, get_share_price, multiply, divide, percent_change):
    mcp.tool()(tool)

if __name__ == "__main__":
    mcp.run()  # talks to the app over stdio