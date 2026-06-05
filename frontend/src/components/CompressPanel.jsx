import { useState, useEffect, useRef } from 'react';
import DropZone  from './DropZone';
import Alert     from './Alert';
import StatCard  from './StatCard';
import { fmtSize } from '../utils';

export default function CompressPanel() {
  const [file,     setFile]     = useState(null);
  const [loading,  setLoading]  = useState(false);
  const [result,   setResult]   = useState(null);   // API response data
  const [error,    setError]    = useState(null);
  const [barWidth, setBarWidth] = useState(0);
  const tokenRef = useRef(null);

  /* Animate progress bar after result arrives */
  useEffect(() => {
    if (result?.reduction_pct > 0) {
      const w = Math.min(100, result.reduction_pct);
      setTimeout(() => setBarWidth(w), 80);
    } else {
      setBarWidth(0);
    }
  }, [result]);

  async function handleCompress() {
    if (!file) return;
    setLoading(true);
    setResult(null);
    setError(null);
    setBarWidth(0);

    const fd = new FormData();
    fd.append('file', file);

    try {
      const resp = await fetch('/compress', { method: 'POST', body: fd });
      const data = await resp.json();

      if (!data.success) {
        setError(data.error || 'Compression failed.');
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

  const pctStr = result
    ? (result.reduction_pct >= 0 ? '+' : '') + result.reduction_pct.toFixed(2) + '%'
    : '—';

  const reductionColor = result
    ? (result.reduction_pct >= 0 ? 'green' : 'red')
    : 'blue';

  return (
    <div>
      <div className="card">
        <DropZone
          onFile={f => { setFile(f); setResult(null); setError(null); }}
          icon="📂"
          title="Drop any file here, or click to browse"
          sub="Supports text, images, binaries, PDFs — up to 50 MB"
        />
        <button
          className="btn"
          onClick={handleCompress}
          disabled={!file || loading}
        >
          {loading ? <><span className="spinner" /> Compressing…</> : '⬇️ Compress File'}
        </button>
      </div>

      {error && (
        <div className="fade-up">
          <Alert type="err" icon="❌" message={error} />
        </div>
      )}

      {result && (
        <div className="fade-up">
          {result.warning
            ? <Alert type="warn" icon="⚠️" message={result.warning} />
            : <Alert type="ok"   icon="✅"
                message={`Compression successful! Saved ${fmtSize(result.original_size - result.compressed_size)} on disk.`} />
          }

          <div className="prog-wrap">
            <div className="prog-label">
              <span>Compression Ratio</span>
              <span>{pctStr}</span>
            </div>
            <div className="prog-track">
              <div className="prog-fill" style={{ width: barWidth + '%' }} />
            </div>
          </div>

          <div className="stats-grid">
            <StatCard value={fmtSize(result.original_size)}   label="Original Size"   color="blue"   />
            <StatCard value={fmtSize(result.compressed_size)} label="Compressed Size" color="blue"   />
            <StatCard value={pctStr}                          label="Net Reduction"   color={reductionColor} />
            <StatCard value={result.elapsed_ms + 'ms'}        label="Encode Time"     color="purple" />
          </div>

          <button
            className="dl-btn"
            onClick={() => window.location.href = '/download/' + tokenRef.current}
          >
            ⬇ Download Compressed .bin
          </button>
        </div>
      )}
    </div>
  );
}
