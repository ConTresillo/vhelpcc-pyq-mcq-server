"""Low-level HTTP client for the vhelpcc.com Wix backend."""

import base64
import hashlib
import json
import os
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx

BASE_URL = "https://www.vhelpcc.com/_api/cloud-data/v2/items/query"
APP_ID = "b091403a-daac-4232-936a-eef0d11510b9"
COLLECTION = "Jobs1"
_DATA_APP_DEF_ID = "e593b0bd-b783-45b8-97c2-873d42aacaf4"
_SITE_BASE = "https://www.vhelpcc.com"

DEFAULT_DOWNLOAD_DIR = Path(os.environ.get("VHELPCC_DOWNLOAD_DIR", Path.home() / "Downloads" / "vhelpcc"))
DEFAULT_MAX_CONCURRENT = int(os.environ.get("VHELPCC_MAX_CONCURRENT", "4"))

# TTLs in seconds
TTL_SUBJECTS = 86400   # 24 h
TTL_SEARCH = 3600      # 1 h
TTL_ITEM = 86400       # 24 h
TTL_PDF_URL = 3600     # 1 h
TTL_TOKEN = 1800       # 30 min

_cache: dict[str, tuple[float, object]] = {}

_token_cache: tuple[float, str] | None = None  # (fetched_at, token)

_HEADERS = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "accept": "application/json, text/plain, */*",
    "referer": _SITE_BASE + "/",
}


def _fetch_instance_token() -> str:
    global _token_cache
    if _token_cache and time.time() - _token_cache[0] < TTL_TOKEN:
        return _token_cache[1]

    r1 = httpx.get(f"{_SITE_BASE}/_api/v1/access-tokens", headers=_HEADERS, timeout=30)
    r1.raise_for_status()
    sv = r1.json()["svSession"]

    r2 = httpx.get(
        f"{_SITE_BASE}/_api/v2/dynamicmodel",
        headers={**_HEADERS, "Cookie": f"svSession={sv}"},
        timeout=30,
    )
    r2.raise_for_status()
    token = r2.json()["apps"][_DATA_APP_DEF_ID]["instance"]

    _token_cache = (time.time(), token)
    return token


def encode_r(payload: dict) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def decode_r(value: str) -> dict:
    value += "=" * (-len(value) % 4)
    return json.loads(base64.urlsafe_b64decode(value))


def _cache_key(payload: dict) -> str:
    return hashlib.md5(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _cache_get(payload: dict, ttl: int) -> object | None:
    key = _cache_key(payload)
    entry = _cache.get(key)
    if entry and time.time() - entry[0] < ttl:
        return entry[1]
    return None


def _cache_set(payload: dict, value: object) -> None:
    key = _cache_key(payload)
    _cache[key] = (time.time(), value)


def build_filter(
    subject: str | None = None,
    cat: str | None = None,
    year: str | None = None,
    slot: str | None = None,
    title: str | None = None,
) -> dict:
    f: dict = {}
    if subject:
        f["jobType"] = subject
    if cat:
        f["jobType1"] = cat
    if year:
        f["order"] = year
    if slot:
        f["slot"] = slot
    if title:
        f["title"] = title
    return f


def build_payload(
    filter_dict: dict,
    offset: int = 0,
    limit: int = 50,
) -> dict:
    return {
        "dataCollectionId": COLLECTION,
        "query": {
            "filter": filter_dict,
            "paging": {"offset": offset, "limit": limit},
            "fields": [],
        },
        "referencedItemOptions": [],
        "returnTotalCount": True,
        "environment": "LIVE",
        "appId": APP_ID,
    }


def fetch_with_retry(url: str, retries: int = 3) -> httpx.Response:
    for attempt in range(retries):
        token = _fetch_instance_token()
        headers = {**_HEADERS, "authorization": token}
        resp = httpx.get(url, headers=headers, timeout=30)
        if resp.status_code == 401:
            global _token_cache
            _token_cache = None
            if attempt < retries - 1:
                continue
        if resp.status_code == 429 or resp.status_code >= 500:
            if attempt < retries - 1:
                time.sleep((2 ** attempt) + random.uniform(0, 1))
                continue
        if resp.status_code == 400:
            raise ValueError(f"Malformed request payload (HTTP 400): {url}")
        if resp.status_code == 401:
            raise PermissionError("API requires authentication — token fetch may have failed (HTTP 401)")
        if resp.status_code == 403:
            raise PermissionError("Access denied (HTTP 403)")
        if resp.status_code == 404:
            return resp
        resp.raise_for_status()
        return resp
    raise RuntimeError("Max retries exceeded")


def query(payload: dict, ttl: int = TTL_SEARCH) -> dict:
    cached = _cache_get(payload, ttl)
    if cached is not None:
        return cached  # type: ignore[return-value]
    url = f"{BASE_URL}?.r={encode_r(payload)}"
    resp = fetch_with_retry(url)
    data = resp.json()
    _cache_set(payload, data)
    return data


def search_pyqs(
    subject: str | None = None,
    cat: str | None = None,
    year: str | None = None,
    slot: str | None = None,
    offset: int = 0,
    limit: int = 50,
) -> dict:
    f = build_filter(subject=subject, cat=cat, year=year, slot=slot)
    payload = build_payload(f, offset=offset, limit=limit)
    return query(payload, ttl=TTL_SEARCH)


def get_pyq(item_id: str) -> dict | None:
    cache_payload = {"_type": "item", "_id": item_id}
    cached = _cache_get(cache_payload, TTL_ITEM)
    if cached is not None:
        return cached  # type: ignore[return-value]

    data = search_pyqs(limit=100)
    items = data.get("dataItems", [])
    total = data.get("pagingMetadata", {}).get("total", 0)
    offset = 100
    while len(items) < total and offset < total:
        page = search_pyqs(limit=100, offset=offset)
        items.extend(page.get("dataItems", []))
        offset += 100

    for item in items:
        if item.get("id") == item_id or item.get("data", {}).get("_id") == item_id:
            _cache_set(cache_payload, item)
            return item
    return None


def resolve_pdf_url(paper_pdf: object) -> str | None:
    if isinstance(paper_pdf, str):
        if paper_pdf.startswith("wix:document://"):
            parts = paper_pdf.replace("wix:document://v1/", "")
            file_id = parts.split("/")[0]
            return f"https://usc1.usrfiles.com/ugd/{file_id}"
        return paper_pdf
    if isinstance(paper_pdf, dict):
        return paper_pdf.get("url") or paper_pdf.get("src")
    return None


def _safe_filename(item: dict) -> str:
    d = item.get("data", {})
    parts = [
        d.get("jobType", ""),
        d.get("jobType1", "").replace(" ", ""),
        d.get("order", ""),
        d.get("slot", ""),
    ]
    name = "_".join(p for p in parts if p) or item.get("id", "paper")
    name = re.sub(r'[^\w\-.]', "_", name)
    return name + ".pdf"


def download_pyq(item_id: str, download_dir: Path | None = None) -> dict:
    dest_dir = download_dir or DEFAULT_DOWNLOAD_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)

    item = get_pyq(item_id)
    if item is None:
        return {"error": "NOT_FOUND", "message": f"No paper with id {item_id}"}

    paper_pdf = item.get("data", {}).get("paperPdf")
    url = resolve_pdf_url(paper_pdf)
    if url is None:
        return {"error": "NO_PDF", "message": "Paper has no PDF attached"}

    filename = _safe_filename(item)
    dest = dest_dir / filename

    if not dest.exists():
        resp = httpx.get(url, follow_redirects=True, timeout=60)
        resp.raise_for_status()
        dest.write_bytes(resp.content)

    return {
        "id": item_id,
        "file": str(dest),
        "filename": filename,
        "url": url,
        "size_kb": round(dest.stat().st_size / 1024, 1),
    }


def batch_download_pyqs(
    item_ids: list[str],
    download_dir: Path | None = None,
    max_concurrent: int = DEFAULT_MAX_CONCURRENT,
) -> dict:
    results: list[dict] = []
    errors: list[dict] = []

    def _dl(item_id: str) -> dict:
        try:
            return download_pyq(item_id, download_dir)
        except Exception as exc:
            return {"error": "DOWNLOAD_FAILED", "id": item_id, "message": str(exc)}

    with ThreadPoolExecutor(max_workers=max_concurrent) as pool:
        futures = {pool.submit(_dl, iid): iid for iid in item_ids}
        for fut in as_completed(futures):
            result = fut.result()
            if "error" in result:
                errors.append(result)
            else:
                results.append(result)

    return {
        "downloaded": results,
        "errors": errors,
        "total": len(item_ids),
        "success": len(results),
        "failed": len(errors),
    }
