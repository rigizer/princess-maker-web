import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createViewer } from "./viewer";

export function Stage({
  settings,
  zoom,
  shot,
  turntable,
  onTurn,
  loadingText,
  onAgeable,
}) {
  const canvas = useRef(),
    viewer = useRef(),
    drag = useRef();
  const [loading, setLoading] = useState(false);
  useLayoutEffect(() => {
    viewer.current = createViewer(
      canvas.current,
      turntable,
      setLoading,
      onAgeable,
    );
    return () => viewer.current.dispose();
  }, [turntable, onAgeable]);
  useLayoutEffect(() => viewer.current.setSettings(settings), [settings]);
  useLayoutEffect(() => viewer.current.setCamera(shot, zoom), [shot, zoom]);
  useEffect(() => {
    let auto = turntable.auto;
    return turntable.subscribe(() => {
      if (turntable.auto && !auto) viewer.current.resetMeter();
      auto = turntable.auto;
    });
  }, [turntable]);
  return (
    <>
      <div className="glow">
        <i />
        <i />
        <i />
      </div>
      <canvas
        ref={canvas}
        aria-busy={!!loading}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          drag.current = [e.clientX, turntable.angle];
        }}
        onLostPointerCapture={() => (drag.current = null)}
        onPointerMove={(e) => {
          if (drag.current)
            onTurn(drag.current[1] + (e.clientX - drag.current[0]) * 0.68);
        }}
      />
      {loading && (
        <div className={"loading " + loading} role="status">
          <i>✦</i>
          {loadingText}
        </div>
      )}
    </>
  );
}
