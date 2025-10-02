import asyncio
from mcp.client.session import ClientSession

async def main():
    # Initialize the client with the server's URL
    async with ClientSession("http://127.0.0.1:8080") as client:
        # List available tools
        tools = await client.list_tools()
        print("Available tools:", tools)

        # Example: Call the 'generate_code' tool
        if "generate_code" in tools:
            result = await client.call_tool("generate_code", {"spec": "add two numbers in Python"})
            print("Code Generation Result:", result)

        # Example: Call the 'review_code' tool
        if "review_code" in tools:
            code_to_review = "def add(a, b): return a + b"
            result = await client.call_tool("review_code", {"code": code_to_review})
            print("Code Review Result:", result)

        # Example: Call the 'explain_code' tool
        if "explain_code" in tools:
            result = await client.call_tool("explain_code", {"code": code_to_review})
            print("Code Explanation Result:", result)

# Run the main function
asyncio.run(main())
