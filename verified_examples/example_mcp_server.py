"""Small stdio MCP server used by the verified Chapter 9 example."""

from mcp.server.fastmcp import FastMCP


server = FastMCP("books-on-ai-catalog")


@server.tool()
def search_books(query: str) -> list[dict[str, str]]:
    """Return local catalog entries whose title or description matches query."""
    catalog = [
        {
            "title": "The Complete Google Agent ADK Blueprint",
            "description": "Build, connect, evaluate, and operate AI agents.",
        },
        {
            "title": "The Complete ADK-Rust Blueprint",
            "description": "Build production agent systems in Rust.",
        },
    ]
    terms = query.casefold().split()
    return [
        book
        for book in catalog
        if any(term in f"{book['title']} {book['description']}".casefold() for term in terms)
    ]


if __name__ == "__main__":
    server.run(transport="stdio")
