# vhelpcc MCP Server

MCP server for searching and downloading VIT past year question papers from vhelpcc.com.

## Usage

Add to your MCP client config:

```json
{
  "mcpServers": {
    "vhelpcc": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/vhelpcc-mcp-server", "vhelpcc-mcp"]
    }
  }
}
```

## Tools

### `search_pyqs`
Search past year question papers.

**Parameters** (all optional):
- `subject` — e.g. `"BCSE306L"`
- `cat` — exam type: `"CAT 1"` or `"CAT 2"`
- `year` — academic year, e.g. `"25-26"`
- `slot` — time slot, e.g. `"F1"`, `"E1"`
- `offset` / `limit` — pagination

Returns `{items, total, offset, count}`.

### `download_pyq`
Download a single paper PDF.

**Parameter:**
- `id` — item id from search results

Returns `{file, filename, size_kb}`. Saves to `~/Downloads/vhelpcc/` by default (override with env `VHELPCC_DOWNLOAD_DIR`).

### `batch_download_pyqs`
Download multiple papers concurrently.

**Parameters:**
- `ids` — list of item ids
- `max_concurrent` — parallel downloads (default 4, override with env `VHELPCC_MAX_CONCURRENT`)

Returns `{downloaded, errors, total, success, failed}`.

## Example

Ask your AI: *"Find BCSE306L CAT 1 papers from 25-26 and download them."*
