"use client";

import { useEffect, useRef } from "react";

const ACCENT = "#e8590c";

const STYLE = [
  {
    selector: "node",
    style: {
      label: "data(label)",
      "background-color": "#4f6bed",
      color: "#1d2433",
      "font-size": 12,
      "text-valign": "bottom",
      "text-margin-y": 4,
      width: 22,
      height: 22,
    },
  },
  {
    selector: "edge",
    style: {
      label: "data(label)",
      "curve-style": "bezier",
      "target-arrow-shape": "triangle",
      width: 1.5,
      "line-color": "#b6bfd0",
      "target-arrow-color": "#b6bfd0",
      "font-size": 10,
      color: "#5b6475",
      "text-rotation": "autorotate",
      "text-background-color": "#ffffff",
      "text-background-opacity": 1,
      "text-background-padding": 2,
    },
  },
  { selector: ".faded", style: { opacity: 0.15 } },
  { selector: "node.highlight", style: { "background-color": ACCENT } },
  {
    selector: "edge.highlight",
    style: { "line-color": ACCENT, "target-arrow-color": ACCENT, color: ACCENT, width: 3 },
  },
];

// Draws one graph with Cytoscape.js. Redraws whenever `graph` changes.
export default function GraphView({ graph }) {
  const container = useRef(null);

  useEffect(() => {
    let cy;
    let cancelled = false;

    // Loaded in the browser only: Cytoscape needs a real page to draw on.
    import("cytoscape").then(({ default: cytoscape }) => {
      if (cancelled) return;
      cy = cytoscape({
        container: container.current,
        style: STYLE,
        layout: { name: "cose", animate: false },
        elements: [
          ...graph.nodes.map((n) => ({ data: { id: `n${n.id}`, label: n.name } })),
          ...graph.edges.map((e) => ({
            data: { id: `e${e.id}`, source: `n${e.source}`, target: `n${e.target}`, label: e.relation },
          })),
        ],
      });

      // Click a node: highlight it, its edges and its neighbours; fade the rest.
      cy.on("tap", "node", (evt) => {
        const near = evt.target.closedNeighborhood();
        cy.elements().removeClass("highlight faded");
        near.addClass("highlight");
        cy.elements().not(near).addClass("faded");
      });
      // Click empty space: reset.
      cy.on("tap", (evt) => {
        if (evt.target === cy) cy.elements().removeClass("highlight faded");
      });
    });

    return () => {
      cancelled = true;
      cy?.destroy();
    };
  }, [graph]);

  return <div ref={container} className="graph" />;
}
