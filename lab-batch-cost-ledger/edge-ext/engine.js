function calculateBatch(vials, unitPrice, massMg = 10) {
  if (!(vials >= 1) || !(unitPrice > 0) || !(massMg > 0)) throw new Error('Enter positive values for vials, unit price, and mass');
  const discountPct = vials >= 10 ? 20 : (vials >= 5 ? 15 : 0);
  const listTotal = vials * unitPrice;
  const netTotal = listTotal * (1 - discountPct / 100);
  const savings = listTotal - netTotal;
  const perVial = netTotal / vials;
  const perMg = perVial / massMg;
  return { vials, discountPct, listTotal: +listTotal.toFixed(2), netTotal: +netTotal.toFixed(2), savings: +savings.toFixed(2), perVial: +perVial.toFixed(2), perMg: +perMg.toFixed(4) };
}
if (typeof module !== 'undefined') module.exports = { calculateBatch };
