const BANDS = {
  fridge: { min: 2, max: 8, baseDays: 28, label: '2–8 °C' },
  freezer: { min: -25, max: -15, baseDays: 365, label: '−25 to −15 °C' },
  ambient: { min: 15, max: 25, baseDays: 7, label: '15–25 °C' },
};

function evaluateColdChain(tierKey, readings, intervalHours = 2) {
  const tier = BANDS[tierKey] || BANDS.fridge;
  const nums = readings.filter(n => typeof n === 'number' && !Number.isNaN(n));
  if (!nums.length) throw new Error('At least one numeric temperature reading is required');
  const mean = nums.reduce((a, b) => a + b, 0) / nums.length;
  const peak = Math.max(...nums);
  const low = Math.min(...nums);
  const outCount = nums.filter(v => v < tier.min || v > tier.max).length;
  const outHours = outCount * intervalHours;
  const status = outHours === 0 ? 'IN_SPEC' : (outHours <= 6 ? 'MINOR_EXCURSION' : 'MAJOR_EXCURSION');
  const guidanceDays = outHours === 0 ? tier.baseDays : (outHours <= 6 ? Math.max(1, Math.round(tier.baseDays * 0.7)) : 0);
  return { status, count: nums.length, mean: +mean.toFixed(2), peak: +peak.toFixed(2), low: +low.toFixed(2), outCount, outHours: +outHours.toFixed(2), guidanceDays, band: tier.label };
}
if (typeof module !== 'undefined') module.exports = { BANDS, evaluateColdChain };
