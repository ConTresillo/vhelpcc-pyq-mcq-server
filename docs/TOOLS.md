# MCP Tools

## `list_subjects()`

Returns all unique subject codes available in the `Jobs1` collection.

**Implementation:** query with `filter: {}` and extract distinct `jobType` values, or maintain a local mapping of known codes.

---

## `search_pyqs(subject, cat, year, slot)`

Search for past year question papers.

| Parameter | Type   | Required | Description                    |
| --------- | ------ | -------- | ------------------------------ |
| `subject` | string | No       | Subject code, e.g. `BCSE306L` |
| `cat`     | string | No       | `CAT 1` or `CAT 2`            |
| `year`    | string | No       | Academic year, e.g. `25-26`   |
| `slot`    | string | No       | Time slot, e.g. `F1`, `E1`    |

All parameters are optional — omitting all returns all papers (paginated).

**Returns:** list of paper objects with id, subject, exam type, year, slot, uploader, and PDF reference.

---

## `get_pyq(id)`

Fetch a single paper record by its Wix item ID.

**Returns:** full item object including `paperPdf` field.

---

## `download_pyq(id)`

Resolve and return the direct download URL for a paper's PDF.

The `paperPdf` field from the API is a Wix media reference (e.g. `wix:document://...`). This tool resolves it to the actual `filesusr.com` CDN URL.

**Returns:** `{ "url": "https://...filesusr.com/..." }`
