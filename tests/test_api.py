"""Unit and integration tests for vhelpcc_mcp.api."""

import httpx
import pytest
import respx
from pathlib import Path

import vhelpcc_mcp.api as _api_mod
from vhelpcc_mcp.api import (
    build_filter,
    batch_download_pyqs,
    decode_r,
    download_pyq,
    encode_r,
    get_pyq,
    search_pyqs,
    BASE_URL,
    _SITE_BASE,
)

_ACCESS_TOKENS_URL = f"{_SITE_BASE}/_api/v1/access-tokens"
_DYNAMIC_MODEL_URL = f"{_SITE_BASE}/_api/v2/dynamicmodel"
_FAKE_TOKEN = "fake.token"

_ACCESS_TOKENS_RESP = {"svSession": "fake-sv-session", "visitorId": "v1"}
_DYNAMIC_MODEL_RESP = {
    "apps": {
        "e593b0bd-b783-45b8-97c2-873d42aacaf4": {"instance": _FAKE_TOKEN}
    }
}


def _mock_token_endpoints(r: respx.MockRouter) -> None:
    r.get(_ACCESS_TOKENS_URL).mock(return_value=httpx.Response(200, json=_ACCESS_TOKENS_RESP))
    r.get(_DYNAMIC_MODEL_URL).mock(return_value=httpx.Response(200, json=_DYNAMIC_MODEL_RESP))


@pytest.fixture(autouse=True)
def clear_cache():
    _api_mod._cache.clear()
    _api_mod._token_cache = None
    yield
    _api_mod._cache.clear()
    _api_mod._token_cache = None

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FIXTURE_ITEM = {
    "id": "abc-123",
    "data": {
        "_id": "abc-123",
        "jobType": "BCSE306L",
        "jobType1": "CAT 1",
        "slot": "F1",
        "order": "25-26",
        "title": "Dr. Smith",
        "paperPdf": "wix:document://v1/deadbeef1234/paper.pdf",
    },
}

FIXTURE_RESPONSE = {
    "dataItems": [FIXTURE_ITEM],
    "pagingMetadata": {"count": 1, "offset": 0, "total": 1, "tooManyToCount": False},
}


# ---------------------------------------------------------------------------
# Unit tests — encoder/decoder
# ---------------------------------------------------------------------------

def test_encode_decode_roundtrip():
    payload = {
        "dataCollectionId": "Jobs1",
        "query": {
            "filter": {"jobType": "BCSE306L"},
            "paging": {"offset": 0, "limit": 12},
            "fields": [],
        },
        "returnTotalCount": True,
        "environment": "LIVE",
        "appId": "b091403a-daac-4232-936a-eef0d11510b9",
    }
    assert decode_r(encode_r(payload)) == payload


def test_encode_no_padding():
    result = encode_r({"x": 1})
    assert "=" not in result


# ---------------------------------------------------------------------------
# Unit tests — filter builder
# ---------------------------------------------------------------------------

def test_filter_subject_and_cat():
    f = build_filter(subject="BCSE306L", cat="CAT 1")
    assert f == {"jobType": "BCSE306L", "jobType1": "CAT 1"}


def test_filter_empty():
    assert build_filter() == {}


def test_filter_all_fields():
    f = build_filter(subject="X", cat="CAT 2", year="25-26", slot="E1", title="Prof")
    assert f == {
        "jobType": "X",
        "jobType1": "CAT 2",
        "order": "25-26",
        "slot": "E1",
        "title": "Prof",
    }


def test_filter_none_values_excluded():
    f = build_filter(subject="X", cat=None)
    assert "jobType1" not in f


# ---------------------------------------------------------------------------
# Unit tests — mocked HTTP
# ---------------------------------------------------------------------------

@respx.mock
def test_search_pyqs_returns_items(respx_mock):
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=FIXTURE_RESPONSE))
    result = search_pyqs(subject="BCSE306L", cat="CAT 1")
    assert result["pagingMetadata"]["total"] == 1
    assert result["dataItems"][0]["id"] == "abc-123"


@respx.mock
def test_get_pyq_found(respx_mock):
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=FIXTURE_RESPONSE))
    item = get_pyq("abc-123")
    assert item is not None
    assert item["data"]["jobType"] == "BCSE306L"


@respx.mock
def test_get_pyq_not_found(respx_mock):
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=FIXTURE_RESPONSE))
    item = get_pyq("does-not-exist")
    assert item is None


@respx.mock
def test_download_pyq_wix_document(respx_mock, tmp_path):
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=FIXTURE_RESPONSE))
    respx_mock.get("https://usc1.usrfiles.com/ugd/deadbeef1234").mock(
        return_value=httpx.Response(200, content=b"%PDF-fake")
    )
    result = download_pyq("abc-123", download_dir=tmp_path)
    assert "file" in result
    assert "deadbeef1234" in result["url"]
    assert Path(result["file"]).exists()


@respx.mock
def test_download_pyq_not_found(respx_mock):
    empty = {
        "dataItems": [],
        "pagingMetadata": {"count": 0, "offset": 0, "total": 0, "tooManyToCount": False},
    }
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=empty))
    result = download_pyq("missing-id")
    assert result["error"] == "NOT_FOUND"


@respx.mock
def test_batch_download_not_found(respx_mock, tmp_path):
    empty = {
        "dataItems": [],
        "pagingMetadata": {"count": 0, "offset": 0, "total": 0, "tooManyToCount": False},
    }
    _mock_token_endpoints(respx_mock)
    respx_mock.get(BASE_URL).mock(return_value=httpx.Response(200, json=empty))
    result = batch_download_pyqs(["missing-1", "missing-2"], download_dir=tmp_path)
    assert result["failed"] == 2
    assert result["success"] == 0


# ---------------------------------------------------------------------------
# Integration tests — live API (run with: pytest -m integration)
# ---------------------------------------------------------------------------

@pytest.mark.integration
def test_live_search_returns_results():
    results = search_pyqs(subject="BCSE306L", cat="CAT 1")
    assert len(results.get("dataItems", [])) > 0
    assert "paperPdf" in results["dataItems"][0]["data"]


@pytest.mark.integration
def test_live_empty_filter_returns_items():
    results = search_pyqs()
    assert len(results.get("dataItems", [])) > 0


@pytest.mark.integration
def test_live_download_pyq(tmp_path):
    results = search_pyqs(subject="BCSE306L", cat="CAT 1", limit=1)
    items = results.get("dataItems", [])
    assert items
    item_id = items[0]["id"]
    result = download_pyq(item_id, download_dir=tmp_path)
    assert "file" in result
    assert Path(result["file"]).exists()
