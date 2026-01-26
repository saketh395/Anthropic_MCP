from dotenv import load_dotenv
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from typing import List, Dict, TypedDict
from contextlib import AsyncExitStack
import json
import asyncio
from chat import ChatBot
from connect import Connect_MCP

load_dotenv()

async def main():
    connect_mcp = Connect_MCP()
    chat = ChatBot(connect_mcp)

    try:
        await connect_mcp.connect_to_all_servers()
        await chat.chat_loop()

    finally:
        await chat.cleanup()

if __name__ == "__main__":
    asyncio.run(main())