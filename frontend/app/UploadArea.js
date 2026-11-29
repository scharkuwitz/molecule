"use client";

import { useRef, useState } from "react";

// A box you can drop a file on, or click to open the file picker.
export default function UploadArea({ onFile, disabled }) {
  const input = useRef(null);
  const [over, setOver] = useState(false);

  function pick(files) {
    const file = files?.[0];
    if (file && !disabled) onFile(file);
  }

  return (
    <div
      className={`drop${over ? " over" : ""}${disabled ? " disabled" : ""}`}
      role="button"
      tabIndex={0}
      onClick={() => !disabled && input.current.click()}
      onKeyDown={(e) => e.key === "Enter" && !disabled && input.current.click()}
      onDragOver={(e) => {
        e.preventDefault();
        setOver(true);
      }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setOver(false);
        pick(e.dataTransfer.files);
      }}
    >
      <p>Drop a .txt or .md file here, or click to choose one.</p>
      <p className="muted">Max 200 KB</p>
      <input
        ref={input}
        type="file"
        accept=".txt,.md"
        hidden
        onChange={(e) => {
          pick(e.target.files);
          e.target.value = ""; // allow picking the same file again
        }}
      />
    </div>
  );
}
