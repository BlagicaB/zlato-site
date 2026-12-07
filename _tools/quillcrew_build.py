#!/usr/bin/env python3
"""Encrypt the Quill Crew applicant data for zlato.co/quill-crew-a3d2af62/.

The repo is public, so the plaintext applicant list must never be committed.
Write the plaintext to a file OUTSIDE this repo, then run:

    QC_PASSWORD='...' python3 _tools/quillcrew_build.py /tmp/applicants.json

It writes quill-crew-a3d2af62/data.enc.json (AES-256-GCM, key from
PBKDF2-SHA256 with 600,000 iterations), which the page decrypts in the browser.
The password is never stored in this repo.

Plaintext schema (see _tools/README-quillcrew.md):
{"updated": "Dec 7, 2026", "applicants": [{"n","t","v","s","y","m","sc","p","links","x","reel","c","how","flags"}]}
"""
import base64, json, os, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 600_000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "quill-crew-a3d2af62", "data.enc.json")
KEYS = {"n", "t", "v", "s", "y", "m", "sc", "p", "links", "x", "reel", "c", "how", "flags"}


def main(src):
    pw = os.environ.get("QC_PASSWORD")
    if not pw:
        sys.exit("Set QC_PASSWORD")
    if os.path.abspath(src).startswith(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
        sys.exit("Keep the plaintext file outside the repo")
    data = json.load(open(src))
    apps = data["applicants"]
    assert isinstance(apps, list) and apps, "no applicants"
    for a in apps:
        missing = KEYS - set(a)
        assert not missing, f"{a.get('n')} missing {missing}"
        assert a["sc"] is None or (len(a["sc"]) == 6 and all(v in (1, 2, 3) for v in a["sc"])), a["n"]
    names = [a["n"] for a in apps]
    assert len(names) == len(set(names)), "duplicate names"
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(pw.encode())
    ct = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    json.dump({"v": 1, "iter": ITER, "salt": b(salt), "iv": b(iv), "ct": b(ct)}, open(OUT, "w"))
    print(f"Encrypted {len(apps)} applicants -> {OUT}")


def decrypt(dst):
    """Write the current plaintext to dst (outside the repo) so it can be merged."""
    pw = os.environ.get("QC_PASSWORD")
    if not pw:
        sys.exit("Set QC_PASSWORD")
    if os.path.abspath(dst).startswith(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
        sys.exit("Keep the plaintext file outside the repo")
    e = json.load(open(OUT))
    d = lambda x: base64.b64decode(x)
    key = PBKDF2HMAC(hashes.SHA256(), 32, d(e["salt"]), e["iter"]).derive(pw.encode())
    pt = AESGCM(key).decrypt(d(e["iv"]), d(e["ct"]), None)
    open(dst, "w").write(json.dumps(json.loads(pt), ensure_ascii=False, indent=1))
    print(f"Decrypted current data -> {dst}")


if __name__ == "__main__":
    if sys.argv[1] == "--decrypt":
        decrypt(sys.argv[2])
    else:
        main(sys.argv[1])
