# Data Models

## Collection: `Jobs1`

The Wix Cloud Data collection that stores all PYQ records. The name is an internal Wix identifier — not meaningful.

## Paper Item

Fields observed in API responses:

| Field      | Type   | Description                                      |
| ---------- | ------ | ------------------------------------------------ |
| `_id`      | string | Wix item ID (UUID)                               |
| `jobType`  | string | Subject code — `BCSE306L`, `BCSE101L`, etc.     |
| `jobType1` | string | Exam category — `CAT 1` or `CAT 2`              |
| `slot`     | string | Time slot — `F1`, `E1`, `A1`, etc.              |
| `order`    | string | Academic year — `25-26`, `24-25`, etc.          |
| `title`    | string | Faculty name / uploader                          |
| `paperPdf` | object | Wix media reference for the PDF file            |

## PDF Reference

The `paperPdf` field is a Wix media descriptor. The resolved download URL follows the pattern:

```
https://static.parastorage.com/services/wix-media/...
```

or

```
https://<site-id>.usrfiles.com/ugd/<path>
```

Resolve via Wix's media URL builder or by following the redirect from the `wix:document://` URI.

## Query Response Envelope

```json
{
  "dataItems": [ { "id": "...", "data": { ...fields... } } ],
  "pagingMetadata": {
    "count": 12,
    "offset": 0,
    "total": 47,
    "tooManyToCount": false
  }
}
```
