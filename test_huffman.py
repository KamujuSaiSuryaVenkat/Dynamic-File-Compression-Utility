"""
test_huffman.py  —  Self-contained test runner for huffman_compress.py
Run:  python test_huffman.py
"""

import sys
import os
import tempfile
import importlib.util

# ── Load the module without triggering its __main__ block ── #
_MODULE_PATH = os.path.join(os.path.dirname(__file__), "huffman_compress.py")
_spec = importlib.util.spec_from_file_location("huffman_compress", _MODULE_PATH)
_mod  = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

HuffmanCompressor   = _mod.HuffmanCompressor
HuffmanDecompressor = _mod.HuffmanDecompressor

# ── Helpers ─────────────────────────────────────────────── #

_PASS = "[PASS]"
_FAIL = "[FAIL]"

def write_file(path: str, data: bytes) -> None:
    with open(path, "wb") as f:
        f.write(data)

def read_file(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()

# ── Test runner ──────────────────────────────────────────── #

def run_tests() -> None:
    tmp = tempfile.mkdtemp()
    failures = 0

    print("=" * 60)
    print("  HUFFMAN COMPRESSION — AUTOMATED TEST SUITE")
    print("=" * 60)

    # ── Test 1: Standard balanced text ──────────────────── #
    print("\nTest 1 | Possibility 1: Standard Balanced Text")
    try:
        src   = os.path.join(tmp, "t1_src.txt")
        comp  = os.path.join(tmp, "t1.bin")
        rec   = os.path.join(tmp, "t1_rec.txt")
        data  = (b"The quick brown fox jumps over the lazy dog. "
                 b"Pack my box with five dozen liquor jugs. "
                 b"Hello Huffman! DSA Project-1, IIT Delhi 2026. " * 10)
        write_file(src, data)
        ok_c = HuffmanCompressor().compress(src, comp)
        ok_d = HuffmanDecompressor().decompress(comp, rec)
        recovered = read_file(rec)
        assert ok_c and ok_d and recovered == data
        print(f"  {_PASS}  Round-trip verified. "
              f"({len(data)} B -> {os.path.getsize(comp)} B)")
    except Exception as exc:
        print(f"  {_FAIL}  {exc}")
        failures += 1

    # ── Test 2: Single-character file ───────────────────── #
    print("\nTest 2 | Possibility 2: Single-Character File (10 000 x 'a')")
    try:
        src2  = os.path.join(tmp, "t2_src.txt")
        comp2 = os.path.join(tmp, "t2.bin")
        rec2  = os.path.join(tmp, "t2_rec.txt")
        data2 = b"a" * 10_000
        write_file(src2, data2)
        ok_c = HuffmanCompressor().compress(src2, comp2)
        ok_d = HuffmanDecompressor().decompress(comp2, rec2)
        recovered2 = read_file(rec2)
        assert ok_c and ok_d and recovered2 == data2
        print(f"  {_PASS}  Round-trip verified. "
              f"({len(data2)} B -> {os.path.getsize(comp2)} B)")
    except Exception as exc:
        print(f"  {_FAIL}  {exc}")
        failures += 1

    # ── Test 3: Empty file ───────────────────────────────── #
    print("\nTest 3 | Possibility 3: Empty File")
    try:
        src3  = os.path.join(tmp, "t3_empty.txt")
        comp3 = os.path.join(tmp, "t3.bin")
        write_file(src3, b"")
        ok = HuffmanCompressor().compress(src3, comp3)
        assert ok is False, "Expected False for empty file"
        print(f"  {_PASS}  Graceful failure returned False as expected.")
    except Exception as exc:
        print(f"  {_FAIL}  {exc}")
        failures += 1

    # ── Test 4: Binary / non-ASCII data ─────────────────── #
    print("\nTest 4 | Possibility 4: Binary / Non-ASCII Asset (all 256 bytes)")
    try:
        src4  = os.path.join(tmp, "t4_binary.bin")
        comp4 = os.path.join(tmp, "t4.bin")
        rec4  = os.path.join(tmp, "t4_rec.bin")
        data4 = bytes(range(256)) * 200   # 51 200 bytes, all symbols present
        write_file(src4, data4)
        ok_c = HuffmanCompressor().compress(src4, comp4)
        ok_d = HuffmanDecompressor().decompress(comp4, rec4)
        recovered4 = read_file(rec4)
        assert ok_c and ok_d and recovered4 == data4
        print(f"  {_PASS}  Round-trip verified. "
              f"({len(data4)} B -> {os.path.getsize(comp4)} B)")
    except Exception as exc:
        print(f"  {_FAIL}  {exc}")
        failures += 1

    # ── Test 5: Negative compression (tiny file) ─────────── #
    print("\nTest 5 | Possibility 5: Negative Compression Threshold (2 bytes)")
    try:
        src5  = os.path.join(tmp, "t5_tiny.txt")
        comp5 = os.path.join(tmp, "t5.bin")
        rec5  = os.path.join(tmp, "t5_rec.txt")
        data5 = b"hi"
        write_file(src5, data5)
        ok_c = HuffmanCompressor().compress(src5, comp5)
        # Still succeeds — just warns about negative efficiency
        assert ok_c is True
        ok_d = HuffmanDecompressor().decompress(comp5, rec5)
        recovered5 = read_file(rec5)
        assert ok_d and recovered5 == data5
        print(f"  {_PASS}  Compression succeeded with warning. "
              f"({len(data5)} B -> {os.path.getsize(comp5)} B — "
              f"expansion expected)")
    except Exception as exc:
        print(f"  {_FAIL}  {exc}")
        failures += 1

    # ── Summary ──────────────────────────────────────────── #
    print()
    print("=" * 60)
    passed = 5 - failures
    print(f"  Results: {passed}/5 tests passed.")
    if failures == 0:
        print("  ✓  ALL TESTS PASSED — Utility is production-ready.")
    else:
        print(f"  ✗  {failures} test(s) FAILED.")
    print("=" * 60)
    print()
    sys.exit(0 if failures == 0 else 1)


if __name__ == "__main__":
    run_tests()
