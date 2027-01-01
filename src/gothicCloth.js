import * as T from "three";

// The chosen dress colour covers the broad velvet areas. Its shadow and lining
// follow it; near-black dresses are paired with wine.
export function gothicColors(dress) {
  const base = new T.Color(dress);
  const { h, s, l } = base.getHSL({}, T.SRGBColorSpace);
  const wine = l < 0.22 && s < 0.45;
  const tone = (saturation, lightness) =>
    "#" +
    new T.Color()
      .setHSL(h, saturation, lightness, T.SRGBColorSpace)
      .getHexString();
  return {
    main: dress,
    lace: wine
      ? "#761b39"
      : l > 0.7
        ? tone(s * 0.32, l - 0.36)
        : tone(s * 0.72, l * 0.56),
    satin: wine
      ? "#2c1c35"
      : l > 0.7
        ? tone(s * 0.2, 0.3)
        : tone(s * 0.5, l * 0.4),
    gold: "#d8b580",
  };
}

export function gothicCloth(dress) {
  const { main, lace, satin, gold } = gothicColors(dress);
  const standard = (options) =>
    new T.MeshStandardMaterial({ side: T.DoubleSide, ...options });
  const cloth = {
    velvet: new T.MeshPhysicalMaterial({
      side: T.DoubleSide,
      color: main,
      roughness: 0.96,
      sheen: 0.75,
      sheenRoughness: 0.55,
      sheenColor: new T.Color(main).lerp(new T.Color("#8064b0"), 0.35),
    }),
    satin: standard({ color: satin, roughness: 0.43 }),
    lining: standard({ color: lace, roughness: 0.82 }),
    metal: standard({ color: gold, roughness: 0.34, metalness: 0.3 }),
    lace: standard({
      color: lace,
      roughness: 0.9,
      map: lacePattern(),
      alphaTest: 0.42,
    }),
  };
  // Skirt panels also carry fold shadows in their vertex colours.
  for (const [name, source] of [
    ["overskirt", cloth.velvet],
    ["underskirt", cloth.lining],
  ]) {
    cloth[name] = source.clone();
    cloth[name].vertexColors = true;
  }
  return cloth;
}

// One repeat of a floral lace: a scalloped edge, a flower and a net ground.
function lacePattern() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const c = canvas.getContext("2d");
  c.strokeStyle = c.fillStyle = "white";
  c.lineWidth = 5;
  for (let i = -256; i < 512; i += 32) {
    c.beginPath();
    c.moveTo(i, 26);
    c.lineTo(i + 192, 218);
    c.moveTo(i, 218);
    c.lineTo(i + 192, 26);
    c.stroke();
  }
  // Clear the net below the scallop before drawing its outline.
  c.globalCompositeOperation = "destination-out";
  c.beginPath();
  c.moveTo(0, 256);
  c.lineTo(0, 180);
  c.quadraticCurveTo(128, 300, 256, 180);
  c.lineTo(256, 256);
  c.fill();
  c.globalCompositeOperation = "source-over";
  c.lineWidth = 17;
  c.beginPath();
  c.moveTo(-4, 178);
  c.quadraticCurveTo(128, 298, 260, 178);
  c.stroke();
  c.fillRect(0, 0, 256, 30);
  for (const [x, y, r] of [
    [128, 130, 50],
    [0, 92, 34],
    [256, 92, 34],
  ]) {
    for (let i = 0; i < 6; i++) {
      const a = (i * Math.PI) / 3;
      c.beginPath();
      c.ellipse(
        x + r * 0.62 * Math.cos(a),
        y + r * 0.62 * Math.sin(a),
        r * 0.48,
        r * 0.29,
        a,
        0,
        Math.PI * 2,
      );
      c.fill();
    }
    c.globalCompositeOperation = "destination-out";
    c.beginPath();
    c.arc(x, y, r * 0.17, 0, Math.PI * 2);
    c.fill();
    c.globalCompositeOperation = "source-over";
  }
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.wrapS = T.RepeatWrapping;
  map.anisotropy = 8;
  return map;
}
