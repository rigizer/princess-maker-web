import { createServer } from "vite";
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
const server = await createServer({
  server: { host: "127.0.0.1", port: 0, hmr: false, watch: null },
});
await server.listen();
let browser;
try {
  browser = await chromium.launch({
    executablePath: existsSync("/usr/bin/chromium")
      ? "/usr/bin/chromium"
      : undefined,
    args: ["--enable-unsafe-swiftshader"],
  });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(server.resolvedUrls.local[0]);
  await page.waitForSelector("canvas");
  const portrait = (id) => page.locator(`[data-style-id="${id}"]`);
  const selected = () =>
    page
      .locator('[data-style-id][aria-pressed="true"]')
      .getAttribute("data-style-id");
  assert.equal(await page.locator("[data-style-id]").count(), 6);
  for (const [width, height] of [
    [390, 844],
    [820, 1180],
    [844, 390],
    [1366, 800],
  ]) {
    await page.setViewportSize({ width, height });
    const box = await page.locator("canvas").boundingBox();
    assert(box.height > 200 && box.width > 250);
    assert(
      await page
        .locator("canvas")
        .evaluate((c) => c.width > 0 && !!c.getContext("webgl2")),
    );
    for (let id = 0; id < 6; id++) {
      const bounds = await portrait(id).boundingBox();
      assert(
        bounds.width >= 30 &&
          bounds.x >= 0 &&
          bounds.y >= 0 &&
          bounds.x + bounds.width <= width &&
          bounds.y + bounds.height <= height,
      );
    }
    await page.screenshot({ path: "/tmp/" + width + ".png" });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  const language = page.locator("select");
  await language.selectOption("ja");
  await page.getByText("顔", { exact: true }).click();
  await language.selectOption("en");
  await page.getByText("Body", { exact: true }).click();
  const heights = ["166", "178", "163", "159", "172", "169"];
  for (let id = 1; id < 6; id++) {
    await portrait(id).click();
    assert.equal(await selected(), String(id));
    assert.equal(await page.getByLabel("Height").inputValue(), heights[id]);
  }
  await page.getByTitle("Undo").click();
  assert.equal(await selected(), "4");
  await page.getByTitle("Redo").click();
  assert.equal(await selected(), "5");
  await page.getByLabel("Height").press("End");
  await page.getByTitle("Undo").click();
  assert.equal(await page.getByLabel("Height").inputValue(), heights[5]);
  await page.getByTitle("Redo").click();
  await page.getByText("Save", { exact: true }).click();
  await page.reload();
  assert.equal(await page.getByLabel("Height").inputValue(), "190");
  assert.equal(await selected(), "5");
  await page.getByText("Random", { exact: true }).click();
  const randomStyle = await selected();
  await page.getByText("Reset", { exact: true }).click();
  assert.equal(await selected(), randomStyle);
  assert.equal(
    await page.getByLabel("Height").inputValue(),
    heights[randomStyle],
  );
  for (let i = 0; i < 12; i++)
    await page.getByLabel("+30°", { exact: true }).click();
  assert.equal(await page.getByTitle("Auto rotate").innerText(), "0°");
  // Build the redesigned style at both ends of every body range.
  const broken = await page.evaluate(async () => {
    const { createPrincess } = await import("/src/model.js");
    const { fields, preset } = await import("/src/customization.js");
    const ranges = Object.entries(fields).filter(
      ([, values]) => typeof values[0] === "number",
    );
    const cases = ranges.flatMap(([key, [min, max]]) => [
      { [key]: min },
      { [key]: max },
    ]);
    cases.push({ arm: 48, hips: 108 }, { arm: 70, hips: 80 });
    return cases.filter((change) => {
      let invalid = false;
      createPrincess({ ...preset(0), ...change }).traverse((mesh) => {
        for (const name of ["position", "normal"])
          invalid ||= !!mesh.geometry?.attributes[name]?.array.some(
            (value) => !Number.isFinite(value),
          );
      });
      return invalid;
    });
  });
  assert.deepEqual(broken, []);
  // A character saved with the previous default colours keeps them.
  await page.evaluate(() => {
    localStorage.princess = JSON.stringify({
      styleId: 0,
      dress: "#9b194e",
      eyes: "#e43569",
    });
  });
  await page.reload();
  await page.getByText("Outfit", { exact: true }).click();
  assert.equal(
    await page.locator('[data-field="dress"] .selected').getAttribute("style"),
    "background: rgb(155, 25, 78);",
  );
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} finally {
  await browser?.close();
  await server.close();
}
