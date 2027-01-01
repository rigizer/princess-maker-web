import { estimateRefresh } from "./quality";

// 주소에 ?fps=1을 붙이면 실제 기기에서 프레임을 확인할 수 있다.
export function createMeter(parent) {
  const box = document.createElement("output");
  box.className = "meter";
  box.setAttribute("aria-hidden", "true");
  const text = document.createTextNode("fps –");
  box.append(text);
  parent.append(box);
  const intervals = new Float32Array(240),
    halves = []; // 최근 10초를 0.5초씩 나눈 fps
  let used = 0,
    next = 0,
    refresh = 0,
    running = 0,
    frames = 0,
    slow = 0,
    cpu = 0,
    recent = 0,
    recentTime = 0;
  function reset() {
    used = next = running = frames = slow = cpu = recent = recentTime = 0;
    halves.length = 0;
  }
  return {
    reset,
    frame(interval, cpuMs, info, ratio) {
      if (!interval || interval > 1000) return;
      intervals[next] = interval;
      next = (next + 1) % intervals.length;
      used = Math.min(used + 1, intervals.length);
      running += interval;
      recentTime += interval;
      frames++;
      recent++;
      cpu += cpuMs;
      if (interval > 20) slow++;
      if (recentTime < 500) return;
      const fps = (recent / recentTime) * 1000;
      recent = recentTime = 0;
      halves.push(fps);
      if (halves.length > 20) halves.shift();
      if (used > 20)
        refresh = Math.max(
          refresh,
          estimateRefresh(intervals.slice(0, used).sort()),
        );
      text.data =
        `${fps.toFixed(1)} fps · display ~${refresh || "?"}Hz\n` +
        `min ${Math.min(...halves).toFixed(1)} / 10s · >20ms ${((slow / frames) * 100).toFixed(1)}%\n` +
        `avg ${((frames / running) * 1000).toFixed(1)} / ${(running / 1000).toFixed(0)}s · cpu ${(cpu / frames).toFixed(2)}ms\n` +
        `dpr ${ratio.toFixed(2)} · ${info.calls} draws · ${(info.triangles / 1000).toFixed(0)}k tris`;
    },
    idle() {
      if (text.data.startsWith("fps") || text.data.startsWith("⏸")) return;
      text.data = "⏸ " + text.data;
    },
    dispose: () => box.remove(),
  };
}
