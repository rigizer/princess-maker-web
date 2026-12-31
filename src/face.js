import { CanvasTexture, SRGBColorSpace } from "three";
export function portrait({ skin, eyes, age, mood, styleId = 0 }) {
  const canvas = document.createElement("canvas");
  canvas.width = 2048;
  canvas.height = 800;
  const c = canvas.getContext("2d");
  c.fillStyle = skin;
  c.fillRect(0, 0, 2048, 800);
  c.translate(1024, 0);
  function path(d, color, line = 0) {
    const p = new Path2D(d);
    if (line) {
      c.strokeStyle = color;
      c.lineWidth = line;
      c.stroke(p);
    } else {
      c.fillStyle = color;
      c.fill(p);
    }
  }
  function dot(x, y, r, h, color) {
    c.fillStyle = color;
    c.beginPath();
    c.ellipse(x, y, r, h, 0, 0, 7);
    c.fill();
  }
  for (const side of [-1, 1]) {
    c.save();
    c.scale(side, 1);
    const blush = c.createRadialGradient(186, 542, 0, 186, 542, 110);
    blush.addColorStop(0, "#ff667d88");
    blush.addColorStop(1, "#fd506000");
    dot(186, 542, 112, 111, blush);
    for (let i = 0; i < 4; i++)
      path("M" + (156 + i * 14) + " 530l-6 13", "#d5697199", 2);
    path("M55 367Q140 306 237 347Q140 325 66 375Z", "#4b2538");
    c.translate(0, 451);
    const openness = [1, 0.87, 1.04, 1.12, 0.97, 0.84][styleId];
    c.scale(1, openness - (age - 20) * 0.006);
    c.translate(0, -451);
    if (mood === 2 || (mood === 1 && side === 1))
      path(
        "M55 467Q126 381 229 428L253 418Q235 449 205 440Q124 418 55 467",
        "#301124",
      );
    else {
      const shape = "M55 466 Q105 361 225 416 Q220 501 135 506 Q79 502 55 466";
      path(shape, "#fffafa");
      c.save();
      c.clip(new Path2D(shape));
      dot(134, 447, 60, 75, "#30162f");
      dot(134, 447, 53, 69, eyes);
      const shade = c.createLinearGradient(0, 400, 0, 510);
      shade.addColorStop(0, "#210d2afa");
      shade.addColorStop(0.65, "#2a072e22");
      shade.addColorStop(1, "#ffdab877");
      dot(134, 447, 54, 68, shade);
      dot(134, 439, 24, 43, "#240e29");
      path("M98 475Q135 503 168 472Q147 524 98 475", "#fff0b788");
      dot(105, 425, 14, 16, "white");
      dot(172, 459, 7, 7, "white");
      dot(115, 484, 4, 5, "white");
      c.restore();
      path(
        "M51 470Q98 360 207 396Q232 403 255 380L242 406L264 396Q241 425 212 443L216 423Q105 378 51 470",
        "#270e22",
      );
      path("M199 403l20 -25 -6 30 M183 400l12 -22 -2 24", "#270e22");
      path("M150 505 Q209 497 226 460 Q210 504 150 505", "#60283c");
      path("M66 415Q110 366 186 378", "#ae626c", 3);
    }
    c.restore();
  }
  path("M-6 557l-7 18 17 6", "#be6463");
  dot(1, 549, 5, 5, "white");
  path("M-66 645Q-6 629 64 645Q0 685 -66 645", "#ec8190");
  path(
    mood ? "M-74 635Q0 656 74 635Q0 716 -74 635" : "M-69 640Q0 654 69 640",
    "#89284c",
    mood ? 0 : 4,
  );
  dot(-5, 663, 14, 3, "#ffddd9");
  const map = new CanvasTexture(canvas);
  map.colorSpace = SRGBColorSpace;
  map.flipY = false;
  return map;
}
