import { useState, useEffect, useRef } from 'react';
import DropZone  from './DropZone';
import Alert     from './Alert';
import StatCard  from './StatCard';
import { fmtSize } from '../utils';

export default function CompressPanel() {
  const [file,        setFile]        = useState(null);
  const [loading,     setLoading]     = useState(false);
  const [result,      setResult]      = useState(null);   // API response data
  const [error,       setError]       = useState(null);
  const [barWidth,    setBarWidth]    = useState(0);
  
  // File options state
  const [fileType,    setFileType]    = useState('other'); // 'image' | 'pdf' | 'text' | 'other'
  const [useLossy,    setUseLossy]    = useState(false);
  const [lossyFormat, setLossyFormat] = useState('webp');
  const [quality,     setQuality]     = useState(80);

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
    
    let formatVal = 'huffman';
    if (useLossy) {
      if (fileType === 'image') {
        formatVal = lossyFormat;
      } else if (fileType === 'pdf') {
        formatVal = 'pdf_lossy';
      } else if (fileType === 'text') {
        formatVal = 'text_lossy';
      }
    }
    fd.append('format', formatVal);
    fd.append('quality', String(quality));

    // Abort automatically after 60 s so the spinner never hangs forever
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 60_000);

    try {
      const resp = await fetch('/compress', {
        method: 'POST',
        body:   fd,
        signal: controller.signal,
      });
      clearTimeout(timer);

      if (!resp.ok) {
        const data = await resp.json().catch(() => ({}));
        setError(data.error || `Server error ${resp.status}.`);
        return;
      }

      const data = await resp.json();
      if (!data.success) {
        setError(data.error || 'Compression failed.');
      } else {
        tokenRef.current = data.download_token;
        setResult(data);
      }
    } catch (err) {
      clearTimeout(timer);
      if (err.name === 'AbortError') {
        setError('Request timed out. Is the Flask server running on port 5000?');
      } else {
        setError('Network error — make sure the Flask API is running. (' + err.message + ')');
      }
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
          onFile={f => {
            setFile(f);
            setResult(null);
            setError(null);
            if (f) {
              const ext = f.name.split('.').pop().toLowerCase();
              let type = 'other';
              if (['png', 'jpg', 'jpeg', 'webp', 'bmp', 'tiff', 'gif'].includes(ext)) {
                type = 'image';
              } else if (ext === 'pdf') {
                type = 'pdf';
              } else if (['txt', 'md', 'py', 'js', 'json', 'csv', 'html', 'css', 'xml', 'c', 'cpp', 'java', 'go', 'rs', 'sh', 'bat'].includes(ext)) {
                type = 'text';
              }
              setFileType(type);
              setUseLossy(type !== 'other');
            } else {
              setFileType('other');
              setUseLossy(false);
            }
          }}
          icon="📂"
          title="Drop any file here, or click to browse"
          sub="Supports text, images, binaries, PDFs — up to 50 MB"
        />

        {fileType !== 'other' && (
          <div className="img-opts-card fade-up">
            <div className="img-opts-title">
              <span>
                {fileType === 'image' && '📸 Image Compression Options'}
                {fileType === 'pdf' && '📄 PDF Compression Options'}
                {fileType === 'text' && '📝 Text Compression Options'}
              </span>
            </div>

            <div className="opt-row">
              <span className="opt-label">Compression Type</span>
              <div className="toggle-group">
                <button
                  type="button"
                  className={`toggle-opt ${useLossy ? 'active' : ''}`}
                  onClick={() => setUseLossy(true)}
                >
                  {fileType === 'image' && 'Lossy Optimization (WebP/AVIF)'}
                  {fileType === 'pdf' && 'Lossy Optimization (Resample Images)'}
                  {fileType === 'text' && 'Lossy Optimization (Shorten/Clean)'}
                </button>
                <button
                  type="button"
                  className={`toggle-opt ${!useLossy ? 'active' : ''}`}
                  onClick={() => setUseLossy(false)}
                >
                  Lossless (Huffman Coding)
                </button>
              </div>
            </div>

            {useLossy && (
              <>
                {fileType === 'image' && (
                  <div className="opt-row">
                    <span className="opt-label">Target Format</span>
                    <div className="toggle-group">
                      <button
                        type="button"
                        className={`toggle-opt ${lossyFormat === 'webp' ? 'active' : ''}`}
                        onClick={() => setLossyFormat('webp')}
                      >
                        WebP (Highly Compatible)
                      </button>
                      <button
                        type="button"
                        className={`toggle-opt ${lossyFormat === 'avif' ? 'active' : ''}`}
                        onClick={() => setLossyFormat('avif')}
                      >
                        AVIF (Next-Gen, High Savings)
                      </button>
                    </div>
                  </div>
                )}

                <div className="opt-row">
                  <span className="opt-label">Quality Level</span>
                  <div className="slider-wrap">
                    <input
                      type="range"
                      className="slider-input"
                      min="10"
                      max="100"
                      value={quality}
                      onChange={e => setQuality(Number(e.target.value))}
                    />
                    <span className="slider-badge">{quality}%</span>
                  </div>
                  <span className="opt-desc">
                    {fileType === 'image' && (
                      quality >= 90 ? '🔥 Maximum quality, minimal reduction.' :
                      quality >= 75 ? '✨ Recommended. Best balance of size and visual clarity.' :
                      quality >= 50 ? '⚡ Good reduction, slight compression noise may be visible.' :
                      '⚠️ High reduction, noticeable banding and pixelation.'
                    )}
                    {fileType === 'pdf' && (
                      quality >= 90 ? '🔥 Maximum quality, minimal image downsampling.' :
                      quality >= 70 ? '✨ Recommended. Good balance of PDF size and document clarity.' :
                      quality >= 50 ? '⚡ Aggressive downsampling, text remains readable but images degrade.' :
                      '⚠️ Very low quality, images will be highly pixelated.'
                    )}
                    {fileType === 'text' && (
                      quality >= 90 ? '🍃 Lite: Normalizes whitespace. 100% readable, visually identical.' :
                      quality >= 60 ? '📖 Standard: Normalizes whitespace, lowercase, strips punctuation.' :
                      '⚡ Aggressive: Disemvowels text (removes vowels except at word start).'
                    )}
                  </span>
                </div>
              </>
            )}
          </div>
        )}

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
            onClick={() => window.open('/download/' + tokenRef.current, '_blank')}
          >
            ⬇ Download {result.download_name || 'Compressed Output'}
          </button>
        </div>
      )}
    </div>
  );
}
