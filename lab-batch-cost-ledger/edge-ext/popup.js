document.getElementById('calc').addEventListener('click', () => {
  const vials = parseInt(document.getElementById('vials').value, 10);
  const price = parseFloat(document.getElementById('price').value);
  const mass = parseFloat(document.getElementById('mass').value);
  const sym = document.getElementById('cur').value;
  const out = document.getElementById('out');
  try {
    const r = calculateBatch(vials, price, mass);
    out.textContent = 'Tier: -' + r.discountPct + '% | Net: ' + sym + r.netTotal + ' (Save ' + sym + r.savings + ') | Per vial: ' + sym + r.perVial + ' | Per mg: ' + sym + r.perMg;
  } catch (e) {
    out.textContent = e.message;
  }
});
