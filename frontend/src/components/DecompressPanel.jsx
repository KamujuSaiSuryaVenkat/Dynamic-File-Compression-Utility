import { useState, useRef } from 'react';
import DropZone  from './DropZone';
import Alert     from './Alert';
import StatCard  from './StatCard';
import { fmtSize } from '../utils';

export default function DecompressPanel() {
  const [file,    setFile]    = useState(null);
  const [loading, setLoading] = useState(false);
  const [result,  setResult]  = useState(null);
  const [error,   setError]   = useState(null);
  const tokenRef = useRef(null);

  async function handleDecompress() {
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError(null);

    const fd = new FormData();
    fd.append('file', file);

    try {
      const resp = await fetch('/decompress', { method: 'POST', body: fd });
      const data = await resp.json();
      if (!data.success) {
        setError(data.error || 'Decompression failed.');
      } else {
        tokenRef.current = data.download_token;
        setResult(data);
      }
    } catch (err) {
      setError('Network error: ' + err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="card">
        <DropZone
          onFile={f => { setFile(f); setResult(null); setError(null); }}
          icon="📦"
          title="Drop a compressed .bin file here"
          sub="Must be a file compressed by this utility"
          accept=".bin"
        />
        <button
          className="btn"
          onClick={handleDecompress}
          disabled={!file || loading}
        >
          {loading ? <><span className="spinner" /> Decompressing…</> : '⬆️ Decompress File'}
        </button>
      </div>

      {error && (
        <div className="fade-up">
          <Alert type="err" icon="❌" message={error} />
        </div>
      )}

      {result && (
        <div className="fade-up">
          <Alert
            type="ok" icon="✅"
            message={`Decompression successful! Recovered ${fmtSize(result.recovered_size)}.`}
          />
          <div className="stats-grid">
            <StatCard value={fmtSize(result.recovered_size)} label="Recovered Size" color="green"  />
            <StatCard value={result.elapsed_ms + 'ms'}       label="Decode Time"   color="purple" />
          </div>
          <button
            className="dl-btn"
            onClick={() => window.location.href = '/download/' + tokenRef.current}
          >
            ⬇ Download Recovered File
          </button>
        </div>
      )}
    </div>
  );
}
