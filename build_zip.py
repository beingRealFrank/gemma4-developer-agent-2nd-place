"""Build a deterministic submission.zip from a bundle directory.

Usage: python -I harness/build_zip.py harness/bundles/<tag> build/<tag>.zip
Files are added sorted, with fixed timestamps and 0644 permissions, so the same
bundle always produces the same bytes. Prints the sha256 for lb_history.csv.
"""
import hashlib
import sys
import zipfile
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.parent.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in src.rglob("*") if p.is_file() and not p.name.startswith("."))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in files:
        if p.is_symlink():
            sys.exit(f"symlink in bundle: {p}")
        info = zipfile.ZipInfo(p.relative_to(src).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(info, p.read_bytes())
print(out, hashlib.sha256(out.read_bytes()).hexdigest()[:12], f"{len(files)} files")
