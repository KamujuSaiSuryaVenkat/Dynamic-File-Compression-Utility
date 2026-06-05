const STEPS = [
  { n: 1, title: 'Frequency Scan',    body: 'DirectFrequencyMap — 256-slot array counts each byte\'s frequency in O(1). Zero hash overhead, zero collisions.' },
  { n: 2, title: 'Min-Heap Build',    body: 'CustomMinHeap — Array-based binary heap with sift_up / sift_down. No heapq import — built from index arithmetic.' },
  { n: 3, title: 'Tree Construction', body: 'HuffmanTree.build() — Repeatedly pops the two lowest-frequency nodes and merges them until one root remains.' },
  { n: 4, title: 'Code Generation',   body: 'DFS traversal assigns variable-length prefix-free codes. High-frequency bytes receive the shortest bit strings.' },
  { n: 5, title: 'Bit Packing',       body: 'BitPackingEngine converts the bit-string payload and tree topology into raw bytes with a trailing-zero padding strategy.' },
  { n: 6, title: 'Self-contained Header', body: 'Tree topology is serialized into the file header. No external tables needed — the .bin file is fully self-describing.' },
];

const FILE_FORMAT = `Byte 0        →  Payload padding count  (uint8, 0–7)
Bytes 1–4     →  Tree bit-length        (uint32 big-endian)
Bytes 5–8     →  Tree byte-count        (uint32 big-endian)
Bytes 9 … N   →  Packed Huffman tree    (pre-order bit stream)
Bytes N+1 … ∞ →  Packed encoded payload (bit stream)`;

const CLI_USAGE = `# Compress any file
python -X utf8 huffman_compress.py -c <input_file> <output.bin>

# Decompress back to original
python -X utf8 huffman_compress.py -d <input.bin> <output_file>

# Run automated test suite (5 edge cases)
python -X utf8 test_huffman.py`;

export default function AboutPanel() {
  return (
    <div>
      <div className="card">
        <h2 style={{ marginBottom: '1.5rem', fontSize: '1.15rem' }}>⚙️ Algorithm Pipeline</h2>
        <div className="steps-grid">
          {STEPS.map(s => (
            <div className="step" key={s.n}>
              <div className="step-num">{s.n}</div>
              <h3>{s.title}</h3>
              <p>{s.body}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h2 style={{ marginBottom: '1rem', fontSize: '1.15rem' }}>📁 Binary File Format</h2>
        <div className="code-block purple">{FILE_FORMAT}</div>
      </div>

      <div className="card">
        <h2 style={{ marginBottom: '1rem', fontSize: '1.15rem' }}>💻 Terminal Usage</h2>
        <div className="code-block">{CLI_USAGE}</div>
      </div>

      <div className="card">
        <h2 style={{ marginBottom: '1rem', fontSize: '1.15rem' }}>🛡️ Edge Cases Handled</h2>
        <div className="steps-grid">
          {[
            ['📄', 'Standard Text',      'Variable byte distributions — text, logs, source code.'],
            ['🔁', 'Single-char File',   'Artificially constructs a dummy parent node so the tree is valid.'],
            ['🚫', 'Empty File',         'Gracefully returns False with a descriptive error — no crash.'],
            ['🖼️', 'Binary Assets',      'Raw rb/wb I/O — works with PNGs, PDFs, executables.'],
            ['⚠️', 'Negative Compress',  'Warns when the tree header overhead exceeds payload savings.'],
          ].map(([icon, title, body]) => (
            <div className="step" key={title}>
              <div className="step-num">{icon}</div>
              <h3>{title}</h3>
              <p>{body}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
