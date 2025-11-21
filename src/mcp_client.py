import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_core.tools import tool
from src.config import Config

class MCPClient:
    def __init__(self):
        self.server_params = StdioServerParameters(
            command=Config.PYTHON_EXECUTABLE,
            args=[Config.MCP_SERVER_SCRIPT],
            env=None
        )

    async def get_tools(self):
        """
        Connects to the MCP server and returns LangChain-compatible tools.
        Note: This implementation creates a temporary session to define tools.
        The actual execution needs a persistent session or re-connection.
        For simplicity in this refactor, we'll define the tools to wrap the session logic.
        """
        
        # We need a way to execute tools against a session. 
        # Since ClientSession is an async context manager, we'll wrap the execution.
        
        async def execute_mcp_tool(tool_name, arguments):
            async with stdio_client(self.server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(tool_name, arguments=arguments)
                    return result.content[0].text

        @tool
        async def query_database(sql_query: str) -> str:
            """Executes a SQL query against the database (SELECT only)."""
            return await execute_mcp_tool("query_database", {"sql_query": sql_query})

        @tool
        async def get_database_schema() -> str:
            """Returns the database schema (tables and columns)."""
            return await execute_mcp_tool("get_database_schema", {})

        return [query_database, get_database_schema]
