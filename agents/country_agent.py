from .compat import Agent

# Sub-agent: Country
country_agent = Agent(
    name="country_checker",
    instruction="""
    You ONLY check if countries mismatch.

    Use check_country_tool.

    Return ONLY a number (0-3)
    """,
    server_names=["fastmcp"]
)
