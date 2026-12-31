import { useLayoutEffect, useRef } from "react";
import * as T from "three";
import { createPrincess } from "./model";
export function Stage({ settings, angle, rotate, zoom }) {
  const canvas = useRef(),
    state = useRef(),
    drag = useRef();
  useLayoutEffect(() => {
    const el = canvas.current,
      renderer = new T.WebGLRenderer({
        canvas: el,
        alpha: true,
        antialias: true,
      });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    const camera = new T.OrthographicCamera(-3, 3, 3, -3, 0.1, 80),
      scene = new T.Scene();
    camera.position.z = 20;
    scene.add(new T.HemisphereLight(0xfff2f3, 0xffcee6, 1.96));
    for (const [x, y, z, color, power] of [
      [-3, 4, 7, 0xfff5ef, 1.67],
      [4, 4, -3, 0xffa0ce, 3.1],
      [-3, 2, -3, 0xb7abff, 3.5],
    ]) {
      const light = new T.DirectionalLight(color, power);
      light.position.set(x, y, z);
      scene.add(light);
    }
    function draw() {
      const w = el.clientWidth,
        h = el.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      // Fit the elbows at the default framing, then let close-ups crop the arms.
      const span = state.current.zoom * Math.max(1, (5.38 * h) / (6.95 * w));
      camera.top = 0.57;
      camera.bottom = 0.57 - span;
      camera.left = (-span * w) / h / 2;
      camera.right = -camera.left;
      camera.updateProjectionMatrix();
      renderer.render(scene, camera);
    }
    state.current = { scene, draw, zoom };
    const observer = new ResizeObserver(draw);
    observer.observe(el);
    return () => {
      observer.disconnect();
      renderer.dispose();
    };
  }, []);
  useLayoutEffect(() => {
    const { scene } = state.current,
      model = createPrincess(settings);
    model.scale.y = -settings.height / 166;
    state.current.model = model;
    scene.add(model);
    return () => {
      scene.remove(model);
      model.traverse((m) => {
        if (m.isMesh) {
          m.geometry.dispose();
          m.material.map?.dispose();
          m.material.dispose();
        }
      });
    };
  }, [settings]);
  useLayoutEffect(() => {
    const s = state.current;
    s.zoom = zoom;
    s.model.rotation.y = (angle * Math.PI) / 180;
    s.draw();
  }, [zoom, angle, settings]);
  return (
    <canvas
      ref={canvas}
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        drag.current = [e.clientX, angle];
      }}
      onLostPointerCapture={() => (drag.current = null)}
      onPointerMove={(e) => {
        if (drag.current)
          rotate(
            drag.current[1] + Math.round((e.clientX - drag.current[0]) * 0.68),
          );
      }}
    />
  );
}
