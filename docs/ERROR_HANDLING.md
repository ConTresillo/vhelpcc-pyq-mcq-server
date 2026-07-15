# Error Handling

## HTTP Errors

| Status | Meaning                               | Action                                                     |
| ------ | ------------------------------------- | ---------------------------------------------------------- |
| 400    | Malformed `.r` payload                | Log the payload, raise `ValueError` with a clear message  |
| 401    | Auth token required / expired         | Attempt token refresh; surface to caller if refresh fails |
| 403    | Access denied                         | Surface to caller; API may have become private            |
| 404    | Item not found                        | Return `None` from `get_pyq` / `download_pyq`            |
| 429    | Rate limited                          | Exponential back-off with jitter (max 3 retries)          |
| 5xx    | Wix backend error                     | Retry once after 2 s; surface on second failure           |

## Retry Policy

```python
import time, random, httpx

def fetch_with_retry(url: str, retries: int = 3) -> httpx.Response:
    for attempt in range(retries):
        resp = httpx.get(url, timeout=10)
        if resp.status_code == 429 or resp.status_code >= 500:
            if attempt < retries - 1:
                time.sleep((2 ** attempt) + random.uniform(0, 1))
                continue
        resp.raise_for_status()
        return resp
    raise RuntimeError("Max retries exceeded")
```

## MCP Error Responses

Return structured errors so the client can handle them gracefully:

```python
{"error": "NOT_FOUND", "message": "No paper with id <id>"}
{"error": "RATE_LIMITED", "message": "Upstream API rate limit hit; retry after 30 s"}
{"error": "API_ERROR", "message": "Upstream returned 500", "status": 500}
```
