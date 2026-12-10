"use client";

import dynamic from "next/dynamic";
import { useCallback, useState } from "react";

const Woodland = dynamic(() => import("./woodland"), { ssr: false });

const viewpoints = ["Stream", "Clearing", "Canopy"] as const;
export type Viewpoint = typeof viewpoints[number];

export function HabitatPreview() {
  const [viewpoint, setViewpoint] = useState<Viewpoint>("Stream");
  const [mode, setMode] = useState<"still" | "loading" | "scene" | "unavailable">("still");
  const showScene = useCallback(() => setMode("scene"), []);
  const showFallback = useCallback(() => setMode("unavailable"), []);

  function openScene() {
    const context = document.createElement("canvas").getContext("webgl2");
    if (!context) {
      setMode("unavailable");
      return;
    }
    context.getExtension("WEBGL_lose_context")?.loseContext();
    setMode("loading");
  }

  const active = mode === "loading" || mode === "scene";
  return (
    <figure className="habitat-figure">
      <div className="habitat-toolbar">
        <div className="habitat-controls">
          <button type="button" className="secondary" onClick={active ? () => setMode("still") : openScene}
            disabled={mode === "unavailable"}>{active ? "Show still image" : "Explore in 3D"}</button>
          {mode === "loading" && <small role="status">Loading the woodland scene…</small>}
          {mode === "unavailable" && <small role="status">3D is unavailable on this device. The still image is displayed.</small>}
        </div>
        {mode === "scene" && <div className="habitat-views" role="group" aria-label="Scene viewpoint">
          {viewpoints.map(view => <button key={view} type="button" className="secondary"
            aria-pressed={view === viewpoint} onClick={() => setViewpoint(view)}>{view}</button>)}
        </div>}
      </div>
      <div className="habitat-frame">
        <img src="/habitat/woodland.webp" width="1200" height="690"
          alt="Blender illustration of a winding stream between a wooded bank and a sunlit clearing"
          fetchPriority="high" />
        {active && <div className="habitat-canvas" data-ready={mode === "scene"}>
          <Woodland viewpoint={viewpoint} onReady={showScene} onError={showFallback} />
        </div>}
      </div>
      <figcaption>
        Western Ghats-inspired habitat illustration
      </figcaption>
    </figure>
  );
}
