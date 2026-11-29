"use client";

import { useEffect, useState } from "react";
import { deleteGraph, getGraph, listGraphs, uploadGraph } from "./api";
import GraphView from "./GraphView";
import UploadArea from "./UploadArea";

export default function Home() {
  const [graphs, setGraphs] = useState([]);
  const [selected, setSelected] = useState(null); // full graph with nodes and edges
  const [busy, setBusy] = useState(""); // what we're waiting for; "" = idle
  const [seconds, setSeconds] = useState(0);
  const [error, setError] = useState("");

  // Run one backend task with a loading message, catching any error for display.
  async function run(message, task) {
    setBusy(message);
    setError("");
    try {
      await task();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy("");
    }
  }

  const refresh = async () => setGraphs(await listGraphs());

  useEffect(() => {
    run("Loading saved graphs…", refresh);
  }, []);

  // Count seconds while busy, so long OpenAI waits don't look frozen.
  useEffect(() => {
    if (!busy) return;
    setSeconds(0);
    const timer = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(timer);
  }, [busy]);

  const handleUpload = (file) =>
    run(`Extracting a graph from ${file.name}. OpenAI can take 10–30 seconds…`, async () => {
      setSelected(await uploadGraph(file));
      await refresh();
    });

  const handleOpen = (id) => run("Loading graph…", async () => setSelected(await getGraph(id)));

  const handleDelete = (id) => {
    if (!confirm("Delete this graph?")) return;
    run("Deleting…", async () => {
      await deleteGraph(id);
      if (selected?.id === id) setSelected(null);
      await refresh();
    });
  };

  return (
    <main>
      <aside>
        <h1>Sentence → Knowledge Graph</h1>
        <UploadArea onFile={handleUpload} disabled={!!busy} />

        {busy && (
          <p className="status">
            <span className="spinner" /> {busy} ({seconds}s)
          </p>
        )}
        {error && <p className="error">{error}</p>}

        <h2>Saved graphs</h2>
        {graphs.length === 0 && !busy && <p className="muted">No graphs yet.</p>}
        <ul className="graphs">
          {graphs.map((g) => (
            <li key={g.id} className={selected?.id === g.id ? "active" : ""}>
              <button className="open" onClick={() => handleOpen(g.id)} disabled={!!busy}>
                <strong>{g.filename}</strong>
                <span className="muted">
                  {g.node_count} nodes · {g.edge_count} edges · {new Date(g.created_at).toLocaleString()}
                </span>
              </button>
              <button className="delete" onClick={() => handleDelete(g.id)} disabled={!!busy} title="Delete">
                ✕
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <section className="viewer">
        {selected ? (
          <>
            <header>
              <strong>{selected.filename}</strong>
              <span className="muted">Click a node to highlight its edges. Click empty space to reset.</span>
            </header>
            {selected.nodes.length > 0 ? (
              <GraphView graph={selected} />
            ) : (
              <p className="muted center">OpenAI found no facts in this file.</p>
            )}
          </>
        ) : (
          <p className="muted center">Upload a file or pick a saved graph.</p>
        )}
      </section>
    </main>
  );
}
