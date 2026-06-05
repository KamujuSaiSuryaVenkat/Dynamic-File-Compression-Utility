import { useState, useRef } from 'react';
import { fmtSize } from '../utils';

/**
 * DropZone component
 * Props:
 *   onFile(File) — called when user picks a file
 *   icon         — emoji string
 *   title        — primary text
 *   sub          — secondary text
 *   accept       — file input accept string (optional)
 */
export default function DropZone({ onFile, icon, title, sub, accept }) {
  const [dragging, setDragging] = useState(false);
  const [chosen, setChosen]     = useState(null);
  const inputRef = useRef(null);

  function handleFile(file) {
    if (!file) return;
    setChosen(file);
    onFile(file);
  }

  function onDragOver(e)  { e.preventDefault(); setDragging(true); }
  function onDragLeave()  { setDragging(false); }
  function onDrop(e)      { e.preventDefault(); setDragging(false); handleFile(e.dataTransfer.files[0]); }
  function onChange(e)    { handleFile(e.target.files[0]); }

  return (
    <div
      className={`dropzone${dragging ? ' dragging' : ''}`}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      onDrop={onDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={onChange}
        style={{ display: 'none' }}
      />
      <div className="dz-icon">{icon}</div>
      <div className="dz-title">{title}</div>
      <div className="dz-sub">{sub}</div>
      {chosen && (
        <div className="dz-chosen">
          📄 {chosen.name} &nbsp;({fmtSize(chosen.size)})
        </div>
      )}
    </div>
  );
}
