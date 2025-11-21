import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_verification():
    print("Starting verification...")
    
    # Define server parameters
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
        env=None
    )

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the session
                await session.initialize()
                print("MCP Session Initialized.")

                # List available tools
                tools = await session.list_tools()
                print(f"Available Tools: {[t.name for t in tools.tools]}")
                
                # Test get_database_schema
                print("\nTesting get_database_schema...")
                schema_result = await session.call_tool("get_database_schema", arguments={})
                print("Schema Result:")
                print(schema_result.content[0].text[:200] + "...") # Print first 200 chars

                # Test query_database
                print("\nTesting query_database...")
                query = "SELECT * FROM products LIMIT 2;"
                query_result = await session.call_tool("query_database", arguments={"sql_query": query})
                print("Query Result:")
                print(query_result.content[0].text)
                
                print("\nVerification Successful!")
                
    except Exception as e:
        print(f"\nVerification Failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_verification())
