// Age, height and arm length -> bone scales and morph weights. cfg = princess.json. No dependencies.
// figure(cfg, {age, height, arm}) -> { scales: {bone: uniform scale}, morphs: {age_young, age_mature}, shapeSliders, figureHeight, heads }
// Set every listed bone with bone.scale.setScalar(v). root stands on the ground, so the feet stay there. The head scales about its pivot and
// the neck joint is weighted to the neck alone, so both joints stay closed.
// Works with every princess.json that has a `figure`: fields that older files lack fall back to values that change nothing.
export function figure(cfg, { age, height, arm } = {}) {
  const f = cfg.figure, clampAge = Math.round(Math.min(f.ages[1], Math.max(f.ages[0], age ?? f.defaultAge))), row = f.table[clampAge];
  const H = height ?? row.defaultHeight, full = H * f.figurePerCm, usual = row.defaultHeight * f.figurePerCm;
  const head = (usual / row.heads) * (full / usual) ** (f.headHeightExponent ?? 0.5); // head height; grows more slowly than the body
  const headWorld = head / f.headHeight, known = f.spineY !== undefined && f.neckY !== undefined, sp = known ? row.spine ?? 1 : 1, nk = known ? row.neck ?? 1 : 1, sh = row.shoulder ?? 1;
  const spineY = f.spineY ?? 0, neckY = f.neckY ?? 0;
  // spine below 1 shortens the trunk, root then grows to keep the height: longer legs, higher waist
  const headJoint = spineY + (neckY - spineY + (f.headJointY - neckY) * nk) * sp, root = (full - head) / headJoint;
  // shoulder above 1 keeps the shoulder line wide under the large head; the arm takes it back
  const limb = (1 + (((arm ?? cfg.defaults?.arm ?? 59) - 59) / 59) * (f.armGain ?? 0.6)) * (row.arm ?? 1) / (sp * sh);
  const share = f.handHeadShare ?? 0.5, hand = root ** (1 - share) * headWorld ** share; // hands follow the body, and the head a little
  const scales = { root, spine: sp, neck: nk, head: headWorld / (root * sp * nk), leftShoulder: sh, rightShoulder: sh, leftUpperArm: limb, rightUpperArm: limb, leftHand: hand / (limb * root * sp * sh), rightHand: hand / (limb * root * sp * sh) };
  for (const [k, v] of Object.entries(scales)) if (!(v > 0.2 && v < 5)) throw new Error(`figure: ${k} scale is ${v}; princess.json does not fit this recipe`);
  return { scales, morphs: { age_young: row.age_young, age_mature: row.age_mature }, shapeSliders: row.shapeSliders, figureHeight: full, heads: full / head };
}
// Morph weights of the body sliders. Under 18 bust and hips are always neutral, whatever value is stored.
export function sliders(cfg, values) {
  const out = {}, open = figure(cfg, values).shapeSliders;
  for (const [k, m] of Object.entries(cfg.morphMap)) {
    const [lo, loName] = m.min, [hi, hiName] = m.max, v = !open && (k === "bust" || k === "hips") ? m.rest : Math.min(hi, Math.max(lo, values[k] ?? m.rest));
    out[loName] = v < m.rest ? (m.rest - v) / (m.rest - lo) : 0; out[hiName] = v > m.rest ? (v - m.rest) / (hi - m.rest) : 0;
  }
  return out;
}
