import { useState } from 'react';
import './App.css';
import CompressPanel   from './components/CompressPanel';
import DecompressPanel from './components/DecompressPanel';
import AboutPanel      from './components/AboutPanel';

const TABS = [
  { id: 'compress',   label: '⬇️ Compress'    },
  { id: 'decompress', label: '⬆️ Decompress'  },
  { id: 'about',      label: '📖 How It Works' },
];

const PANELS = {
  compress:   CompressPanel,
  decompress: DecompressPanel,
  about:      AboutPanel,
};

export default function App() {
  const [active, setActive] = useState('compress');

  return (
    <div className="wrap">

      {/* ── Header ── */}
      <header className="header">
        <div className="logo-box">🗜️</div>
        <h1 className="h1">ByteForge</h1>
        <p className="subtitle">
          Enterprise-Grade Lossless Data Compression Engine &middot; Huffman Coding from First Principles
        </p>
        <div className="badges">
          {['Custom MinHeap', 'DirectFrequencyMap', 'Bit-Packing Engine', 'DSA Project-1 · IIT Delhi']
            .map(b => <span key={b} className="badge">{b}</span>)}
        </div>
      </header>

      {/* ── Tabs ── */}
      <nav className="tabs" role="tablist">
        {TABS.map(t => (
          <button
            key={t.id}
            role="tab"
            aria-selected={active === t.id}
            className={`tab${active === t.id ? ' active' : ''}`}
            onClick={() => setActive(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>

      {/* ── Panel ── */}
      <main key={active} className="fade-up">
        {(() => { const Panel = PANELS[active]; return <Panel />; })()}
      </main>

      {/* ── Footer ── */}
      <footer>
        ByteForge &nbsp;·&nbsp; DSA Project-1 &nbsp;·&nbsp; IIT Delhi &nbsp;·&nbsp; 2026
        <br />
        <span>No collections · No heapq · No pickle · Built from first principles</span>
      </footer>
    </div>
  );
}
