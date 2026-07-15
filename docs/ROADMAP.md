# Roadmap

## Discovered (done)

- [x] Identified the real backend endpoint: `/_api/cloud-data/v2/items/query`
- [x] Decoded the `.r` Base64URL parameter format
- [x] Mapped the `Jobs1` collection and its filter fields (`jobType`, `jobType1`, `slot`, `order`, `title`, `paperPdf`)
- [x] Confirmed the API is publicly accessible — no auth required
- [x] Identified the PDF field and download URL pattern

## Next Steps

- [ ] **Enumerate all subject codes** — query with `filter: {}` and collect distinct `jobType` values to build the `list_subjects()` tool
- [ ] **Resolve PDF URLs** — confirm the `wix:document://` → CDN URL resolution path for `download_pyq`
- [ ] **Implement the MCP server** — wire up the four tools against the live API (see [TOOLS.md](TOOLS.md))
- [ ] **Add caching** — in-memory cache for search results and subject list (see [CACHE.md](CACHE.md))
- [ ] **Add tests** — unit tests for encoder/filter builder, integration tests against live API (see [TESTING.md](TESTING.md))
- [ ] **Handle auth fallback** — if the API starts requiring the Wix viewer token, implement token extraction from the page bootstrap

## Open Questions

- Does `filter: {}` return all papers, or does the API require at least one filter field?
- What is the maximum `limit` the API accepts?
- Are there other collections beyond `Jobs1` (e.g. for FAT / end-semester papers)?
- How stable is the `appId` constant across Wix site rebuilds?
