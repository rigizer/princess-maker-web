// 스타일 선택 버튼에 쓰는 초상화를 게임 화면에서 찍어 public/models에 저장한다.
//   node scripts/portraits.mjs
// 여섯 명 모두 같은 배경과 빛에서 머리 크기에 맞춘 같은 구도로 찍는다.
import { createServer } from "vite";
import { chromium } from "playwright";
import { existsSync, writeFileSync } from "node:fs";

const SIZE = 176; // 저장하는 그림의 한 변(px)
const server = await createServer({
  logLevel: "error",
  server: { host: "127.0.0.1", port: 0, hmr: false, watch: null },
});
await server.listen();
const browser = await chromium.launch({
  executablePath: existsSync("/usr/bin/chromium")
    ? "/usr/bin/chromium"
    : undefined,
  args: ["--enable-unsafe-swiftshader"],
});
try {
  const page = await browser.newPage({
    viewport: { width: 1366, height: 1000 },
    deviceScaleFactor: 2,
    reducedMotion: "reduce",
  });
  await page.goto(server.resolvedUrls.local[0] + "?debug=1&quality=0");
  const buttons = page.locator("[data-style-id]");
  await page.locator("nav button").nth(1).click();
  for (const button of await buttons.all()) {
    await button.click();
    await page.waitForFunction(
      () => window.atelier.state.ready && !window.atelier.state.awake,
    );
    // 얼굴 옆에 손이 걸리지 않는 마지막 자세로 찍는다.
    const name = await page.evaluate(async () => {
      const { find, preset, range } = await import("/src/customization.js");
      const id = +document.querySelector('[data-style-id][aria-pressed="true"]')
        .dataset.styleId;
      window.atelier.setSettings({
        ...preset(id),
        pose: range(id, "pose").length - 1,
      });
      return find(id).name;
    });
    await page.waitForFunction(() => !window.atelier.state.awake);
    const data = await page.evaluate((size) => {
      const canvas = document.querySelector("canvas"),
        { rig, camera } = window.atelier.state,
        m = rig.bones.get("head").matrixWorld.elements,
        scale = Math.hypot(m[0], m[1], m[2]);
      window.atelier.draw();
      const unit = canvas.height / (camera.top - camera.bottom),
        side = 0.4 * scale * unit,
        x = (m[12] - camera.left) * unit,
        y = (camera.top - (m[13] + 0.115 * scale)) * unit;
      const out = Object.assign(document.createElement("canvas"), {
          width: size,
          height: size,
        }),
        pen = out.getContext("2d"),
        sky = pen.createRadialGradient(
          size * 0.5,
          size * 0.45,
          0,
          size * 0.5,
          size * 0.5,
          size * 0.62,
        );
      sky.addColorStop(0, "#d987ad");
      sky.addColorStop(1, "#6d2f5c");
      pen.fillStyle = sky;
      pen.fillRect(0, 0, size, size);
      pen.imageSmoothingQuality = "high";
      pen.drawImage(
        canvas,
        x - side / 2,
        y - side / 2,
        side,
        side,
        0,
        0,
        size,
        size,
      );
      return out.toDataURL("image/webp", 0.88);
    }, SIZE);
    const file = `public/models/${name}.webp`;
    writeFileSync(file, Buffer.from(data.split(",")[1], "base64"));
    console.log(file);
  }
} finally {
  await browser.close();
  await server.close();
}
