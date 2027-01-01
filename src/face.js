import * as THREE from "three";
import { skinMaterial } from "./shading";

// Angles map directly to the painted face. A raised nose and a curved jaw
// keep the same landmarks in place when rotating the camera into profile.
export function drawFace(settings, { add }) {
  const pilot = settings.styleId === 0;
  const jaw = (settings.face - 50) * 0.00172;
  const outline = new THREE.CatmullRomCurve3(
    [
      [0, 0.038, 0.1],
      [0.38, 0.696, 0.74],
      [0.82, 0.856, 0.847],
      [1.19, 0.805, 0.825],
      [1.4, 0.71, 0.795],
      [1.574, 0.579 + jaw, 0.742],
      [1.735, 0.43 + jaw, 0.681],
      [1.91, 0.196 + jaw * 0.65, 0.559],
      [1.986, 0.064, 0.511],
      [1.997, 0.001, 0.484],
    ].map((point) => new THREE.Vector3(...point)),
    false,
    "catmullrom",
  );
  // Move the lower face forwards so the chin stays in line with the lips.
  const chin = (y) =>
    pilot ? 0.125 * THREE.MathUtils.smoothstep(y, 1.45, 1.86) : 0;
  const bump = (a, y, width, height, peak, [above, below]) =>
    height *
    Math.exp(
      -((a / width) ** 2) - ((y - peak) / (y < peak ? above : below)) ** 2,
    );
  const rows = pilot ? 128 : 72;
  const geo = new THREE.PlaneGeometry(1, 1, 160, rows);
  const { position, uv } = geo.attributes;
  for (let row = 0; row <= rows; row++) {
    const { x: y, y: radius, z: front } = outline.getPoint(row / rows);
    for (let column = 0; column <= 160; column++) {
      const a = Math.PI * 2 * (column / 160 - 0.5);
      // Each bump has its own slope above and below its highest point.
      const relief = pilot
        ? bump(a, y, 0.115, 0.128, 1.375, [0.17, 0.07]) +
          bump(a, y, 0.23, 0.036, 1.59, [0.07, 0.04]) +
          bump(a, y, 0.2, 0.03, 1.665, [0.035, 0.05]) +
          bump(a, y, 0.34, 0.03, 1.85, [0.1, 0.07]) -
          bump(a, y, 0.5, 0.022, 1.03, [0.12, 0.12])
        : bump(a, y, 0.121, 0.126, 1.392, [0.12, 0.12]) +
          bump(a, y, 0.244, 0.039, 1.613, [0.089, 0.089]);
      const z = front + chin(y) - radius * (1 - Math.cos(a)) * 0.91 + relief;
      const index = row * 161 + column;
      position.setXYZ(index, radius * Math.sin(a), y, z);
      uv.setXY(index, column / 160, y / 2);
    }
  }
  geo.computeVertexNormals();
  const face = add(geo, portrait(settings));
  const { map } = face.material;
  face.material = pilot
    ? skinMaterial({ map })
    : new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide });
}

function portrait({ skin, eyes, age, mood, styleId = 0 }) {
  const canvas = document.createElement("canvas");
  canvas.width = 2048;
  canvas.height = 800;
  const c = canvas.getContext("2d");
  c.fillStyle = skin;
  c.fillRect(0, 0, 2048, 800);
  c.translate(1024, 0);
  function path(d, color, width = 0) {
    const shape = new Path2D(d);
    if (width) {
      c.strokeStyle = color;
      c.lineWidth = width;
      c.stroke(shape);
    } else {
      c.fillStyle = color;
      c.fill(shape);
    }
  }
  function oval(x, y, w, h, color) {
    c.beginPath();
    c.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
    c.fillStyle = color;
    c.fill();
  }
  function fade(x, y, w, h, color) {
    c.save();
    c.translate(x, y);
    c.scale(w, h);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, color);
    g.addColorStop(1, color.slice(0, 7) + "00");
    oval(0, 0, 1, 1, g);
    c.restore();
  }
  function ramp(top, bottom, ...colors) {
    const g = c.createLinearGradient(0, top, 0, bottom);
    colors.forEach((color, i) =>
      g.addColorStop(i / (colors.length - 1), color),
    );
    return g;
  }
  // Blended foundation, temples and cast shadows at the hairline.
  c.fillStyle = ramp(
    160,
    795,
    "#682440ac",
    "#9441510c",
    "#ffcfc514",
    "#a53b430c",
    "#77374042",
  );
  c.fillRect(-570, 100, 1140, 700);
  // A lighter version of the skin keeps deep tones from turning grey.
  let highlight = "#fff2e575";
  if (styleId === 0) {
    const tone = new THREE.Color(skin).multiplyScalar(1.4);
    const limit = new THREE.Color("#fff2e5");
    for (const k of ["r", "g", "b"]) tone[k] = Math.min(tone[k], limit[k]);
    highlight = "#" + tone.getHexString() + "75";
  }
  fade(-41, 495, 351, 274, highlight);
  for (const s of [-1, 1]) {
    c.save();
    c.scale(s, 1);
    fade(394, 470, 201, 345, "#79182f57");
    fade(215, 522, 138, 74, "#f65c7660");
    fade(113, 515, 196, 54, "#ff657524");
    fade(126, 393, 153, 61, "#a1335269");
    fade(210, 414, 83, 46, "#ac2b4670");
    for (let i = 0; i < 6; i++)
      path("M" + (147 + 13 * i) + " 516l-5 9", "#e567804a", 2);
    oval(183, 511, 4, 2, "#fff3ddbf");
    const arch = styleId === 0 || styleId === 5;
    // One raised brow gives the pilot a confident look.
    if (styleId === 0)
      path(
        s === 1
          ? "M50 352C88 343 150 300 240 331Q176 318 139 327Q74 358 50 352"
          : "M50 358C84 350 152 318 238 345Q172 334 138 342Q72 366 50 358",
        "#3b1826",
      );
    else
      path(
        arch
          ? "M54 350C76 349 155 317 231 343Q175 329 141 337Q66 360 54 350"
          : "M52 361Q141 291 238 349Q150 311 63 366Z",
        "#49232d",
      );
    path("M68 366Q154 300 235 349", "#80434569", 2);
    // Eyeliner has a different pitch per character.
    c.translate(135, 452);
    c.rotate([0.028, -0.016, 0.099, 0.069, 0.075, -0.031][styleId]);
    c.scale(
      1,
      [0.975, 0.935, 1.06, 1.11, 1.015, 0.93][styleId] - (age - 20) * 0.0054,
    );
    c.translate(-135, -445);
    const closed = mood === 2 || (mood === 1 && s === 1);
    if (closed) {
      path(
        "M48 465Q120 392 211 427Q244 430 264 408Q252 433 235 437L263 435Q231 455 206 445Q135 417 48 465",
        "#301122",
      );
      path("M78 434Q145 392 210 414", "#a95656", 3);
    } else {
      const lid =
        "M48 460C81 403 154 379 225 417Q217 466 160 480Q89 493 48 460";
      path(lid, ramp(399, 482, "#a27991", "#f4e5ef", "#fffdfb"));
      c.save();
      c.clip(new Path2D(lid));
      oval(132, 431, 54, 58, "#200f24");
      oval(132, 431, 49, 54, eyes);
      oval(
        132,
        431,
        49,
        55,
        ramp(399, 485, "#140c21f5", "#4513347a", "#ec82911a", "#fff0b59b"),
      );
      oval(132, 431, 20, 35, "#1c0c20");
      oval(132, 435, 15, 21, "#10091e");
      for (let i = 0; i < 19; i++) {
        const a = i * 0.15 + 0.22;
        const x = 132 + Math.cos(a) * 42,
          y = 432 + Math.sin(a) * 47;
        path(
          "M" +
            x +
            " " +
            y +
            "l" +
            -Math.cos(a) * ((i % 3) + 3) +
            " " +
            -Math.sin(a) * ((i % 4) + 5),
          "#fff3b998",
          1.6,
        );
      }
      path(
        "M96 456Q121 485 166 457Q148 483 126 481Q106 478 96 456",
        "#ffdfa999",
      );
      path("M45 462Q123 389 232 445L234 387H48Z", "#42102d49");
      const glint = s === 1 ? 106 : 158;
      oval(glint, 419, 12, 10, "#fff9ef");
      oval(264 - glint, 454, 5.5, 5.5, "#fff9ef");
      oval(glint + 14, 431, 3, 3, "white");
      oval(130, 471, 8, 2.3, "#fff7cccf");
      c.restore();
      path(
        "M45 463Q92 371 201 394C221 399 250 398 275 373Q270 394 246 403L274 396Q252 416 218 430L210 417Q116 376 45 463",
        "#260f1b",
      );
      path(
        "M171 393Q212 393 226 370Q225 384 217 393Q234 390 244 376Q242 393 229 401L201 400Z",
        "#260f1b",
      );
      path(
        "M140 482Q202 475 224 427Q215 459 188 467L207 467L181 472L189 475L158 481Z",
        "#70233b",
      );
      path("M55 417Q121 349 217 389Q116 363 55 417", "#9a4559");
      path("M64 467Q110 497 159 483", "#cf8086", 2);
      path("M97 487Q114 493 138 489", "#fff4eabf", 3);
    }
    c.restore();
  }
  fade(0, 556, 30, 30, "#f466644b");
  path("M-7 552L-11 568L4 566L2 563Z", "#b9444aad");
  oval(5, 548, 4, 3, "#fff5eb");
  if (styleId === 0) oval(246, 511, 4, 4, "#51242f");
  const lipstick = styleId === 0 || styleId === 5;
  fade(0, 649, 106, 35, "#c73a5857");
  c.save();
  if (styleId === 0) {
    // Lift both corners slightly, one more than the other.
    c.translate(0, 640);
    c.rotate(-0.035);
    c.translate(0, -640);
  }
  path(
    "M-86 638Q-49 641 -17 633Q-7 632 0 636Q14 630 28 635Q64 640 86 638Q47 666 0 666Q-52 664 -86 638",
    ramp(633, 666, lipstick ? "#b32046" : "#d5586b", "#e04760", "#ff9fa0"),
  );
  if (mood) {
    path("M-83 636Q0 653 83 636Q10 697 -83 636", "#782038");
    path("M-54 643Q0 651 54 643Q0 662 -54 643", "#fff6e6");
  } else if (styleId === 0) {
    path("M-96 629Q-45 645 0 642Q48 645 99 625Q40 660 -96 629", "#722138");
  } else path("M-92 636Q-37 646 0 641Q43 644 92 636Q20 658 -92 636", "#722138");
  oval(-7, 659, 14, 2, "#ffe7de");
  c.restore();
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.flipY = false;
  return map;
}
