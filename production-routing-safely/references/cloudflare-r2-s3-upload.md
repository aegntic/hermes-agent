# Cloudflare R2 S3-compatible upload — minimal working template

Use this when you need to upload a file to R2 from a script using only Python stdlib (no `boto3`). Tested with urllib + hmac + hashlib, works on Next.js / Node / Python environments where `boto3` isn't installed.

## Endpoint

```
https://{account_id}.r2.cloudflarestorage.com
```

For EU jurisdiction:
```
https://{account_id}.eu.r2.cloudflarestorage.com
```

Account ID is the 32-char hex string from the Cloudflare dashboard right sidebar. Wrong jurisdiction → 404 `NoSuchBucket` even when the bucket exists.

## Credentials

Two separate auth systems share a Cloudflare account:
- **API token** (`cfat_...` / `cfut_...`): for Cloudflare REST API like `/r2/buckets`
- **Access key + secret**: for S3-compatible data API (PUT/GET/HEAD on objects)

The "R2 Account Token" creation UI bundles both for convenience. Use the S3 creds for object operations.

## Canonical request — the only thing that matters

The canonical URI in the AWS Signature V4 calculation **must include the bucket name** when using path-style addressing. Forgetting this is the most common bug.

```python
# WRONG — gives 404 NoSuchBucket even on a real bucket
canonical_uri = f"/{key}"

# RIGHT
canonical_uri = f"/{bucket}/{key}"
```

The bucket is part of the path. Don't try to use subdomains or virtual hosts with R2.

## Minimal working example

```python
import hmac, hashlib, urllib.request, urllib.error
from datetime import datetime, timezone

ENDPOINT = "https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com"
ACCESS_KEY = "..."
SECRET_KEY = "..."
BUCKET = "your-bucket"
KEY = "path/to/object.png"

def sign(key, msg):
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

def put(local_path, key):
    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")
    host = ENDPOINT.replace("https://", "")

    with open(local_path, "rb") as f:
        body = f.read()
    payload_hash = hashlib.sha256(body).hexdigest()

    canonical_headers = (
        f"content-length:{len(body)}\n"
        f"content-type:image/png\n"
        f"host:{host}\n"
        f"x-amz-content-sha256:{payload_hash}\n"
        f"x-amz-date:{amz_date}\n"
    )
    signed_headers = "content-length;content-type;host;x-amz-content-sha256;x-amz-date"

    # CRITICAL: include bucket in the canonical URI
    canonical_request = (
        f"PUT\n/{BUCKET}/{key}\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    )
    credential_scope = f"{date_stamp}/auto/s3/aws4_request"
    string_to_sign = (
        f"AWS4-HMAC-SHA256\n{amz_date}\n{credential_scope}\n"
        f"{hashlib.sha256(canonical_request.encode()).hexdigest()}"
    )

    k_date = sign(("AWS4" + SECRET_KEY).encode(), date_stamp)
    k_region = sign(k_date, "auto")
    k_service = sign(k_region, "s3")
    k_signing = sign(k_service, "aws4_request")
    signature = hmac.new(k_signing, string_to_sign.encode(), hashlib.sha256).hexdigest()

    auth = (
        f"AWS4-HMAC-SHA256 Credential={ACCESS_KEY}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )

    url = f"{ENDPOINT}/{BUCKET}/{key}"
    req = urllib.request.Request(url, data=body, method="PUT")
    req.add_header("Authorization", auth)
    req.add_header("x-amz-date", amz_date)
    req.add_header("x-amz-content-sha256", payload_hash)
    req.add_header("Content-Type", "image/png")
    req.add_header("Content-Length", str(len(body)))

    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.headers.get("ETag")
```

## Diagnosing "NoSuchBucket" / 404 on PUT

A 404 with `NoSuchBucket` code on a real bucket means one of:

1. **Canonical URI bug** — bucket missing from the path. Most common.
2. **Wrong jurisdiction endpoint** — try `*.eu.r2.cloudflarestorage.com` if the data is EU-stored.
3. **Credentials lack object-data scope** — verify the access key was created with object read/write, not just bucket management.

Quick diagnostic: HEAD on `/bucket/anything-not-uploaded` returns 404 with empty body if the bucket exists (regardless of credential scope) vs. 403/401 if auth fails.

```python
# probe: does auth work at all?
req = urllib.request.Request(f"{ENDPOINT}/{BUCKET}/probe")
req.add_header("Authorization", <signed>)
# method=HEAD
```

If HEAD returns 404 → auth and path are fine, you have a PUT bug.
If HEAD returns 403 → credentials issue, check the S3 key/secret.

## Making the bucket public

R2 has three public-serving options:

1. **r2.dev subdomain** — `https://{bucket}.r2.dev/{key}`. Enable via the dashboard or `PUT /accounts/{id}/r2/buckets/{name}/domains` with `{ "domain": "<bucket>" }` for the auto-generated one. Requires the R2 management scope on the API token.

2. **Custom domain** — point a CNAME at the bucket via Workers or directly. Dashboard: R2 → bucket → Settings → Custom Domains.

3. **Presigned URLs** — generate time-limited signed URLs in your app. No bucket config change. Cost: URLs are long (~200 chars), expiry must be longer than the asset's expected life.

The r2.dev subdomain is the laziest for static assets like logos and brand marks. Custom domain is what you want for production traffic.

## API for bucket listing

```python
# ListBuckets — uses /r2/buckets endpoint, no bucket in path
# Canonical URI is just "/" (or empty), and ListBuckets works.
# This is why ListBuckets succeeds even when PUT fails — different
# signing path.

import hmac, hashlib, urllib.request
from datetime import datetime, timezone

def list_buckets(creds):
    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")
    host = ENDPOINT.replace("https://", "")
    payload_hash = hashlib.sha256(b"").hexdigest()
    canonical_headers = f"host:{host}\nx-amz-content-sha256:{payload_hash}\nx-amz-date:{amz_date}\n"
    signed_headers = "host;x-amz-content-sha256;x-amz-date"
    # Note: empty path is "/" for ListBuckets
    canonical_request = f"GET\n/\n?max-keys=100\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    # ... signing as before
```

`?max-keys=100` is required; `?list-type=2` (the S3 v2 form) returns `501 NotImplemented` from R2.
