# MCP Server Design

## Overview

The MCP server wraps the vhelpcc.com Wix backend API, exposing structured tools for querying VIT past year question papers (PYQs). It talks directly to the same backend the website uses — no scraping required.

## Architecture

```
MCP Client (Claude / IDE)
        │
        ▼
  MCP Server (Python)
        │  constructs .r payload, Base64URL-encodes it
        ▼
GET https://www.vhelpcc.com/_api/cloud-data/v2/items/query?.r=<encoded>
        │
        ▼
   Wix Cloud Data API  (collection: Jobs1)
```

## Request Flow

1. Tool receives structured arguments (subject, cat, year, slot, etc.)
2. Server builds the filter dict and wraps it in the full query payload.
3. Payload is Base64URL-encoded into the `.r` parameter.
4. Server issues a plain `GET` — no auth header needed.
5. Response JSON is parsed and returned to the client as structured data.

## Key Constants

```python
BASE_URL   = "https://www.vhelpcc.com/_api/cloud-data/v2/items/query"
APP_ID     = "b091403a-daac-4232-936a-eef0d11510b9"
COLLECTION = "Jobs1"
```

## See Also

- [API.md](API.md) — endpoint and filter reference
- [TOOLS.md](TOOLS.md) — tool definitions and schemas
- [MODELS.md](MODELS.md) — data models
