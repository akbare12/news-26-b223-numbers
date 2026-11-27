#!/usr/bin/env python3
"""news-26-b223-numbers: copy the rendered front page to the grader output dir.
(r1: 39 stories, 13 pins — same copy contract, re-verified by stdlib-venv sim.)

Stdlib only (os, shutil, hashlib, sys). The image itself is rendered at
build time by gen.py (Pillow) and committed as entry.png next to this file;
this script only copies it, so it runs in the grader's stdlib-only venv.

Contract (proven by the b170 run_completes failure): copy with
shutil.copyfile straight to the destination and chmod the FILE to 0644.
Never use tempfile.mkstemp() + os.replace() (mkstemp makes mode 0600, which
the scorer running as another user cannot read), and never chmod a
directory. Destination is os.path.join(os.environ.get(
'MAKEFUN_OUTPUT_DIR', 'out'), 'entry.png').
"""
import hashlib
import os
import shutil
import sys

ENTRY = "entry.png"


def repo_file(name):
    """Path of a file shipped in this repo, next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, name)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, ENTRY)


def main():
    src = repo_file(ENTRY)
    if not os.path.isfile(src):
        print("missing %s next to main.py" % ENTRY, file=sys.stderr)
        return 1
    src_size = os.path.getsize(src)
    if src_size == 0 or src_size > 1024 * 1024:
        print("entry.png size out of range: %d bytes" % src_size, file=sys.stderr)
        return 1
    dst = output_path()
    parent = os.path.dirname(os.path.abspath(dst))
    if parent:
        # Only the output directory is created; its mode is left alone.
        os.makedirs(parent, exist_ok=True)
    # Plain copyfile: the new file inherits a readable mode, then force 0644
    # on the FILE only so the scorer (another user) can read it.
    # r1: contract unchanged; re-verified by the stdlib-venv simulation.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    dst_size = os.path.getsize(dst)
    if dst_size != src_size:
        print("size mismatch after copy: %d != %d" % (dst_size, src_size),
              file=sys.stderr)
        return 1
    if sha256_of(dst) != sha256_of(src):
        print("sha256 mismatch after copy", file=sys.stderr)
        return 1
    mode = os.stat(dst).st_mode & 0o777
    if mode != 0o644:
        print("output mode is %o, expected 644" % mode, file=sys.stderr)
        return 1
    print("copied %s -> %s (%d bytes, sha256 %s, mode 644)"
          % (src, dst, dst_size, sha256_of(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
