# vhelpcc MCP Server

Gives Claude access to the vhelpcc.com past year question paper (PYQ) database and lets it download PDFs directly to your machine.

## Start the server

```bash
npx @modelcontextprotocol/inspector python -m vhelpcc_mcp.server
```

Open the printed URL (includes session token) in your browser to reach the Inspector UI.

## Tools

### `search_pyqs`
Search the PYQ database. All parameters are optional — omit any to broaden the search.

| Param | Type | Example | Notes |
|---|---|---|---|
| `subject` | string | `"BCSE306L"` | Subject code |
| `cat` | string | `"CAT 1"` | Exam type: `"CAT 1"`, `"CAT 2"`, or `"FAT"` |
| `year` | string | `"25-26"` | Academic year |
| `slot` | string | `"F1"` | Time slot |
| `offset` | int | `0` | Pagination offset |
| `limit` | int | `50` | Max results (max 100) |

Returns `{ items: [...], total, offset, count }`. Each item has: `id`, `subject`, `exam`, `year`, `slot`, `uploader`.

**Typical flow:** search → grab item `id`s → download.

### `download_pyq`
Download a single paper PDF to `~/Downloads/vhelpcc/`.

| Param | Type | Example |
|---|---|---|
| `id` | string | `"abc-123"` |

Returns `{ file, filename, url, size_kb }` or `{ error, message }`.

### `batch_download_pyqs`
Download multiple papers concurrently.

| Param | Type | Default | Notes |
|---|---|---|---|
| `ids` | string[] | — | List of item ids from `search_pyqs` |
| `max_concurrent` | int | `4` | Parallel download limit |

Returns `{ downloaded: [...], errors: [...], total, success, failed }`.

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `VHELPCC_DOWNLOAD_DIR` | `~/Downloads/vhelpcc` | Where PDFs are saved |
| `VHELPCC_MAX_CONCURRENT` | `4` | Default concurrency for batch downloads |

```bash
VHELPCC_DOWNLOAD_DIR=/tmp/pyqs npx @modelcontextprotocol/inspector python -m vhelpcc_mcp.server
```

## Example session

```
# Find all CAT 1 papers for BCSE306L
search_pyqs(subject="BCSE306L", cat="CAT 1")
→ { items: [{id: "abc", ...}, {id: "def", ...}], total: 5, ... }

# Download all of them at once
batch_download_pyqs(ids=["abc", "def", ...], max_concurrent=4)
→ { downloaded: [{file: "~/Downloads/vhelpcc/BCSE306L_CAT1_25-26_F1.pdf", ...}], success: 5, failed: 0 }
```

## How auth works

The server automatically fetches a Wix signed instance token before every API call (two-step: `/_api/v1/access-tokens` → `/_api/v2/dynamicmodel`). Tokens are cached for 30 minutes. No manual login needed.
