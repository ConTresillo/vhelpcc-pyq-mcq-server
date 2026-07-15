# Testing

## Unit Tests

### `.r` encoder/decoder round-trip

```python
def test_encode_decode_roundtrip():
    payload = {
        "dataCollectionId": "Jobs1",
        "query": {"filter": {"jobType": "BCSE306L"}, "paging": {"offset": 0, "limit": 12}, "fields": []},
        "returnTotalCount": True,
        "environment": "LIVE",
        "appId": "b091403a-daac-4232-936a-eef0d11510b9"
    }
    assert decode_r(encode_r(payload)) == payload
```

### Filter builder

```python
def test_filter_subject_and_cat():
    f = build_filter(subject="BCSE306L", cat="CAT 1")
    assert f == {"jobType": "BCSE306L", "jobType1": "CAT 1"}

def test_filter_empty():
    f = build_filter()
    assert f == {}
```

## Integration Tests

These hit the live API — run with `pytest -m integration`.

```python
import pytest, httpx

@pytest.mark.integration
def test_live_search_returns_results():
    results = search_pyqs(subject="BCSE306L", cat="CAT 1")
    assert len(results) > 0
    assert "paperPdf" in results[0]

@pytest.mark.integration
def test_live_empty_filter_returns_items():
    results = search_pyqs()
    assert len(results) > 0
```

## Fixtures / Mocks

For CI without network access, record a real response and use it as a fixture:

```python
# conftest.py
@pytest.fixture
def mock_api(respx_mock):
    respx_mock.get("https://www.vhelpcc.com/_api/cloud-data/v2/items/query").mock(
        return_value=httpx.Response(200, json=FIXTURE_RESPONSE)
    )
```

## What to Cover

- [ ] `encode_r` / `decode_r` round-trip
- [ ] All filter combinations in `build_filter`
- [ ] `search_pyqs` with each optional param
- [ ] `get_pyq` found / not found
- [ ] `download_pyq` URL resolution
- [ ] Retry logic on 429 and 500
- [ ] Cache hit / miss / expiry
