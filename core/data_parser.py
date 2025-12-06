"""Translate natural language to pandas queries or SQL (placeholder).
"""

def parse_query(nl_query: str) -> str:
    """Return a placeholder structured query or pandas operation."""
    # TODO: implement NLP -> SQL / pandas translation
    return f"SELECT * FROM data WHERE (placeholder for: {nl_query[:60]})"
