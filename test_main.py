#!/usr/bin/env python3
"""Tests for news-image-20261205 v4 (stdlib only, no network)."""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run_main(outdir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=outdir)
    return subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                          env=env, capture_output=True, text=True, timeout=60)


def test_png_valid():
    with open(os.path.join(HERE, "entry.png"), "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(data) <= 1048576, "over 1 MiB: %d" % len(data)
    # IHDR: width/height at bytes 16..24, big-endian
    w = int.from_bytes(data[16:20], "big")
    h = int.from_bytes(data[20:24], "big")
    assert (w, h) == (1024, 1024), "size %dx%d" % (w, h)
    print("test_png_valid: PASS (%dx%d, %d bytes)" % (w, h, len(data)))


def test_main_copies():
    out1 = os.path.join(HERE, "out-test-1")
    out2 = os.path.join(HERE, "out-test-2")
    for d in (out1, out2):
        os.makedirs(d, exist_ok=True)
    r1 = run_main(out1)
    r2 = run_main(out2)
    assert r1.returncode == 0, r1.stderr
    assert r2.returncode == 0, r2.stderr
    with open(os.path.join(HERE, "entry.png"), "rb") as fh:
        want = hashlib.sha256(fh.read()).hexdigest()
    for d in (out1, out2):
        with open(os.path.join(d, "entry.png"), "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        assert got == want, "output differs from entry.png"
    print("test_main_copies: PASS (2 clean-dir runs byte-identical)")


def test_stdlib_only():
    with open(os.path.join(HERE, "main.py")) as fh:
        src = fh.read()
    imports = [ln.strip() for ln in src.splitlines()
               if ln.strip().startswith(("import ", "from "))]
    allowed = {"os", "shutil", "sys"}
    for imp in imports:
        mod = imp.split()[1].split(".")[0]
        assert mod in allowed, "non-stdlib import: %s" % imp
    print("test_stdlib_only: PASS (%s)" % ", ".join(imports))


if __name__ == "__main__":
    test_png_valid()
    test_main_copies()
    test_stdlib_only()
    print("ALL TESTS PASSED")
