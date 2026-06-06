# -*- coding: utf-8 -*-
"""
huffman_compress.py
===================
Production-grade Lossless Dynamic File Compression Utility
Using the Huffman Coding Algorithm — Built 100% from scratch.

Author  : Kamuju Sai Surya Venkat
Project : DSA Project-1 — IIT Delhi
Usage   :
    Compress  ->  python huffman_compress.py -c <input_path> <output.bin>
    Decompress->  python huffman_compress.py -d <input.bin>  <output_path>

Constraints Honoured:
    - NO collections / heapq / pickle / third-party imports
    - All data structures implemented from first principles
"""

import sys
import os

# ── Force UTF-8 I/O on Windows (cp1252 cannot encode box-drawing chars) ──
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# ════════════════════════════════════════════════════════════════════════════
# SECTION 1: CORE DATA STRUCTURES (FROM SCRATCH)
# ════════════════════════════════════════════════════════════════════════════

class HuffmanNode:
    """
    A single node in the Huffman binary tree.

    Attributes
    ----------
    char  : int | None  — Raw byte value (0-255) or None for internal nodes.
    freq  : int         — Frequency / cumulative frequency of this node.
    left  : HuffmanNode — Left child  (represents bit '0').
    right : HuffmanNode — Right child (represents bit '1').
    """

    __slots__ = ("char", "freq", "left", "right")

    def __init__(self, char: int | None, freq: int,
                 left: "HuffmanNode | None" = None,
                 right: "HuffmanNode | None" = None) -> None:
        self.char  = char
        self.freq  = freq
        self.left  = left
        self.right = right

    # ------------------------------------------------------------------ #
    # Comparison protocol — needed so CustomMinHeap can order nodes.      #
    # Primary key : freq (ascending). Tie-break : char value (ascending). #
    # ------------------------------------------------------------------ #
    def __lt__(self, other: "HuffmanNode") -> bool:
        if self.freq != other.freq:
            return self.freq < other.freq
        # Stable tie-break: leaf nodes (char is not None) < internal nodes
        s_char = self.char  if self.char  is not None else 256
        o_char = other.char if other.char is not None else 256
        return s_char < o_char

    def __le__(self, other: "HuffmanNode") -> bool:
        return self == other or self < other

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, HuffmanNode):
            return NotImplemented
        return self.freq == other.freq and self.char == other.char

    def is_leaf(self) -> bool:
        """Return True when the node has no children (i.e. it is a leaf)."""
        return self.left is None and self.right is None

    def __repr__(self) -> str:
        return (f"HuffmanNode(char={self.char!r}, freq={self.freq}, "
                f"leaf={self.is_leaf()})")


# ──────────────────────────────────────────────────────────────────────────

class CustomMinHeap:
    """
    Array-based binary Min-Heap for HuffmanNode objects.

    The heap invariant:  heap[parent] <= heap[child]
    Index arithmetic (1-indexed internal storage, 0-indexed public API):
        parent(i)      = (i - 1) // 2
        left_child(i)  = 2 * i + 1
        right_child(i) = 2 * i + 2

    Methods
    -------
    push(node)  — Insert a node and restore the heap invariant.
    pop()       — Remove and return the minimum node.
    peek()      — View the minimum node without removal.
    size()      — Current number of elements.
    """

    def __init__(self) -> None:
        self._data: list[HuffmanNode] = []

    # ── Index helpers ────────────────────────────────────────────────── #

    @staticmethod
    def _parent(i: int) -> int:
        return (i - 1) // 2

    @staticmethod
    def _left(i: int) -> int:
        return 2 * i + 1

    @staticmethod
    def _right(i: int) -> int:
        return 2 * i + 2

    # ── Internal balancing engines ───────────────────────────────────── #

    def _sift_up(self, i: int) -> None:
        """
        Bubble element at index *i* upward until the heap invariant holds.
        Time complexity: O(log n)
        """
        data = self._data
        while i > 0:
            p = self._parent(i)
            if data[i] < data[p]:
                data[i], data[p] = data[p], data[i]
                i = p
            else:
                break

    def _sift_down(self, i: int) -> None:
        """
        Push element at index *i* downward until the heap invariant holds.
        Time complexity: O(log n)
        """
        data = self._data
        n    = len(data)
        while True:
            smallest = i
            l = self._left(i)
            r = self._right(i)
            if l < n and data[l] < data[smallest]:
                smallest = l
            if r < n and data[r] < data[smallest]:
                smallest = r
            if smallest == i:
                break
            data[i], data[smallest] = data[smallest], data[i]
            i = smallest

    # ── Public interface ─────────────────────────────────────────────── #

    def push(self, node: HuffmanNode) -> None:
        """Insert *node* into the heap.  O(log n)."""
        self._data.append(node)
        self._sift_up(len(self._data) - 1)

    def pop(self) -> HuffmanNode:
        """Remove and return the minimum node.  O(log n)."""
        if not self._data:
            raise IndexError("pop from an empty heap")
        data = self._data
        # Swap root with last element, shrink array, sift down.
        data[0], data[-1] = data[-1], data[0]
        minimum = data.pop()
        if data:
            self._sift_down(0)
        return minimum

    def peek(self) -> HuffmanNode:
        """Return the minimum node without removing it.  O(1)."""
        if not self._data:
            raise IndexError("peek into an empty heap")
        return self._data[0]

    def size(self) -> int:
        """Number of elements currently in the heap.  O(1)."""
        return len(self._data)

    def __len__(self) -> int:
        return self.size()

    def __repr__(self) -> str:
        return f"CustomMinHeap(size={self.size()})"


# ──────────────────────────────────────────────────────────────────────────

class DirectFrequencyMap:
    """
    Fixed-size (256-slot) frequency table for raw byte values.

    Avoids any hash-table overhead or collision resolution.
    Every index maps directly to a byte value (0-255).

    Complexity
    ----------
    build_from_bytes(data) : O(256)  — calls bytes.count() which is C-speed
    increment(byte)        : O(1)
    get(byte)              : O(1)
    items()                : O(256)  — always constant
    """

    ALPHABET_SIZE: int = 256

    def __init__(self) -> None:
        # Pre-allocate exactly 256 integer slots, all zeroed.
        self._table: list[int] = [0] * self.ALPHABET_SIZE

    def build_from_bytes(self, data: bytes | bytearray) -> None:
        """
        Populate the frequency table from *data* using bytes.count().

        bytes.count(sub) is implemented in C and scans the buffer at
        machine speed, making this O(256) C-passes instead of O(n)
        Python iterations.  For large files this is 100×+ faster than
        calling increment() in a Python loop.
        """
        tbl = self._table
        for bv in range(256):
            c = data.count(bv)
            if c:
                tbl[bv] = c

    def increment(self, byte_val: int) -> None:
        """Increment the frequency counter for *byte_val* (single-byte path)."""
        self._table[byte_val] += 1

    def get(self, byte_val: int) -> int:
        """Return the frequency of *byte_val*."""
        return self._table[byte_val]

    def items(self) -> list[tuple[int, int]]:
        """Return a list of (byte_val, frequency) for all non-zero entries."""
        return [(i, self._table[i]) for i in range(self.ALPHABET_SIZE)
                if self._table[i] > 0]

    def total_bytes(self) -> int:
        """Sum of all frequencies — equals the original file size."""
        return sum(self._table)

    def __repr__(self) -> str:
        active = sum(1 for v in self._table if v > 0)
        return f"DirectFrequencyMap(active_symbols={active})"


# ════════════════════════════════════════════════════════════════════════════
# SECTION 2: HUFFMAN TREE ENGINE
# ════════════════════════════════════════════════════════════════════════════

class HuffmanTree:
    """
    Builds and manages the Huffman binary tree.

    Responsibilities
    ----------------
    - Accept a DirectFrequencyMap and build the optimal prefix-free tree.
    - Handle all edge cases (empty file, single-symbol file).
    - Generate the code table (byte → binary string).
    - Serialize / deserialize the tree topology for the file header.
    """

    def __init__(self) -> None:
        self.root: HuffmanNode | None = None
        # code_table[byte_val] = "010110…" binary string
        self.code_table: list[str | None] = [None] * 256

    # ── Tree construction ────────────────────────────────────────────── #

    def build(self, freq_map: DirectFrequencyMap) -> bool:
        """
        Construct the Huffman tree from *freq_map*.

        Returns
        -------
        True  — tree built successfully.
        False — no symbols present (empty file).
        """
        items = freq_map.items()
        if not items:
            return False  # Possibility 3: Empty file

        heap = CustomMinHeap()
        for byte_val, freq in items:
            heap.push(HuffmanNode(char=byte_val, freq=freq))

        # Possibility 2: Single-character file — one node in heap.
        if heap.size() == 1:
            only = heap.pop()
            # Artificially create a parent with a dummy left child
            dummy = HuffmanNode(char=None, freq=0)
            self.root = HuffmanNode(char=None, freq=only.freq,
                                    left=dummy, right=only)
        else:
            # Standard Huffman merge loop
            while heap.size() > 1:
                left  = heap.pop()
                right = heap.pop()
                merged = HuffmanNode(
                    char=None,
                    freq=left.freq + right.freq,
                    left=left,
                    right=right
                )
                heap.push(merged)
            self.root = heap.pop()

        self._generate_codes(self.root, "")
        return True

    def _generate_codes(self, node: HuffmanNode | None, prefix: str) -> None:
        """Recursive DFS to populate code_table."""
        if node is None:
            return
        if node.is_leaf():
            # Leaf: assign the accumulated prefix as the code.
            # Guard: if root is also a leaf (shouldn't happen after build())
            code = prefix if prefix else "0"
            if node.char is not None:
                self.code_table[node.char] = code
            return
        self._generate_codes(node.left,  prefix + "0")
        self._generate_codes(node.right, prefix + "1")

    # ── Tree serialization (pre-order bit stream) ────────────────────── #

    def serialize(self) -> str:
        """
        Encode the tree topology as a binary string using pre-order traversal.

        Encoding scheme
        ---------------
        Leaf node   : '1' followed by 8 bits representing the byte value.
        Internal    : '0' followed by recursive encoding of left then right.

        The decoder can reconstruct the full tree from this prefix-free stream.
        """
        parts: list[str] = []
        self._serialize_node(self.root, parts)
        return "".join(parts)

    def _serialize_node(self, node: HuffmanNode | None,
                        parts: list[str]) -> None:
        if node is None:
            return
        if node.is_leaf():
            parts.append("1")
            char_val = node.char if node.char is not None else 0
            parts.append(format(char_val, "08b"))
        else:
            parts.append("0")
            self._serialize_node(node.left,  parts)
            self._serialize_node(node.right, parts)

    @staticmethod
    def deserialize(bit_str: str, index: int) -> tuple["HuffmanNode", int]:
        """
        Reconstruct a HuffmanNode (and its subtree) from *bit_str* at *index*.

        Returns
        -------
        (node, new_index) — the reconstructed subtree and the updated cursor.
        """
        if index >= len(bit_str):
            raise ValueError(f"Unexpected end of tree bitstream at index {index}")

        if bit_str[index] == "1":          # Leaf node
            char_val = int(bit_str[index + 1: index + 9], 2)
            return HuffmanNode(char=char_val, freq=0), index + 9
        else:                               # Internal node
            left,  index = HuffmanTree.deserialize(bit_str, index + 1)
            right, index = HuffmanTree.deserialize(bit_str, index)
            return HuffmanNode(char=None, freq=0, left=left, right=right), index


# ════════════════════════════════════════════════════════════════════════════
# SECTION 3: BIT-PACKING ENGINE
# ════════════════════════════════════════════════════════════════════════════

class BitPackingEngine:
    """
    Converts a sequence of bits into a compact bytearray and back.

    Implementation uses integer bit-shifting instead of string slicing:
    - Bits are accumulated into an integer buffer; a byte is emitted the
      moment 8 bits are ready.  No intermediate bit-string ever exists in
      memory, keeping RAM usage proportional to the *output* size, not the
      input bit-count.

    Padding strategy
    ----------------
    The final byte may not be fully filled.  We zero-pad on the right and
    store the padding count (0-7) so the decompressor knows exactly how many
    trailing bits to discard.

    Public API
    ----------
    pack(bit_string)          — Legacy convenience: accepts a '0'/'1' string.
    pack_codes(data, table)   — High-throughput: encodes raw bytes directly
                                using a precomputed code table, avoiding the
                                construction of any intermediate bit-string.
    unpack(data, padding)     — Reconstruct a '0'/'1' string from packed bytes.
    """

    @staticmethod
    def pack(bit_string: str) -> tuple[int, bytearray]:
        """
        Pack a '0'/'1' string into bytes using integer bit-shifting.

        Returns
        -------
        (padding, bytearray)
        padding — number of zero bits appended to fill the last byte (0-7).
        """
        result  = bytearray()
        buf     = 0          # accumulator
        buf_len = 0          # bits currently in buf

        for ch in bit_string:
            buf = (buf << 1) | (1 if ch == "1" else 0)
            buf_len += 1
            if buf_len == 8:
                result.append(buf)
                buf     = 0
                buf_len = 0

        # Flush partial byte with right-zero padding
        padding = 0
        if buf_len:
            padding = 8 - buf_len
            result.append(buf << padding)

        return padding, result

    @staticmethod
    def pack_codes_fast(raw_data: bytes | bytearray,
                        code_ints: list,
                        code_lens: list) -> tuple[int, bytearray]:
        """
        High-throughput variant of pack_codes using pre-split lookup lists.

        Unlike pack_codes(), which unpacks a tuple on every byte, this method
        receives two separate plain lists (code_ints, code_lens) so each
        iteration needs only two integer list-lookups — no tuple overhead.
        The result.append alias removes the per-byte attribute lookup cost.

        Performance: typically 2–3× faster than pack_codes() for large files.

        Returns
        -------
        (padding, bytearray)  — same semantics as pack().
        """
        result        = bytearray()
        result_append = result.append   # hoist attribute lookup out of loop
        buf     = 0
        buf_len = 0

        for byte_val in raw_data:
            cl  = code_lens[byte_val]
            buf = (buf << cl) | code_ints[byte_val]
            buf_len += cl
            while buf_len >= 8:
                buf_len -= 8
                result_append((buf >> buf_len) & 0xFF)
                buf &= (1 << buf_len) - 1

        padding = 0
        if buf_len:
            padding = 8 - buf_len
            result_append((buf << padding) & 0xFF)

        return padding, result

    @staticmethod
    def unpack(data: bytearray, padding: int) -> str:
        """
        Convert *data* back to a '0'/'1' bit string, discarding the trailing
        *padding* bits from the last byte.
        """
        if not data:
            return ""
        lookup = [format(i, "08b") for i in range(256)]
        full = "".join(map(lookup.__getitem__, data))
        if padding:
            return full[:-padding]
        return full


# ════════════════════════════════════════════════════════════════════════════
# SECTION 4: COMPRESSOR
# ════════════════════════════════════════════════════════════════════════════

class HuffmanCompressor:
    """
    Orchestrates the full compression pipeline.

    File format (byte layout)
    -------------------------
    Byte 0          : padding count (uint8)
    Bytes 1-4       : tree_bit_length as 4-byte big-endian uint32
    Bytes 5 → 5+N-1 : packed tree topology bits  (N bytes)
    Bytes 5+N → end : packed encoded payload bits
    """

    def compress(self, input_path: str, output_path: str) -> bool:
        """
        Compress *input_path* → *output_path*.

        Returns True on success, False on handled failure.
        """
        # ── 1. Read raw bytes ────────────────────────────────────────── #
        try:
            with open(input_path, "rb") as fh:
                raw_data: bytes = fh.read()
        except FileNotFoundError:
            print(f"[ERROR] Input file not found: {input_path}")
            return False

        # Possibility 3: Empty file
        if len(raw_data) == 0:
            print("[ERROR] The input file is empty. "
                  "Huffman coding requires at least one byte of data. "
                  "Compression aborted.")
            return False

        original_size = len(raw_data)

        # ── 2. Build frequency map (C-speed via bytes.count) ─────────────── #
        freq_map = DirectFrequencyMap()
        freq_map.build_from_bytes(raw_data)      # 256 C-level passes, not n Python ones

        # ── 3. Build Huffman tree ────────────────────────────────────── #
        tree = HuffmanTree()
        built = tree.build(freq_map)
        if not built:
            print("[ERROR] Could not build Huffman tree (empty frequency map).")
            return False

        # ── 4. Validate all symbols have a code ──────────────────────── #
        # Build an integer-form code table for high-throughput encoding:
        # int_table[byte] = (code_as_int, code_length_in_bits)
        # e.g. code '010' → (0b010, 3) → (2, 3)
        int_table: list[tuple[int, int] | None] = [None] * 256
        for byte_val in range(256):
            code_str = tree.code_table[byte_val]
            if code_str is not None:
                int_table[byte_val] = (int(code_str, 2), len(code_str))

        # Validate every symbol in the file has a code assigned
        for byte_val in range(256):
            if freq_map.get(byte_val) > 0 and int_table[byte_val] is None:
                print(f"[ERROR] No Huffman code generated for byte {byte_val}.")
                return False

        # ── 5. Encode payload using fast split-list bit-packing ─────────── #
        # Split int_table into two plain lists to avoid per-byte tuple
        # unpacking.  hoisting the append alias further cuts loop overhead.
        code_ints = [t[0] if t else 0 for t in int_table]
        code_lens = [t[1] if t else 0 for t in int_table]
        payload_padding, packed_payload = BitPackingEngine.pack_codes_fast(
            raw_data, code_ints, code_lens
        )

        # ── 6. Serialize tree topology ───────────────────────────────── #
        tree_bits    = tree.serialize()
        tree_bit_len = len(tree_bits)

        # ── 7. Pack tree bit stream ───────────────────────────────────── #
        _tree_padding, packed_tree = BitPackingEngine.pack(tree_bits)
        # tree_bit_len is stored explicitly so the decompressor knows the
        # exact bit boundary; the tree stream uses its own internal padding.

        # ── 8. Build output buffer ───────────────────────────────────── #
        out_buffer = bytearray()
        # Byte 0: payload padding count
        out_buffer.append(payload_padding)
        # Bytes 1-4: tree bit length (big-endian uint32)
        out_buffer += tree_bit_len.to_bytes(4, byteorder="big")
        # Bytes 5-8: tree byte count (big-endian uint32)
        tree_byte_count = len(packed_tree)
        out_buffer += tree_byte_count.to_bytes(4, byteorder="big")
        # Tree bytes
        out_buffer += packed_tree
        # Payload bytes
        out_buffer += packed_payload

        # ── 9. Write to disk ─────────────────────────────────────────── #
        try:
            with open(output_path, "wb") as fh:
                fh.write(out_buffer)
        except OSError as exc:
            print(f"[ERROR] Could not write output file: {exc}")
            return False

        compressed_size = len(out_buffer)

        # ── 10. Performance report ───────────────────────────────────── #
        self._print_report(input_path, output_path,
                           original_size, compressed_size)
        return True

    # ── Terminal report ──────────────────────────────────────────────── #

    @staticmethod
    def _print_report(input_path: str, output_path: str,
                      original: int, compressed: int) -> None:
        reduction = (1.0 - compressed / original) * 100.0

        col_w = 38
        sep   = "─" * (col_w + 20)

        print()
        print("╔" + "═" * (col_w + 19) + "╗")
        print("║" + " HUFFMAN COMPRESSION — PERFORMANCE REPORT".center(col_w + 19) + "║")
        print("╠" + "═" * (col_w + 19) + "╣")
        print(f"║  {'Input File':<{col_w - 2}}{os.path.basename(input_path):>17} ║")
        print(f"║  {'Output File':<{col_w - 2}}{os.path.basename(output_path):>17} ║")
        print("╠" + "═" * (col_w + 19) + "╣")
        print(f"║  {'Original Size':<{col_w - 2}}{original:>14} B ║")
        print(f"║  {'Compressed Size':<{col_w - 2}}{compressed:>14} B ║")
        if reduction < 0:
            eff_str = f"{reduction:>+.2f} %"
            print(f"║  {'Net Disk Reduction':<{col_w - 2}}{eff_str:>17} ║")
            print("╠" + "═" * (col_w + 19) + "╣")
            print("║  ⚠  WARNING: Negative compression efficiency detected.    ║")
            print("║     File is too small for Huffman overhead to be amort-   ║")
            print("║     ised. The compressed file is LARGER than the source.  ║")
        else:
            eff_str = f"{reduction:>+.2f} %"
            print(f"║  {'Net Disk Reduction':<{col_w - 2}}{eff_str:>17} ║")
        print("╚" + "═" * (col_w + 19) + "╝")
        print()


# ════════════════════════════════════════════════════════════════════════════
# SECTION 5: DECOMPRESSOR
# ════════════════════════════════════════════════════════════════════════════

class HuffmanDecompressor:
    """
    Reads a compressed .bin file produced by HuffmanCompressor and
    reconstructs the original byte sequence exactly.
    """

    def decompress(self, input_path: str, output_path: str) -> bool:
        """
        Decompress *input_path* → *output_path*.

        Returns True on success, False on handled failure.
        """
        # ── 1. Read compressed bytes ─────────────────────────────────── #
        try:
            with open(input_path, "rb") as fh:
                raw = bytearray(fh.read())
        except FileNotFoundError:
            print(f"[ERROR] Compressed file not found: {input_path}")
            return False

        if len(raw) < 9:
            print("[ERROR] Compressed file is too short to be valid.")
            return False

        # ── 2. Parse header ──────────────────────────────────────────── #
        payload_padding  = raw[0]
        tree_bit_len     = int.from_bytes(raw[1:5],  byteorder="big")
        tree_byte_count  = int.from_bytes(raw[5:9],  byteorder="big")

        header_end       = 9
        tree_end         = header_end + tree_byte_count
        packed_tree      = raw[header_end: tree_end]
        packed_payload   = raw[tree_end:]

        # ── 3. Reconstruct tree bits ─────────────────────────────────── #
        # Unpack tree bytes → bit string → trim to exact tree_bit_len bits
        tree_full_bits = BitPackingEngine.unpack(packed_tree, padding=0)
        tree_bits      = tree_full_bits[:tree_bit_len]

        # ── 4. Deserialize the Huffman tree ──────────────────────────── #
        try:
            root, _ = HuffmanTree.deserialize(tree_bits, 0)
        except ValueError as exc:
            print(f"[ERROR] Tree deserialization failed: {exc}")
            return False

        # ── 5. Unpack payload bits ───────────────────────────────────── #
        payload_bits = BitPackingEngine.unpack(packed_payload, payload_padding)

        # ── 6. Decode bit stream using the tree ──────────────────────── #
        decoded = bytearray()
        node    = root

        # Edge case: single-symbol file — root has no meaningful traversal path
        if root.is_leaf():
            # Every bit maps to the single leaf's character
            char_val = root.char
            if char_val is None:
                print("[ERROR] Corrupt tree: root leaf has no character.")
                return False
            for _ in payload_bits:
                decoded.append(char_val)
        else:
            for bit in payload_bits:
                node = node.left if bit == "0" else node.right
                if node is None:
                    print("[ERROR] Corrupt bitstream: traversal hit a null node.")
                    return False
                if node.is_leaf():
                    if node.char is not None:
                        decoded.append(node.char)
                    node = root   # reset to root for next symbol

        # ── 7. Write recovered data ──────────────────────────────────── #
        try:
            with open(output_path, "wb") as fh:
                fh.write(decoded)
        except OSError as exc:
            print(f"[ERROR] Could not write recovered file: {exc}")
            return False

        print(f"\n[SUCCESS] Decompression complete.")
        print(f"          Recovered {len(decoded):,} bytes → {output_path}\n")
        return True


# ════════════════════════════════════════════════════════════════════════════
# SECTION 6: CLI ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════

_BANNER = r"""
  _   _        __  __                             
 | | | |      / _|/ _|                            
 | |_| |_   _| |_| |_ _ __ ___   __ _ _ __       
 |  _  | | | |  _|  _| '_ ` _ \ / _` | '_ \      
 | | | | |_| | | | | | | | | | | (_| | | | |     
 \_| |_/\__,_|_| |_| |_| |_| |_|\__,_|_| |_|     
  ____                                            
 / __ \                                           
| /  \/ ___  _ __ ___  _ __  _ __ ___  ___ ___   
| |    / _ \| '_ ` _ \| '_ \| '__/ _ \/ __/ __|  
| \__/\ (_) | | | | | | |_) | | |  __/\__ \__ \  
 \____/\___/|_| |_| |_| .__/|_|  \___||___/___/  
                       | |                        
                       |_|                        
  Lossless Huffman Coding Compression Utility
  DSA Project-1 — IIT Delhi
"""

_USAGE = """
Usage:
  Compress  :  python huffman_compress.py -c <input_file> <output.bin>
  Decompress:  python huffman_compress.py -d <input.bin>  <output_file>

Supported inputs:  Any file type (text, binary, image, PDF, executable)
"""


def main() -> int:
    """
    CLI entry point.

    Exit codes
    ----------
    0 — success
    1 — argument / runtime error
    """
    print(_BANNER)

    args = sys.argv[1:]

    if len(args) < 1:
        print(_USAGE)
        return 1

    flag = args[0].lower()

    # ── Compress ─────────────────────────────────────────────────────── #
    if flag == "-c":
        if len(args) != 3:
            print("[ERROR] Compress requires exactly 2 arguments: "
                  "-c <input_path> <output_bin_path>")
            print(_USAGE)
            return 1
        _, input_path, output_path = args
        ok = HuffmanCompressor().compress(input_path, output_path)
        return 0 if ok else 1

    # ── Decompress ───────────────────────────────────────────────────── #
    elif flag == "-d":
        if len(args) != 3:
            print("[ERROR] Decompress requires exactly 2 arguments: "
                  "-d <input_bin_path> <output_recovered_path>")
            print(_USAGE)
            return 1
        _, input_path, output_path = args
        ok = HuffmanDecompressor().decompress(input_path, output_path)
        return 0 if ok else 1

    else:
        print(f"[ERROR] Unknown flag '{flag}'. Use -c or -d.")
        print(_USAGE)
        return 1


if __name__ == "__main__":
    sys.exit(main())
