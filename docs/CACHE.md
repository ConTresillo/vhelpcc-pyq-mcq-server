# Caching

## What to Cache

| Data              | TTL        | Reason                                             |
| ----------------- | ---------- | -------------------------------------------------- |
| Subject list      | 24 h       | Subject codes change only at semester boundaries   |
| Search results    | 1–6 h      | Papers rarely added mid-semester                   |
| Individual papers | 24 h       | Immutable once uploaded                            |
| PDF URLs          | 1 h        | CDN URLs may rotate; resolved links are shorter-lived |

## Strategy

Use an in-memory dict keyed on a hash of the `.r` payload for search results. For production use, a file-based or Redis cache is preferable.

```python
import hashlib, json, time

_cache: dict[str, tuple[float, any]] = {}

def cache_get(payload: dict, ttl: int):
    key = hashlib.md5(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    entry = _cache.get(key)
    if entry and time.time() - entry[0] < ttl:
        return entry[1]
    return None

def cache_set(payload: dict, value):
    key = hashlib.md5(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    _cache[key] = (time.time(), value)
```

## Authorization Token Caching

If the Wix viewer token ever becomes required, it should be treated as a session credential:

- Fetch once on server startup (or first request).
- Re-fetch on `401` / `403` responses.
- Do not persist to disk — tokens are session-scoped.
