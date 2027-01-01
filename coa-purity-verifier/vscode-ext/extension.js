const vscode = require('vscode');

function activate(context) {
  const cmd = vscode.commands.registerCommand('coaPurityVerifier.open', () => {
    const panel = vscode.window.createWebviewPanel('coaPurityVerifier', 'COA Purity & Lot Record Verifier', vscode.ViewColumn.One, { enableScripts: true });
    panel.webview.html = '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>'
      + 'body{font-family:system-ui,sans-serif;padding:18px;background:#0f172a;color:#f8fafc;max-width:640px}'
      + 'label{display:block;margin:8px 0 3px;color:#94a3b8;font-size:13px}'
      + 'input{width:100%;padding:8px;border-radius:6px;border:1px solid #334155;background:#1e293b;color:#fff}'
      + 'button{margin-top:12px;padding:10px 16px;border:0;border-radius:6px;background:#38bdf8;color:#0f172a;font-weight:700;cursor:pointer}'
      + '#res{margin-top:14px;padding:12px;border-radius:8px;background:#1e293b;border:1px solid #334155;white-space:pre-wrap}'
      + '</style></head><body><h2>COA Purity &amp; Lot Record Verifier</h2>'
      + '<label>Lot ID</label><input id="lot" value="CR-2026-041" />'
      + '<label>HPLC Purity (%)</label><input id="pur" type="number" step="0.1" value="99.3" />'
      + '<label>Theoretical MW (Da)</label><input id="tmw" type="number" step="0.01" value="1419.53" />'
      + '<label>Observed MS MW (Da)</label><input id="omw" type="number" step="0.01" value="1419.61" />'
      + '<label>Labeled Mass (mg)</label><input id="lm" type="number" step="0.1" value="10.0" />'
      + '<label>Measured Mass (mg)</label><input id="mm" type="number" step="0.1" value="10.2" />'
      + '<button onclick="run()">Verify COA Record</button><div id="res">Ready.</div>'
      + '<p style="font-size:12px;color:#64748b">For laboratory research use only. Not medical advice.</p>'
      + '<script>function run(){var pur=+document.getElementById("pur").value,tmw=+document.getElementById("tmw").value,omw=+document.getElementById("omw").value,lm=+document.getElementById("lm").value,mm=+document.getElementById("mm").value;var delta=Math.abs(omw-tmw),ppm=tmw>0?(delta/tmw)*1e6:0,mvar=lm>0?((mm-lm)/lm)*100:0;var pOk=pur>=98,mOk=delta<=1.0,wOk=Math.abs(mvar)<=10;var v=(pOk&&mOk&&wOk)?"PASS":((pOk&&mOk)?"REVIEW":"FAIL");document.getElementById("res").textContent="Verdict: "+v+"\nMW Delta: "+delta.toFixed(4)+" Da ("+ppm.toFixed(1)+" ppm)\nMass Variance: "+mvar.toFixed(2)+"%";}</script></body></html>';
  });
  context.subscriptions.push(cmd);
}
function deactivate() {}
module.exports = { activate, deactivate };
