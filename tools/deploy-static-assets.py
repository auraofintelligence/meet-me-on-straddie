#!/usr/bin/env python3
import argparse
import base64
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request
import uuid

ACCOUNT = "8ec4bbe64bddc4086162119149e37ef8"
MAX_BYTES = 25 * 1024 * 1024
DENIED_SUFFIXES = {".py", ".pyc", ".ts", ".tsx", ".map", ".env", ".sqlite", ".db", ".pem", ".key"}

def scan(root):
    manifest, mapping = {}, {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if not path.is_file() or path.is_symlink() or any(part.startswith(".") for part in relative.parts):
            continue
        if path.suffix.lower() in DENIED_SUFFIXES:
            continue
        size = path.stat().st_size
        if size > MAX_BYTES:
            raise RuntimeError(f"Asset exceeds 25 MiB: {relative}")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if path.suffix.lower() == ".js":
            mime = "application/javascript"
        if path.suffix.lower() == ".webp":
            mime = "image/webp"
        digest = hashlib.md5(path.read_bytes() + mime.encode()).hexdigest()
        manifest["/" + relative.as_posix()] = {"hash": digest, "size": size}
        mapping[digest] = {"path": str(path.resolve()), "mime": mime, "size": size}
    if not manifest:
        raise RuntimeError("No public assets found")
    return manifest, mapping

def write_private(path, data):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as output:
        json.dump(data, output)
    os.chmod(path, 0o600)

def unwrap(data):
    if isinstance(data, dict) and "result" in data:
        return data["result"]
    return data

def main():
    parser = argparse.ArgumentParser(description="Prepare and upload Cloudflare Worker static assets")
    parser.add_argument("mode", choices=["manifest", "upload"])
    parser.add_argument("public_dir", type=Path)
    parser.add_argument("session_file", nargs="?", type=Path)
    parser.add_argument("completion_file", nargs="?", type=Path)
    parser.add_argument("--map-file", type=Path)
    parser.add_argument("--account-id", default=ACCOUNT)
    args = parser.parse_args()
    root = args.public_dir.resolve()
    manifest, mapping = scan(root)
    map_file = args.map_file or root.parent / (root.name + "-asset-upload-map.json")
    if args.mode == "manifest":
        write_private(map_file, {"root": str(root), "manifest": manifest, "files": mapping})
        print(json.dumps({"manifest": manifest}, separators=(",", ":")))
        return
    if not args.session_file or not args.completion_file:
        parser.error("upload requires session_file and completion_file")
    session_data = unwrap(json.loads(args.session_file.read_text()))
    token = session_data.get("jwt")
    buckets = session_data.get("buckets", [])
    if not token:
        raise RuntimeError("Upload session does not contain a JWT")
    if not buckets:
        write_private(args.completion_file, {"result": {"jwt": token}, "success": True})
        print("All assets already uploaded; completion token saved")
        return
    unknown = {digest for bucket in buckets for digest in bucket} - mapping.keys()
    if unknown:
        raise RuntimeError("Upload session hashes do not match current public assets; create a fresh session")
    progress_file = args.completion_file.with_suffix(args.completion_file.suffix + ".progress.json")
    session_id = hashlib.sha256(token.encode()).hexdigest()
    progress = {"session": session_id, "completed": [], "completion": None}
    if progress_file.exists():
        old = json.loads(progress_file.read_text())
        if old.get("session") == session_id:
            progress = old
    completion = progress.get("completion")
    endpoint = f"https://api.cloudflare.com/client/v4/accounts/{args.account_id}/workers/assets/upload?base64=true"
    for index, bucket in enumerate(buckets):
        if index in progress["completed"]:
            print(f"Bucket {index + 1}/{len(buckets)} previously uploaded")
            continue
        boundary = "cf-assets-" + uuid.uuid4().hex
        parts = []
        for digest in bucket:
            record = mapping[digest]
            path = Path(record["path"])
            parts.extend([
                ("--" + boundary + "\r\n").encode(),
                (f'Content-Disposition: form-data; name="{digest}"; filename="{digest}"\r\n').encode(),
                ("Content-Type: " + record["mime"] + "\r\n\r\n").encode(),
                base64.b64encode(path.read_bytes()),
                b"\r\n",
            ])
        parts.append(("--" + boundary + "--\r\n").encode())
        request = urllib.request.Request(endpoint, data=b"".join(parts), method="POST", headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "multipart/form-data; boundary=" + boundary,
        })
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                status = response.status
                data = json.load(response)
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"Bucket {index + 1} upload returned HTTP {error.code}; completion is unknown, do not automatically retry") from None
        if status not in (200, 201, 202):
            raise RuntimeError(f"Bucket {index + 1} upload returned HTTP {status}; completion is unknown, do not automatically retry")
        if not data.get("success", True):
            messages = [str(item.get("message", "API error")) for item in data.get("errors", []) if isinstance(item, dict)]
            safe_messages = [message.replace(token, "[redacted]") for message in messages]
            raise RuntimeError(f"Bucket {index + 1} API reported failure: " + "; ".join(safe_messages))
        result = unwrap(data)
        if isinstance(result, dict) and result.get("jwt"):
            completion = result["jwt"]
        elif data.get("jwt"):
            completion = data["jwt"]
        progress["completed"].append(index)
        progress["completion"] = completion
        write_private(progress_file, progress)
        print(f"Bucket {index + 1}/{len(buckets)} uploaded ({len(bucket)} assets, HTTP {status})", flush=True)
    if not completion:
        raise RuntimeError("All buckets returned success but no completion token was received")
    write_private(args.completion_file, {"result": {"jwt": completion}, "success": True, "uploaded_buckets": len(buckets)})
    print("Asset upload complete; completion token saved")

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Error: {type(error).__name__}: {error}", file=sys.stderr)
        sys.exit(1)
