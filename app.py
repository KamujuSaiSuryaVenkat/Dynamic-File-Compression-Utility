# -*- coding: utf-8 -*-
"""
app.py  —  Flask Web Interface for the Huffman Compression Utility
===================================================================
Wraps huffman_compress.py and exposes it via a clean REST API + web UI.

Run:
    python app.py
Then open:  http://127.0.0.1:5000
"""

import sys
import os
import time
import uuid
import tempfile
import importlib.util
from flask import (Flask, render_template, request,
                   jsonify, send_file, abort)

# ── Load core engine without triggering its __main__ block ──────────────── #
_ENGINE_PATH = os.path.join(os.path.dirname(__file__), "huffman_compress.py")
_spec = importlib.util.spec_from_file_location("huffman_compress", _ENGINE_PATH)
_mod  = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

HuffmanCompressor   = _mod.HuffmanCompressor
HuffmanDecompressor = _mod.HuffmanDecompressor

# ── App setup ───────────────────────────────────────────────────────────── #
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024   # 50 MB upload cap

# Temporary working directory (cleaned per-request)
_WORK_DIR = os.path.join(tempfile.gettempdir(), "huffman_web")
os.makedirs(_WORK_DIR, exist_ok=True)

# ── Helper ──────────────────────────────────────────────────────────────── #

def _tmp_path(suffix: str) -> str:
    """Return a unique temp file path inside the work directory."""
    return os.path.join(_WORK_DIR, f"{uuid.uuid4().hex}{suffix}")


# ── Routes ──────────────────────────────────────────────────────────────── #

@app.route("/")
def index():
    """Serve the single-page web UI."""
    return render_template("index.html")


@app.route("/compress", methods=["POST"])
def compress():
    """
    POST /compress
    Multipart form:  file=<any file>
    Returns JSON:
    {
        "success": bool,
        "original_size": int,
        "compressed_size": int,
        "reduction_pct": float,
        "download_token": str,   # used to download the .bin
        "original_name": str,
        "warning": str | null    # set if negative compression
    }
    """
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file provided."}), 400

    uploaded = request.files["file"]
    if uploaded.filename == "":
        return jsonify({"success": False, "error": "Empty filename."}), 400

    # Save upload to temp
    ext_in   = os.path.splitext(uploaded.filename)[1] or ".dat"
    src_path = _tmp_path(ext_in)
    bin_path = _tmp_path(".bin")

    uploaded.save(src_path)

    original_size = os.path.getsize(src_path)
    if original_size == 0:
        os.remove(src_path)
        return jsonify({"success": False,
                        "error": "The uploaded file is empty. "
                                 "Huffman coding requires at least one byte."}), 422

    t0 = time.perf_counter()
    ok = HuffmanCompressor().compress(src_path, bin_path)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    os.remove(src_path)

    if not ok:
        return jsonify({"success": False,
                        "error": "Compression engine returned an error."}), 500

    compressed_size = os.path.getsize(bin_path)
    reduction_pct   = round((1.0 - compressed_size / original_size) * 100, 2)

    # Store the output path keyed by a download token
    token = uuid.uuid4().hex
    _store_token(token, bin_path, uploaded.filename + ".bin")

    return jsonify({
        "success":         True,
        "original_size":   original_size,
        "compressed_size": compressed_size,
        "reduction_pct":   reduction_pct,
        "elapsed_ms":      elapsed_ms,
        "download_token":  token,
        "original_name":   uploaded.filename,
        "warning": (
            "Negative compression efficiency: the compressed file is larger "
            "than the original. This is expected for very small or highly "
            "random files where Huffman tree overhead dominates."
            if reduction_pct < 0 else None
        )
    })


@app.route("/decompress", methods=["POST"])
def decompress():
    """
    POST /decompress
    Multipart form:  file=<.bin file>
    Returns JSON with download token for recovered file.
    """
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file provided."}), 400

    uploaded = request.files["file"]
    bin_path = _tmp_path(".bin")
    uploaded.save(bin_path)

    # Determine a sensible output extension
    orig_name = uploaded.filename  # e.g. "myfile.txt.bin"
    base_name = orig_name[:-4] if orig_name.lower().endswith(".bin") else orig_name
    ext_out   = os.path.splitext(base_name)[1] or ".dat"
    rec_path  = _tmp_path(ext_out)

    t0 = time.perf_counter()
    ok = HuffmanDecompressor().decompress(bin_path, rec_path)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    os.remove(bin_path)

    if not ok:
        return jsonify({"success": False,
                        "error": "Decompression failed. "
                                 "Ensure the file was compressed with this utility."}), 500

    recovered_size = os.path.getsize(rec_path)
    token = uuid.uuid4().hex
    _store_token(token, rec_path, base_name)

    return jsonify({
        "success":        True,
        "recovered_size": recovered_size,
        "elapsed_ms":     elapsed_ms,
        "download_token": token,
        "original_name":  uploaded.filename,
    })


@app.route("/download/<token>")
def download(token: str):
    """GET /download/<token>  — serve the processed file once."""
    info = _pop_token(token)
    if info is None:
        abort(404)
    file_path, display_name = info
    if not os.path.exists(file_path):
        abort(410)
    return send_file(file_path, as_attachment=True,
                     download_name=display_name)


# ── Simple in-process token store (sufficient for single-user dev) ──────── #

_TOKEN_STORE: dict[str, tuple[str, str]] = {}

def _store_token(token: str, path: str, display_name: str) -> None:
    _TOKEN_STORE[token] = (path, display_name)

def _pop_token(token: str) -> tuple[str, str] | None:
    return _TOKEN_STORE.pop(token, None)


# ── Entry point ─────────────────────────────────────────────────────────── #

if __name__ == "__main__":
    print("\n  Huffman Compression Web UI")
    print("  Open →  http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
