# -*- coding: utf-8 -*-
"""
app.py  —  Flask REST API for the Huffman Compression Utility
=============================================================
Wraps huffman_compress.py and exposes it as a pure REST API.
The React/Vite frontend (frontend/) communicates with this server.

Run:
    python app.py          ← starts API on http://127.0.0.1:5000
    cd frontend && npm run dev  ← starts UI  on http://localhost:3000
"""

import sys
import os
import time
import uuid
import tempfile
import importlib.util
from flask import (Flask, request,
                   jsonify, send_file, abort)
from PIL import Image
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HAS_AVIF = True
except (ImportError, AttributeError):
    HAS_AVIF = False

try:
    import pymupdf as fitz
    HAS_PYMUPDF = True
except ImportError:
    try:
        import fitz
        HAS_PYMUPDF = True
    except ImportError:
        HAS_PYMUPDF = False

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

# Allow the Vite dev server (localhost:3000) to call this API
@app.after_request
def _add_cors(response):
    response.headers["Access-Control-Allow-Origin"]  = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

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
    """API health check — the UI is served by the React/Vite dev server."""
    return jsonify({
        "service": "Huffman Compression API",
        "version": "1.0.0",
        "status":  "ok",
        "endpoints": {
            "compress":   "POST /compress",
            "decompress": "POST /decompress",
            "download":   "GET  /download/<token>",
        },
        "ui": "Run `npm run dev` inside the frontend/ directory to launch the UI.",
    })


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

    format_opt  = request.form.get("format", "huffman").lower()
    quality_opt = request.form.get("quality", "80")

    if format_opt in ("webp", "avif"):
        try:
            quality = int(quality_opt)
            if not (1 <= quality <= 100):
                quality = 80
        except ValueError:
            quality = 80

        if format_opt == "avif" and not HAS_AVIF:
            os.remove(src_path)
            return jsonify({"success": False, "error": "AVIF encoder is not available on this server."}), 400

        target_ext = f".{format_opt}"
        out_path   = _tmp_path(target_ext)

        t0 = time.perf_counter()
        try:
            with Image.open(src_path) as img:
                # Convert modes like CMYK or Palette to RGBA
                if img.mode not in ("RGB", "RGBA"):
                    img_conv = img.convert("RGBA")
                else:
                    img_conv = img
                
                if format_opt == "webp":
                    img_conv.save(out_path, format="WEBP", quality=quality)
                elif format_opt == "avif":
                    img_conv.save(out_path, format="AVIF", quality=quality)
            ok = True
        except Exception as e:
            ok = False
            error_msg = str(e)

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        os.remove(src_path)

        if not ok:
            return jsonify({"success": False, "error": f"Image compression failed: {error_msg}"}), 500

        compressed_size = os.path.getsize(out_path)
        reduction_pct   = round((1.0 - compressed_size / original_size) * 100, 2)

        base_name     = os.path.splitext(uploaded.filename)[0]
        download_name = f"{base_name}.{format_opt}"

        token = uuid.uuid4().hex
        _store_token(token, out_path, download_name)

        return jsonify({
            "success":         True,
            "original_size":   original_size,
            "compressed_size": compressed_size,
            "reduction_pct":   reduction_pct,
            "elapsed_ms":      elapsed_ms,
            "download_token":  token,
            "original_name":   uploaded.filename,
            "download_name":   download_name,
            "warning":         None
        })

    elif format_opt == "pdf_lossy":
        try:
            quality = int(quality_opt)
            if not (1 <= quality <= 100):
                quality = 80
        except ValueError:
            quality = 80

        if not HAS_PYMUPDF:
            os.remove(src_path)
            return jsonify({"success": False, "error": "PyMuPDF is not installed on the server. Please run 'pip install pymupdf' to enable lossy PDF compression."}), 400

        target_ext = ".pdf"
        out_path   = _tmp_path(target_ext)

        t0 = time.perf_counter()
        try:
            doc = fitz.open(src_path)
            # Map quality (10-100) to target DPI (50-300)
            dpi_target = int(50 + (quality - 10) * 250 / 90)
            doc.rewrite_images(dpi_target=dpi_target, quality=quality, lossy=True)
            doc.save(out_path, garbage=4, deflate=True)
            doc.close()
            ok = True
        except Exception as e:
            ok = False
            error_msg = str(e)

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        os.remove(src_path)

        if not ok:
            return jsonify({"success": False, "error": f"PDF compression failed: {error_msg}"}), 500

        compressed_size = os.path.getsize(out_path)
        reduction_pct   = round((1.0 - compressed_size / original_size) * 100, 2)

        base_name     = os.path.splitext(uploaded.filename)[0]
        download_name = f"{base_name}_compressed.pdf"

        token = uuid.uuid4().hex
        _store_token(token, out_path, download_name)

        return jsonify({
            "success":         True,
            "original_size":   original_size,
            "compressed_size": compressed_size,
            "reduction_pct":   reduction_pct,
            "elapsed_ms":      elapsed_ms,
            "download_token":  token,
            "original_name":   uploaded.filename,
            "download_name":   download_name,
            "warning":         None
        })

    elif format_opt == "text_lossy":
        try:
            quality = int(quality_opt)
            if not (1 <= quality <= 100):
                quality = 80
        except ValueError:
            quality = 80

        target_ext = ext_in
        out_path   = _tmp_path(target_ext)

        t0 = time.perf_counter()
        try:
            # Read input text (UTF-8, fallback to Latin-1)
            try:
                with open(src_path, "r", encoding="utf-8") as f:
                    text = f.read()
            except UnicodeDecodeError:
                with open(src_path, "r", encoding="latin-1") as f:
                    text = f.read()

            import re
            if quality >= 90:
                # Lite: Trailing whitespace + normalize multiple spaces/tabs to a single space
                lines = text.splitlines()
                cleaned_lines = [re.sub(r'[ \t]+', ' ', line).rstrip() for line in lines]
                text = "\n".join(cleaned_lines)
            elif quality >= 60:
                # Standard: lowercase, normalize space, strip punctuation
                lines = text.splitlines()
                cleaned_lines = []
                for line in lines:
                    line = line.lower()
                    line = re.sub(r'[ \t]+', ' ', line)
                    line = re.sub(r'[^a-z0-9\s]', '', line)
                    cleaned_lines.append(line.rstrip())
                text = "\n".join(cleaned_lines)
            else:
                # Aggressive: lowercase, normalize space, strip punctuation, disemvowel
                def disemvowel_word(word):
                    if not word:
                        return ""
                    first = word[0]
                    vowels = set("aeiouAEIOU")
                    rest = "".join([c for c in word[1:] if c not in vowels])
                    return first + rest

                lines = text.splitlines()
                cleaned_lines = []
                for line in lines:
                    line = line.lower()
                    line = re.sub(r'[ \t]+', ' ', line)
                    line = re.sub(r'[^a-z0-9\s]', '', line)
                    line = re.sub(r'[a-zA-Z]+', lambda m: disemvowel_word(m.group(0)), line)
                    cleaned_lines.append(line.rstrip())
                text = "\n".join(cleaned_lines)

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)
            ok = True
        except Exception as e:
            ok = False
            error_msg = str(e)

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        os.remove(src_path)

        if not ok:
            return jsonify({"success": False, "error": f"Text compression failed: {error_msg}"}), 500

        compressed_size = os.path.getsize(out_path)
        reduction_pct   = round((1.0 - compressed_size / original_size) * 100, 2)

        base_name     = os.path.splitext(uploaded.filename)[0]
        download_name = f"{base_name}_lossy{ext_in}"

        token = uuid.uuid4().hex
        _store_token(token, out_path, download_name)

        return jsonify({
            "success":         True,
            "original_size":   original_size,
            "compressed_size": compressed_size,
            "reduction_pct":   reduction_pct,
            "elapsed_ms":      elapsed_ms,
            "download_token":  token,
            "original_name":   uploaded.filename,
            "download_name":   download_name,
            "warning":         None
        })

    # Fallback to Huffman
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
    download_name = uploaded.filename + ".bin"
    _store_token(token, bin_path, download_name)

    return jsonify({
        "success":         True,
        "original_size":   original_size,
        "compressed_size": compressed_size,
        "reduction_pct":   reduction_pct,
        "elapsed_ms":      elapsed_ms,
        "download_token":  token,
        "original_name":   uploaded.filename,
        "download_name":   download_name,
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
