document.getElementById('check').addEventListener('click', () => {
  const tier = document.getElementById('tier').value;
  const interval = parseFloat(document.getElementById('interval').value) || 1;
  const vals = document.getElementById('readings').value.split(/[\s,;]+/).map(Number).filter(n => !Number.isNaN(n));
  const out = document.getElementById('out');
  try {
    const r = evaluateColdChain(tier, vals, interval);
    out.textContent = 'Status: ' + r.status + ' | Mean: ' + r.mean + '°C | Peak: ' + r.peak + '°C | Out-of-range: ' + r.outHours + 'h (' + r.outCount + '/' + r.count + ') | Guidance: ' + (r.guidanceDays ? r.guidanceDays + ' days' : 'Re-verify sample');
  } catch (e) {
    out.textContent = e.message;
  }
});
