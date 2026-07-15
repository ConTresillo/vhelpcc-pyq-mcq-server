"""MCP server exposing vhelpcc PYQ tools."""

from mcp.server.fastmcp import FastMCP

from vhelpcc_mcp import api

mcp = FastMCP("vhelpcc")


@mcp.tool()
def search_pyqs(
    subject: str = "",
    cat: str = "",
    year: str = "",
    slot: str = "",
    offset: int = 0,
    limit: int = 50,
) -> dict:
    """
    Search for past year question papers.

    - subject: subject code, e.g. "BCSE306L"
    - cat: exam type — "CAT 1", "CAT 2", or "FAT"
    - year: academic year, e.g. "25-26"
    - slot: time slot, e.g. "F1", "E1"
    - offset / limit: pagination

    Returns a list of items each with id, subject, exam, year, slot, uploader fields.
    Pass item ids to download_pyq or batch_download_pyqs to get the actual PDFs.
    """
    data = api.search_pyqs(
        subject=subject or None,
        cat=cat or None,
        year=year or None,
        slot=slot or None,
        offset=offset,
        limit=limit,
    )
    items = [
        {
            "id": item.get("id"),
            "subject": item.get("data", {}).get("jobType"),
            "exam": item.get("data", {}).get("jobType1"),
            "year": item.get("data", {}).get("order"),
            "slot": item.get("data", {}).get("slot"),
            "uploader": item.get("data", {}).get("title"),
        }
        for item in data.get("dataItems", [])
    ]
    return {
        "items": items,
        "total": data.get("pagingMetadata", {}).get("total"),
        "offset": offset,
        "count": len(items),
    }


@mcp.tool()
def download_pyq(id: str) -> dict:
    """
    Download a single PYQ paper to ~/Downloads/vhelpcc/ and return the local file path.

    - id: item id from search_pyqs results

    Returns {"file": "/path/to/file.pdf", "filename": "...", "size_kb": ...} or an error dict.
    Override the save directory with the VHELPCC_DOWNLOAD_DIR environment variable.
    """
    return api.download_pyq(id)


@mcp.tool()
def batch_download_pyqs(
    ids: list[str],
    max_concurrent: int = 4,
) -> dict:
    """
    Download multiple PYQ papers concurrently to ~/Downloads/vhelpcc/.

    - ids: list of item ids from search_pyqs results
    - max_concurrent: how many downloads to run in parallel (default 4, override with VHELPCC_MAX_CONCURRENT env var)

    Returns {"downloaded": [...], "errors": [...], "total": N, "success": N, "failed": N}.
    """
    return api.batch_download_pyqs(ids, max_concurrent=max_concurrent)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
