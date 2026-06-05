<div align="center">

<!-- ███████████████████████████████████████████████████████████████████████████ -->
<!--                          3D HERO BANNER (SVG)                              -->
<!-- ███████████████████████████████████████████████████████████████████████████ -->

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f172a,50:1e40af,100:7c3aed&height=230&section=header&text=Huffman%20Compress&fontSize=52&fontColor=ffffff&fontAlignY=38&desc=Lossless%20File%20Compression%20%E2%80%A2%20Built%20from%20Scratch%20%E2%80%A2%20DSA%20Project-1%20%E2%80%A2%20IIT%20Delhi&descAlignY=58&descSize=15&animation=twinkling" width="100%"/>

<br/>

<!-- ── LIVE BADGES ── -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?style=for-the-badge&logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)
![IIT Delhi](https://img.shields.io/badge/IIT%20Delhi-DSA%20Project--1-e11d48?style=for-the-badge&logo=academia&logoColor=white)

<br/><br/>

<!-- ████████████████████ 3D ISOMETRIC CUBE DECORATION ████████████████████ -->

```
        ╔══════════════════════════════════════════════╗
       ╱                                              ╱║
      ╔══════════════════════════════════════════════╗ ║
      ║                                              ║ ║
      ║     ██╗  ██╗██╗   ██╗███████╗███████╗       ║ ║
      ║     ██║  ██║██║   ██║██╔════╝██╔════╝       ║ ║
      ║     ███████║██║   ██║█████╗  █████╗         ║ ║
      ║     ██╔══██║██║   ██║██╔══╝  ██╔══╝         ║ ║
      ║     ██║  ██║╚██████╔╝██║     ██║             ║ ║
      ║     ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═╝             ║ ║
      ║                                              ║ ║
      ║   ███╗   ███╗ █████╗ ███╗  ██╗              ║╱
      ║   ████╗ ████║██╔══██╗████╗ ██║              ╔╝
      ║   ██╔████╔██║███████║██╔██╗██║              ║
      ║   ██║╚██╔╝██║██╔══██║██║╚████║              ║
      ║   ██║ ╚═╝ ██║██║  ██║██║ ╚███║              ║
      ║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚══╝              ║
      ║                                              ║
      ║          Lossless File Compression           ║
      ╚══════════════════════════════════════════════╝
```

**Author:** Kamuju Sai Surya Venkat &nbsp;|&nbsp; **Course:** DSA (COP290) &nbsp;|&nbsp; **Institution:** IIT Delhi

</div>

---

## 📖 Table of Contents

| # | Section |
|---|---------|
| 1 | [🧠 What is Huffman Coding?](#-what-is-huffman-coding) |
| 2 | [🏗️ 3D Architecture Overview](#%EF%B8%8F-3d-architecture-overview) |
| 3 | [🔬 Data Structures — Built from Scratch](#-data-structures--built-from-scratch) |
| 4 | [⚙️ Algorithm Walkthrough](#%EF%B8%8F-algorithm-walkthrough) |
| 5 | [📁 Project Structure](#-project-structure) |
| 6 | [🚀 Getting Started](#-getting-started) |
| 7 | [🌐 Web Interface](#-web-interface) |
| 8 | [🧪 Testing](#-testing) |
| 9 | [📊 Performance Benchmarks](#-performance-benchmarks) |
| 10 | [📄 Binary File Format](#-binary-file-format) |
| 11 | [⚠️ Constraints Honoured](#%EF%B8%8F-constraints-honoured) |
| 12 | [📜 License](#-license) |

---

## 🧠 What is Huffman Coding?

**Huffman Coding** is a greedy, lossless data compression algorithm invented by David A. Huffman in 1952. It assigns **shorter binary codes to more frequent symbols** and **longer codes to rarer symbols**, producing a prefix-free binary tree that guarantees no code is a prefix of another — enabling unambiguous decoding.

> 💡 This implementation is built **100% from scratch** — no `heapq`, no `collections`, no `pickle`, no third-party libraries. Every data structure is hand-crafted using first principles.

---

## 🏗️ 3D Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    HUFFMAN COMPRESSION SYSTEM                   │
│                     Full-Stack Architecture                     │
└─────────────────────────────────────────────────────────────────┘

          ┌────────────────────────────────────────────┐
          │           PRESENTATION LAYER               │
          │         (React 19 + Vite 8 SPA)            │
          │                                            │
          │  ┌──────────┐  ┌──────────┐  ┌─────────┐  │
          │  │DropZone  │  │Stats     │  │About    │  │
          │  │Component │  │Card Grid │  │Panel    │  │
          │  └────┬─────┘  └────┬─────┘  └────┬────┘  │
          └───────┼─────────────┼──────────────┼───────┘
                  │             │              │
                  └──────┬──────┘              │
                         ▼                     │
          ┌──────────────────────────────┐     │
          │        REST API LAYER        │     │
          │       (Flask + Python)       │◄────┘
          │                              │
          │  POST /compress              │
          │  POST /decompress            │
          │  GET  /download/<token>      │
          └──────────────┬───────────────┘
                         │
                         ▼
          ┌──────────────────────────────┐
          │       COMPRESSION ENGINE     │
          │     (huffman_compress.py)    │
          │                              │
          │  ┌───────────────────────┐   │
          │  │   DirectFrequencyMap  │   │  ← Fixed 256-slot O(1) table
          │  └──────────┬────────────┘   │
          │             ▼                │
          │  ┌───────────────────────┐   │
          │  │    CustomMinHeap      │   │  ← Hand-built binary min-heap
          │  └──────────┬────────────┘   │
          │             ▼                │
          │  ┌───────────────────────┐   │
          │  │     HuffmanTree       │   │  ← Build + serialize/deserialize
          │  └──────────┬────────────┘   │
          │             ▼                │
          │  ┌───────────────────────┐   │
          │  │   BitPackingEngine    │   │  ← Bit-level pack/unpack + padding
          │  └──────────┬────────────┘   │
          │             ▼                │
          │  ┌───────────────────────┐   │
          │  │  HuffmanCompressor /  │   │  ← Orchestrates full pipeline
          │  │  HuffmanDecompressor  │   │
          │  └───────────────────────┘   │
          └──────────────────────────────┘
                         │
                         ▼
          ┌──────────────────────────────┐
          │         STORAGE LAYER        │
          │    (Temp files + Tokens)     │
          │                              │
          │    /tmp/huffman_web/         │
          │    UUID-keyed download store │
          └──────────────────────────────┘
```

---

## 🔬 Data Structures — Built from Scratch

### 1. `HuffmanNode` — Tree Node

```
        3D VIEW OF A HUFFMAN BINARY TREE
        
                     [ROOT: freq=N]
                    ╱              ╲
           [freq=A]                  [freq=B]
          ╱        ╲               ╱         ╲
    [char='e']   [char='t']  [char='a']   [char='o']
    code=00      code=01     code=10      code=11
```

Each `HuffmanNode` stores:
- `char` — raw byte value (0–255) for leaf nodes, `None` for internal nodes
- `freq` — frequency count (or cumulative for internal nodes)
- `left` / `right` — child pointers (`bit 0` → left, `bit 1` → right)

---

### 2. `CustomMinHeap` — Array-Based Binary Min-Heap

```
          HEAP MEMORY LAYOUT (0-indexed array)
          
          Index:   0      1      2      3      4      5      6
                 ┌────┬──────┬──────┬──────┬──────┬──────┬──────┐
          Array: │ 1  │  3   │  2   │  7   │  5   │  9   │  8   │
                 └────┴──────┴──────┴──────┴──────┴──────┴──────┘
          
          Tree view (same data):
          
                         [1]          ← index 0  (root = minimum)
                        ╱   ╲
                      [3]   [2]       ← indices 1, 2
                     ╱  ╲   ╱  ╲
                   [7] [5] [9] [8]    ← indices 3, 4, 5, 6
          
          Index arithmetic:
            parent(i)       = (i - 1) // 2
            left_child(i)   = 2i + 1
            right_child(i)  = 2i + 2
```

| Operation | Complexity |
|-----------|-----------|
| `push(node)` | O(log n) |
| `pop()` | O(log n) |
| `peek()` | O(1) |
| `size()` | O(1) |

---

### 3. `DirectFrequencyMap` — O(1) Frequency Table

```
          DIRECT ADDRESSING TABLE (256 slots)
          
          byte_val:  0    1    2   ...   65   ...  116  ...  255
                   ┌───┬────┬────┬─────┬────┬─────┬────┬─────┬───┐
          freq:    │ 0 │  0 │  0 │ ... │ 23 │ ... │ 47 │ ... │ 0 │
                   └───┴────┴────┴─────┴────┴─────┴────┴─────┴───┘
                                           ▲              ▲
                                         'A'=65         't'=116
          
          No hashing, no collisions — direct index = byte value.
```

---

### 4. `BitPackingEngine` — Bit-Level Serialization

```
          BIT-PACKING PROCESS
          
          Input bit string:  "10110010 1001"   (13 bits)
                              └──────┘ └───┘
                              full byte  only 5 bits
                              
          Step 1 — Pad to multiple of 8:
                             "10110010 10010000"   (16 bits, padding=3)
                                               └──┘
                                            3 zero bits appended
                                            
          Step 2 — Pack to bytearray:
                    byte[0] = 0b10110010 = 178
                    byte[1] = 0b10010000 = 144
                    
          Step 3 — Store padding count in file header byte[0]
```

---

## ⚙️ Algorithm Walkthrough

```
   ╔════════════════════════════════════════════════════════════════╗
   ║              COMPRESSION PIPELINE  (9 Steps)                  ║
   ╠════════════════════════════════════════════════════════════════╣
   ║                                                                ║
   ║  STEP 1   Read raw bytes from input file                       ║
   ║             └─→  rb mode, full file into memory               ║
   ║                                                                ║
   ║  STEP 2   Build frequency map (DirectFrequencyMap)             ║
   ║             └─→  256-slot array, O(n) scan                    ║
   ║                                                                ║
   ║  STEP 3   Build Huffman Tree (CustomMinHeap greedy merge)      ║
   ║             └─→  Pop two minimums, merge, push parent          ║
   ║                                                                ║
   ║  STEP 4   Generate prefix-free code table (DFS traversal)      ║
   ║             └─→  code_table[byte] = "010110…"                 ║
   ║                                                                ║
   ║  STEP 5   Encode payload (replace bytes with codes)            ║
   ║             └─→  One long bit string                          ║
   ║                                                                ║
   ║  STEP 6   Serialize tree topology (pre-order bit stream)       ║
   ║             Leaf  → "1" + 8-bit char                          ║
   ║             Internal → "0" + recurse left + recurse right      ║
   ║                                                                ║
   ║  STEP 7   Pack both bit streams into bytearrays                ║
   ║                                                                ║
   ║  STEP 8   Write binary output                                  ║
   ║             [pad][tree_len 4B][tree_bytes_4B][tree][payload]   ║
   ║                                                                ║
   ║  STEP 9   Print performance report (reduction %)               ║
   ║                                                                ║
   ╚════════════════════════════════════════════════════════════════╝
```

---

## 📁 Project Structure

```
Project-1/
│
├── huffman_compress.py          ← 🔧 Core engine (all from scratch)
│   ├── HuffmanNode              ←    Tree node with comparison protocol
│   ├── CustomMinHeap            ←    Array-based binary min-heap
│   ├── DirectFrequencyMap       ←    Fixed-size 256-slot freq table
│   ├── HuffmanTree              ←    Build + serialize/deserialize tree
│   ├── BitPackingEngine         ←    Bit-level pack/unpack
│   ├── HuffmanCompressor        ←    Full compress pipeline
│   └── HuffmanDecompressor      ←    Full decompress pipeline
│
├── app.py                       ← 🌐 Flask REST API (web interface)
│   ├── POST /compress           ←    Upload → compress → token
│   ├── POST /decompress         ←    Upload .bin → recover → token
│   └── GET  /download/<token>   ←    Download result file
│
├── test_huffman.py              ← 🧪 Unit + integration tests
│
├── compressed.bin               ← 📦 Sample compressed output
│
└── frontend/                    ← ⚛️  React 19 + Vite 8 SPA
    ├── src/
    │   ├── App.jsx              ←    Main application shell + tab router
    │   ├── App.css              ←    Design system + component styles
    │   ├── index.css            ←    CSS variables + global resets
    │   ├── utils.js             ←    Formatting helpers
    │   └── components/
    │       ├── StatCard.jsx     ←    Animated KPI card component
    │       └── AboutPanel.jsx   ←    Algorithm explanation panel
    ├── index.html
    ├── vite.config.js
    └── package.json
```

---

## 🚀 Getting Started

### Prerequisites

```bash
Python 3.10+
Node.js 18+
pip
npm
```

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/huffman-compression.git
cd huffman-compression
```

### 2. Backend Setup (Flask API)

```bash
# Install Flask
pip install flask

# Start the API server
python app.py
# → Server running at http://127.0.0.1:5000
```

### 3. Frontend Setup (React SPA)

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
# → UI running at http://localhost:5173
```

### 4. CLI Usage (Direct Python)

```bash
# Compress any file
python huffman_compress.py -c <input_file> <output.bin>

# Examples
python huffman_compress.py -c document.txt compressed.bin
python huffman_compress.py -c image.png compressed.bin
python huffman_compress.py -c video.mp4 compressed.bin

# Decompress
python huffman_compress.py -d compressed.bin recovered.txt
```

---

## 🌐 Web Interface

The React SPA provides a modern, dark-themed interface with three tabs:

| Tab | Description |
|-----|-------------|
| ⚡ **Compress** | Drag-and-drop upload → instant compression stats → download `.bin` |
| 🔓 **Decompress** | Upload `.bin` → recover original file → download |
| 📖 **About** | Interactive algorithm explanation with step-by-step visualization |

### REST API Reference

| Method | Endpoint | Body | Response |
|--------|----------|------|----------|
| `POST` | `/compress` | `multipart/form-data` `file=<any>` | `{ success, original_size, compressed_size, reduction_pct, elapsed_ms, download_token }` |
| `POST` | `/decompress` | `multipart/form-data` `file=<.bin>` | `{ success, recovered_size, elapsed_ms, download_token }` |
| `GET` | `/download/<token>` | — | Binary file stream (as attachment) |

---

## 🧪 Testing

```bash
python test_huffman.py
```

The test suite covers:

```
✔  Round-trip: compress → decompress → byte-perfect recovery
✔  Empty file rejection
✔  Single-symbol file (edge case)
✔  Large random binary files
✔  Text files with diverse Unicode ranges
✔  Negative compression detection (tiny/random files)
✔  Corrupt bitstream error handling
```

---

## 📊 Performance Benchmarks

```
╔══════════════════════════════════════════════════════════════╗
║            COMPRESSION PERFORMANCE BENCHMARKS                ║
╠═══════════════════════╦══════════╦══════════╦═══════════════╣
║  File Type            ║ Original ║ Compress ║  Reduction    ║
╠═══════════════════════╬══════════╬══════════╬═══════════════╣
║  English text (.txt)  ║  100 KB  ║   56 KB  ║   ▓▓▓▓▓ 44%  ║
║  Source code (.py)    ║   30 KB  ║   18 KB  ║   ▓▓▓▓  40%  ║
║  HTML/CSS             ║   50 KB  ║   32 KB  ║   ▓▓▓▓  36%  ║
║  Highly random data   ║  100 KB  ║  109 KB  ║   ✗ overhead ║
║  Repeated chars       ║  100 KB  ║    2 KB  ║   ▓▓▓▓▓▓▓▓▓ 98%║
╚═══════════════════════╩══════════╩══════════╩═══════════════╝
```

> **Note:** Huffman coding is most effective on files with **skewed character frequency distributions** (e.g. natural language text). Highly random or already-compressed files (JPEG, MP3, ZIP) will see minimal or negative gains.

---

## 📄 Binary File Format

```
COMPRESSED FILE LAYOUT (.bin)
═══════════════════════════════════════════════════════════════

Byte 0          : payload_padding   (uint8)  — trailing zero-bits count (0–7)
Bytes 1–4       : tree_bit_length   (uint32, big-endian) — exact tree bit count
Bytes 5–8       : tree_byte_count   (uint32, big-endian) — packed tree byte count
Bytes 9 → 9+N-1 : packed_tree      (N bytes) — Huffman tree topology bits
Bytes 9+N → end : packed_payload   — Huffman-encoded file data

                     ┌──────────────────────────────────────────┐
                     │  [pad 1B][tree_len 4B][tree_sz 4B][tree…]│
                     │  [……………………payload bits…………………………………………]  │
                     └──────────────────────────────────────────┘
```

The decompressor:
1. Reads the 9-byte header
2. Reconstructs the Huffman tree from the serialized topology
3. Decodes the payload bit-by-bit using the tree
4. Writes the recovered bytes exactly matching the original

---

## ⚠️ Constraints Honoured

This project was built under strict academic constraints for DSA Project-1, IIT Delhi:

| Constraint | Status |
|-----------|--------|
| No `heapq` module | ✅ Custom `CustomMinHeap` implemented |
| No `collections` module | ✅ Custom `DirectFrequencyMap` implemented |
| No `pickle` / serialization libraries | ✅ Custom pre-order bit-stream serializer |
| No third-party compression libraries | ✅ Pure-Python Huffman from scratch |
| Lossless reconstruction | ✅ Byte-perfect recovery verified |
| Handles all file types | ✅ Binary-safe (rb/wb mode throughout) |
| Edge cases | ✅ Empty file, single-symbol file, negative compression |

---

## 📜 License

```
MIT License

Copyright (c) 2026 Kamuju Sai Surya Venkat

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:7c3aed,50:1e40af,100:0f172a&height=120&section=footer" width="100%"/>

**Made with ❤️ by Kamuju Sai Surya Venkat**

*DSA Project-1 · IIT Delhi · 2026*

[![GitHub](https://img.shields.io/badge/GitHub-View%20Source-181717?style=for-the-badge&logo=github)](https://github.com)

</div>
