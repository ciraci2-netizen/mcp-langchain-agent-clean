import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from langchain.agents import create_agent


async def main():

    # 1️⃣ Start MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["my_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            # =========================
            # LOAD TOOLS
            # =========================
            tool_list = await session.list_tools()

            print("\n=== TOOLS AVAILABLE ===")
            for t in tool_list.tools:
                print("-", t.name)
            print("========================\n")

            tools = []

            for t in tool_list.tools:

                async def tool_wrapper(name=t.name, **kwargs):
                    result = await session.call_tool(name, kwargs)
                    return result.content[0].text

                tools.append(
                    StructuredTool.from_function(
                        name=t.name,
                        description=t.description,
                        coroutine=tool_wrapper,
                    )
                )

            # =========================
            # LOAD RESOURCES
            # =========================
            resources = await session.list_resources()

            resource_context = ""

            print("=== RESOURCES AVAILABLE ===")
            if resources.resources:
                for r in resources.resources:
                    print("-", r.uri)

                for r in resources.resources:
                    content = await session.read_resource(r.uri)
                    resource_context += content.contents[0].text + "\n\n"
            else:
                print("No resources found.")
            print("============================\n")

            # =========================
            # CREATE LLM
            # =========================
            llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0,
            )

            # =========================
            # CREATE AGENT
            # =========================
            system_prompt = f"""
You are an advanced MCP-enabled AI agent.

You have access to:
- MCP tools (for calculations)
- MCP resources (documentation)

MCP Resources:

{resource_context}

Use tools when calculation is required.
Use documentation when contextual explanation is required.
"""

            agent = create_agent(
                model=llm,
                tools=tools,
                system_prompt=system_prompt,
            )

            # =========================
            # TEST QUERIES
            # =========================
            test_queries = [
                "What is 7 multiplied by 8?",
                "Summarize the MCP documentation available to you.",
                "Add 123 and 456.",
            ]

            for query in test_queries:

                print(f"\n=== USER QUERY: {query} ===")

                result = await agent.ainvoke({"input": query})

                # 🔥 CORRETTO OUTPUT ACCESS
                final_message = result["messages"][-1].content

                print("=== AGENT RESPONSE ===")
                print(final_message)
                print("=======================\n")


if __name__ == "__main__":
    asyncio.run(main())