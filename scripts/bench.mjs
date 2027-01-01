// 자동 회전 중 프레임당 CPU 시간, 드로우콜, 삼각형, 할당량을 여섯 스타일에서 잰다.
//   npm run bench -- [--root 폴더] [--dpr 3] [--cpu 4,6] [--seconds 3] [--stand-in | --model 폴더] [--json 파일]
// 드로우콜은 세기만 하고 삼각형 0개로 제출한다. 소프트웨어 GPU의 래스터 시간이
// CPU 수치에 섞이지 않게 하기 위해서다. 실제 휴대폰의 fps는 ?fps=1로 확인한다.
import { build, preview } from "vite";
import { chromium } from "playwright";
import { existsSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { parseArgs } from "node:util";

const { values: options } = parseArgs({
  options: {
    root: { type: "string", default: "." },
    dpr: { type: "string", default: "3" },
    cpu: { type: "string", default: "4,6" },
    seconds: { type: "string", default: "3" },
    "stand-in": { type: "boolean", default: false },
    model: { type: "string" },
    json: { type: "string" },
  },
});
const root = resolve(options.root),
  outDir = mkdtempSync(join(tmpdir(), "atelier-bench-")),
  seconds = +options.seconds;
await build({ root, logLevel: "error", build: { outDir, emptyOutDir: true } });
const server = await preview({
  root,
  logLevel: "error",
  build: { outDir },
  preview: { host: "127.0.0.1", port: 0 },
});
const browser = await chromium.launch({
  executablePath: existsSync("/usr/bin/chromium")
    ? "/usr/bin/chromium"
    : undefined,
  args: ["--enable-unsafe-swiftshader"],
});
const rows = [];
try {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: +options.dpr,
    hasTouch: true,
  });
  page.on("pageerror", (error) => console.error(error.message));
  await page.addInitScript(() => {
    const count = (window.bench = { frames: 0, draws: 0, triangles: 0 });
    const gl = WebGL2RenderingContext.prototype;
    const { clear, drawElements, drawArrays } = gl;
    gl.clear = function (mask) {
      count.frames++;
      return clear.call(this, mask);
    };
    gl.drawElements = function (mode, n, type, offset) {
      count.draws++;
      count.triangles += n / 3;
      return drawElements.call(this, mode, 0, type, offset);
    };
    gl.drawArrays = function (mode, first, n) {
      count.draws++;
      count.triangles += n / 3;
      return drawArrays.call(this, mode, first, 0);
    };
    // 슬라이더를 한 번 움직인 프레임의 시간. 입력을 처리하고 그 결과를 그리기까지다.
    window.edits = [];
    let started = 0,
      spent = 0;
    addEventListener("input", () => (started = performance.now()), true);
    addEventListener("input", () => (spent += performance.now() - started));
    const schedule = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (draw) =>
      schedule((now) => {
        const before = performance.now();
        draw(now);
        if (spent) window.edits.push(spent + performance.now() - before);
        spent = 0;
      });
  });
  if (options["stand-in"] || options.model) {
    const { routeStandIn } = await import("./stand-in.mjs");
    await routeStandIn(page, {}, options.model);
  }
  // 외곽선까지 포함한 최고 화질로 고정해 잰다.
  await page.goto(server.resolvedUrls.local[0] + "?quality=0");
  await page.waitForSelector("canvas");
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Performance.enable");
  async function sample() {
    const { metrics } = await cdp.send("Performance.getMetrics");
    const m = Object.fromEntries(metrics.map((x) => [x.name, x.value]));
    return {
      ...(await page.evaluate(() => ({ ...window.bench }))),
      script: m.ScriptDuration,
      main: m.ScriptDuration + m.LayoutDuration + m.RecalcStyleDuration,
      time: m.Timestamp,
    };
  }
  async function measure(action) {
    const a = await sample();
    await action();
    const b = await sample();
    return Object.fromEntries(Object.keys(a).map((k) => [k, b[k] - a[k]]));
  }
  const spin = page.locator(".dock button:has(.lucide-orbit)"),
    slider = page.locator("aside input[type=range]").nth(1);
  for (let id = 0; id < 6; id++) {
    await page.locator(`[data-style-id="${id}"]`).click();
    await page.waitForTimeout(1200);
    await page
      .waitForFunction(() => !document.querySelector('[aria-busy="true"]'))
      .catch(() => {});
    for (const rate of options.cpu.split(",").map(Number)) {
      await spin.click();
      await cdp.send("Emulation.setCPUThrottlingRate", { rate });
      await page.waitForTimeout(600);
      const wait = () => page.waitForTimeout(seconds * 1000);
      const run = await measure(wait);
      await cdp.send("HeapProfiler.startSampling", {
        samplingInterval: 2048,
        includeObjectsCollectedByMajorGC: true,
        includeObjectsCollectedByMinorGC: true,
      });
      const heapRun = await measure(wait);
      const { profile } = await cdp.send("HeapProfiler.stopSampling");
      let bytes = 0;
      (function walk(node) {
        bytes += node.selfSize;
        node.children.forEach(walk);
      })(profile.head);
      await cdp.send("Emulation.setCPUThrottlingRate", { rate: 1 });
      await page.waitForTimeout(100);
      await spin.click();
      await cdp.send("Emulation.setCPUThrottlingRate", { rate });
      const edits = 12;
      await page.evaluate(() => (window.edits.length = 0));
      const edit = await measure(async () => {
        for (let i = 0; i < edits; i++) {
          await slider.press(i % 2 ? "ArrowLeft" : "ArrowRight");
          await page.waitForTimeout(80);
        }
      });
      await cdp.send("Emulation.setCPUThrottlingRate", { rate: 1 });
      const times = await page.evaluate(() => window.edits);
      times.sort((a, b) => a - b);
      rows.push({
        style: id,
        cpu: rate + "x",
        "renders/s": +(run.frames / run.time).toFixed(1),
        "JS ms/frame": +((run.script / run.frames) * 1000).toFixed(2),
        "main ms/frame": +((run.main / run.frames) * 1000).toFixed(2),
        draws: run.draws / run.frames,
        triangles: Math.round(run.triangles / run.frames),
        "alloc KB/frame": +(bytes / heapRun.frames / 1024).toFixed(1),
        // 80ms 동안 이어지는 평소 프레임까지 더한 값
        "JS ms/edit": +((edit.script / edits) * 1000).toFixed(1),
        "edit frame ms": +times[times.length >> 1].toFixed(1),
      });
      console.error("style", id, rate + "x");
    }
  }
  console.log(`390x844 DPR ${options.dpr}, ${root}`);
  console.table(rows);
  console.log(
    "주의: 컨테이너 CPU와 삼각형 0개 제출로 잰 값이므로 실제 휴대폰의 fps를 뜻하지 않습니다.",
  );
  if (options.json) writeFileSync(options.json, JSON.stringify(rows, null, 1));
} finally {
  await browser.close();
  await server.close();
  rmSync(outDir, { recursive: true, force: true });
}
