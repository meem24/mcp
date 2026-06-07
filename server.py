import os
from typing import Any

import psycopg
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("Company Database MCP", json_response=True)


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        dbname=os.getenv("DB_NAME", "company_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
    )


@mcp.tool()
def search_bank(query: str) -> list[dict[str, Any]]:
    """Search banks by bank name or SWIFT/BIC code."""

    sql = """
        SELECT
            name,
            bank_swift_code
        FROM bank
        WHERE name ILIKE %(search)s
           OR bank_swift_code ILIKE %(search)s
        LIMIT 10;
    """

    search_value = f"%{query}%"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, {"search": search_value})
            rows = cur.fetchall()

    results = []

    for row in rows:
        results.append(
            {
                "name": row[0],
                "bank_swift_code": row[1],
            }
        )

    return results


if __name__ == "__main__":
    mcp.run(transport="streamable-http")