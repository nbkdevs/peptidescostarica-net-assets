'use strict';
const http = require('http');
const PORT = Number(process.env.PORT || 8080);

function calc(vials, unitPrice, massMg) {
  const disc = vials >= 10 ? 20 : (vials >= 5 ? 15 : 0);
  const listTotal = vials * unitPrice;
  const netTotal = listTotal * (1 - disc / 100);
  return {
    vials, discountPct: disc,
    listTotal: +listTotal.toFixed(2),
    netTotal: +netTotal.toFixed(2),
    savings: +(listTotal - netTotal).toFixed(2),
    perVial: +(netTotal / vials).toFixed(2),
    perMg: +((netTotal / vials) / massMg).toFixed(4),
  };
}

const HTML = '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  + '<title>Lab Batch Cost &amp; Tier Ledger</title>'
  + '<style>body{margin:0;padding:24px;font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc}.box{max-width:680px;margin:0 auto;background:#1e293b;padding:22px;border-radius:12px;border:1px solid #334155}h1{margin:0 0 8px;color:#38bdf8;font-size:1.45rem}label{display:block;margin:10px 0 4px;color:#94a3b8;font-size:.85rem}input,select{width:100%;box-sizing:border-box;padding:9px;border-radius:8px;border:1px solid #475569;background:#0f172a;color:#fff}button{margin-top:14px;width:100%;padding:11px;border:0;border-radius:8px;background:#38bdf8;color:#0f172a;font-weight:700;cursor:pointer}pre{background:#0f172a;padding:14px;border-radius:8px;border:1px solid #334155;overflow:auto}a{color:#38bdf8}</style>'
  + '</head><body><div class="box"><h1>Lab Batch Cost &amp; Tier Ledger</h1>'
  + '<label>Vials in Single-Lot Order</label><input id="v" type="number" min="1" value="10"/>'
  + '<label>List Price per Vial</label><input id="p" type="number" step="0.01" min="0.01" value="80"/>'
  + '<label>Net Mass per Vial (mg)</label><input id="m" type="number" step="0.1" min="0.1" value="10"/>'
  + '<label>Currency</label><select id="c"><option value="USD">USD ($)</option><option value="CRC">CRC (₡)</option></select>'
  + '<button onclick="go()">Calculate Batch Totals</button><pre id="out">Click Calculate Batch Totals.</pre>'
  + '<p style="font-size:.82rem;color:#94a3b8">For laboratory research use only. Not medical advice. · Reference: <a href="https://peptidescostarica.net/bulk-discounts/">bulk research peptides Costa Rica</a></p>'
  + '</div><script>async function go(){var q=new URLSearchParams({v:v.value,p:p.value,m:m.value});var r=await fetch("/api/calc?"+q).then(function(x){return x.json();});out.textContent=JSON.stringify(Object.assign({currency:c.value},r),null,2);}go();</script></body></html>';

const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://localhost');
  if (u.pathname === '/api/calc') {
    const v = Math.max(1, Number(u.searchParams.get('v') || 10));
    const p = Math.max(0.01, Number(u.searchParams.get('p') || 80));
    const m = Math.max(0.1, Number(u.searchParams.get('m') || 10));
    res.writeHead(200, { 'Content-Type': 'application/json' });
    return res.end(JSON.stringify(calc(v, p, m)));
  }
  if (u.pathname === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    return res.end('{"ok":true}');
  }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  res.end(HTML);
});

if (require.main === module) {
  server.listen(PORT, () => console.log('Lab Batch Cost Ledger listening on', PORT));
}
module.exports = { calc, server };
