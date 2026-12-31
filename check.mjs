import { createServer } from "vite";
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
const server = await createServer({ server: { host: "127.0.0.1", port: 0 } });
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
    await page.screenshot({ path: "/tmp/" + width + ".png" });
  }
  const language = page.locator("select");
  await language.selectOption("ja");
  await page.getByText("顔", { exact: true }).click();
  await language.selectOption("en");
  await page.getByText("Body", { exact: true }).click();
  await page.getByLabel("Height").press("End");
  await page.getByTitle("Undo").click();
  assert.equal(await page.getByLabel("Height").inputValue(), "166");
  await page.getByTitle("Redo").click();
  await page.getByText("Save", { exact: true }).click();
  await page.reload();
  assert.equal(await page.getByLabel("Height").inputValue(), "190");
  await page.getByText("Random", { exact: true }).click();
  await page.getByText("Reset", { exact: true }).click();
  for (let i = 0; i < 12; i++)
    await page.getByLabel("+30°", { exact: true }).click();
  assert.equal(await page.getByTitle("Auto rotate").innerText(), "0°");
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} finally {
  await browser?.close();
  await server.close();
}
