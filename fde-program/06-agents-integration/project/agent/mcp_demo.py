"""A program from "somewhere else". It knows nothing about our code: it asks the MCP server what it can do, and uses it."""
from __future__ import annotations

import os
import sys

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client


async def look(over_http: bool, sandbox: bool) -> None:
    if over_http:
        from mcp.client.streamable_http import streamable_http_client
        from mcp.shared._httpx_utils import create_mcp_http_client

        from .__main__ import log_in
        from .config import Settings
        token = log_in(Settings(), "sofia").token
        server = streamable_http_client("http://127.0.0.1:8210/mcp", http_client=create_mcp_http_client(headers={"Authorization": f"Bearer {token}"}))
    else:
        flags = ["--sandbox"] if sandbox else []
        server = stdio_client(StdioServerParameters(command=sys.executable, args=["-m", "agent", "mcp", *flags], env=dict(os.environ)))
    async with Client(server) as client:
        print(f"Connected to {client.server_info.name}. Tools:")
        for t in (await client.list_tools()).tools:
            print(f"  {t.name:<17} {'changes something' if not t.annotations.read_only_hint else 'only reads':<18} {t.description[:88]}")
        number = 126 if sandbox else 105964
        answer = await client.call_tool("get_order", {"order_id": number})
        print(f"\nget_order({number}) ->", answer.content[0].text[:300])
        rules = await client.read_resource("meridian://refund-rules")
        print("\nmeridian://refund-rules ->\n" + rules.contents[0].text)
