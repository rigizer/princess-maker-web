// Age, height and arm length -> bone scales and morph weights. cfg = princess.json. No dependencies.
// figure(cfg, {age, height, arm}) -> { scales: {bone: uniform scale}, morphs: {age_young, age_mature}, shapeSliders, figureHeight, heads }
// Set every listed bone with bone.scale.setScalar(v). root stands on the ground, so the feet stay there. The head scales about its pivot and
// the neck joint is weighted to the neck alone, so both joints stay closed.
export function figure(cfg, { age, height, arm } = {}) {
  const f = cfg.figure, clampAge = Math.round(Math.min(f.ages[1], Math.max(f.ages[0], age ?? f.defaultAge))), row = f.table[clampAge];
  const H = height ?? row.defaultHeight, full = H * f.figurePerCm, usual = row.defaultHeight * f.figurePerCm;
  const head = (usual / row.heads) * (full / usual) ** f.headHeightExponent; // head height; grows more slowly than the body
  const headWorld = head / f.headHeight, sp = row.spine ?? 1, nk = row.neck ?? 1;
  // spine and neck scales shift length from the trunk to the legs and neck at mature ages
  const headJoint = f.spineY + (f.neckY - f.spineY + (f.headJointY - f.neckY) * nk) * sp, root = (full - head) / headJoint;
  const limb = (1 + (((arm ?? cfg.defaults.arm) - 59) / 59) * f.armGain) * row.arm / sp, hand = (full / f.crown) ** f.headHeightExponent; // hands follow the height, not the enlarged head
  return {
    scales: { root, spine: sp, neck: nk, head: headWorld / (root * sp * nk), leftUpperArm: limb, rightUpperArm: limb, leftHand: hand / (limb * root * sp), rightHand: hand / (limb * root * sp) },
    morphs: { age_young: row.age_young, age_mature: row.age_mature }, shapeSliders: row.shapeSliders, figureHeight: full, heads: full / head,
  };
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
