"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";

const FlightScene = dynamic(() => import("./flight-scene"), { ssr: false });

export function FlightBackdrop() {
  const [enabled, setEnabled] = useState(false);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (location.hash === "#journal" || location.hash === "#surveys") {
      location.replace(`/observatory${location.hash}`);
      return;
    }
    const preference = matchMedia("(prefers-reduced-motion: reduce)");
    const sync = () => {
      if (preference.matches) {
        setEnabled(false);
        setReady(false);
        return;
      }
      const webgl = document.createElement("canvas").getContext("webgl2");
      setEnabled(Boolean(webgl));
      webgl?.getExtension("WEBGL_lose_context")?.loseContext();
    };
    sync();
    preference.addEventListener("change", sync);
    return () => preference.removeEventListener("change", sync);
  }, []);

  return (
    <>
      <div className="flight-backdrop" data-active={enabled && ready && !failed} aria-hidden="true">
        <div className="flight-still">
          <img src="/flight/real-bee-eater.webp" alt="" width="1800" height="1200" />
        </div>
        {enabled && !failed && <>
          <div className="flight-sky" />
          <div className="flight-canvas">
            <FlightScene onReady={setReady} onFailure={setFailed} />
          </div>
        </>}
      </div>
    </>
  );
}
