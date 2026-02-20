from mcp.server.fastmcp import FastMCP

# Crea server MCP
mcp = FastMCP("Example Server")

# =========================
# TOOLS
# =========================

@mcp.tool()
def add(a: int, b: int) -> int:
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    return a * b


# =========================
# RESOURCES
# =========================

@mcp.resource("docs://intro")
def intro_document() -> str:
    return """
    This is an example MCP resource.
    It contains documentation text that can be used
    by an AI agent as background context.
    """

# Avvia server stdio
if __name__ == "__main__":
    mcp.run()