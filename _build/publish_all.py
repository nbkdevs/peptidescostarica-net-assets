#!/usr/bin/env python3
import json, os, re, shutil, subprocess, time, urllib.request, zipfile
from pathlib import Path
from datetime import datetime

BASE = Path("/workspace/softrank/peptides-bulk/peptidescostarica.net")
KITS = BASE / "browser-kits"
LOG = BASE / "_build/publish.log"
REPORT_FILE = BASE / "publish-report.json"

JAVA_HOME = "/home/box/sdk/jdk-17.0.21+9"
ENV = os.environ.copy()
ENV["JAVA_HOME"] = JAVA_HOME
ENV["DOCKERHUB_USER"] = "iamnazzal"
ENV["PATH"] = (
    f"{JAVA_HOME}/bin:/home/box/.local/bin:/home/box/mm/root/envs/tools/bin:"
    f"/workspace/tools/flutter/bin:/home/box/dart-sdk/bin:/home/box/.pub-cache/bin:"
    f"/home/box/.cargo/bin:/usr/local/bin:{ENV.get('PATH', '')}"
)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def run(cmd, cwd=None, timeout=180, inp=None, extra_env=None):
    e = ENV.copy()
    if extra_env:
        e.update(extra_env)
    p = subprocess.run(cmd, cwd=cwd, env=e, input=inp, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout or "") + ("\n" + p.stderr if p.stderr else "")
    out = re.sub(r"https://[^@\s]+@", "https://***@", out)
    return p.returncode, out.strip()

REPOS = [
    {"name": "vial-dilution-bench", "homepage": "https://peptidescostarica.net/", "desc": "Laboratory stock concentration, molarity, serial dilution, and aliquot calculator (Go, Node.js, Python).", "tag": "v1.0.0"},
    {"name": "coldchain-vial-monitor", "homepage": "https://peptidescostarica.net/", "desc": "Offline 2-8 C and -20 C laboratory cold-chain temperature log auditor and excursion checker (Flutter, Firefox, Web)."},
    {"name": "coa-purity-verifier", "homepage": "https://peptidescostarica.net/lab-tests-coa-results/", "desc": "Laboratory Certificate of Analysis (COA) HPLC purity, MS molecular weight, and net-mass variance verifier (Rust, Dart, VS Code)."},
    {"name": "lab-batch-cost-ledger", "homepage": "https://peptidescostarica.net/bulk-discounts/", "desc": "Laboratory multi-vial tiered budget, cost-per-mg, and single-lot procurement calculator (PHP, Ruby, Docker, Edge).", "tag": "v1.0.0"},
    {"name": "amino-buffer-prep-skill", "homepage": "https://peptidescostarica.net/", "desc": "Agent SKILL.md checklist for lyophilized laboratory sample handling, buffer stock verification, and cold-chain logs."},
]

report = {"started_at": datetime.now().isoformat(), "github": {}, "cli": {}}

def save_report():
    REPORT_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

# Local step: clean build artifacts, init git repos, commit, build SourceForge zip
for r in REPOS:
    rdir = BASE / r["name"]
    for d in ["packages/crates/target", "packages/pypi/dist", "packages/pypi/build", "packages/pub/.dart_tool", "app/build", "app/.dart_tool", "app/android/.gradle"]:
        p = rdir / d
        if p.exists():
            shutil.rmtree(p)
    if not (rdir / ".git").exists():
        run(["git", "init", "-b", "main"], cwd=rdir)
    run(["git", "add", "-A"], cwd=rdir)
    run(["git", "-c", "user.name=NBK Devs", "-c", "user.email=nbkdevs@gmail.com", "commit", "-m", f"Initial release of {r['name']} v1.0.0"], cwd=rdir)

d_dir = BASE / "lab-batch-cost-ledger"
sf_zip = KITS / "lab-batch-cost-ledger-1.0.0.zip"
sf_readme = (KITS / "README-sourceforge.md").read_text(encoding="utf-8")
_, ls_files = run(["git", "ls-files"], cwd=d_dir)
with zipfile.ZipFile(sf_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in ls_files.splitlines():
        rel = rel.strip()
        if not rel:
            continue
        if rel == "README.md":
            z.writestr("lab-batch-cost-ledger-1.0.0/README.md", sf_readme)
        else:
            z.write(d_dir / rel, f"lab-batch-cost-ledger-1.0.0/{rel}")
log(f"Local git repos committed and SourceForge zip created: {sf_zip}")

# Honor 25-minute START OFFSET (1500 seconds)
offset_sec = int(os.environ.get("START_OFFSET_SEC", "1500"))
log(f"Waiting START OFFSET of {offset_sec}s (25 minutes) before publishing...")
save_report()
time.sleep(offset_sec)
log("START OFFSET complete. Beginning paced publishing...")

tok = os.environ["GITHUB_TOKEN"]
headers = {"Authorization": f"token {tok}", "Accept": "application/vnd.github+json", "Content-Type": "application/json", "User-Agent": "nbkdevs-publisher"}

def push_github_repo(r):
    name = r["name"]
    rdir = BASE / name
    try:
        exists = False
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/nbkdevs/{name}", headers=headers))
            exists = True
        except urllib.error.HTTPError:
            pass
        payload = json.dumps({"name": name, "description": r["desc"], "homepage": r["homepage"], "private": False, "has_issues": True}).encode()
        if exists:
            req = urllib.request.Request(f"https://api.github.com/repos/nbkdevs/{name}", data=payload, headers=headers, method="PATCH")
        else:
            req = urllib.request.Request("https://api.github.com/user/repos", data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req) as resp:
            code = resp.status
        run(["git", "remote", "remove", "origin"], cwd=rdir)
        run(["git", "remote", "add", "origin", f"https://github.com/nbkdevs/{name}.git"], cwd=rdir)
        rc, out = run(["git", "push", f"https://nbkdevs:{tok}@github.com/nbkdevs/{name}.git", "main", "-q"], cwd=rdir)
        if rc != 0:
            raise RuntimeError(out[-300:])
        if r.get("tag"):
            run(["git", "tag", "-f", r["tag"]], cwd=rdir)
            run(["git", "push", f"https://nbkdevs:{tok}@github.com/nbkdevs/{name}.git", f"refs/tags/{r['tag']}", "-q"], cwd=rdir)
        report["github"][name] = {"ok": True, "http": code, "url": f"https://github.com/nbkdevs/{name}"}
        log(f"GitHub OK: {name}")
    except Exception as e:
        report["github"][name] = {"ok": False, "url": f"https://github.com/nbkdevs/{name}", "out": str(e)[:300]}
        log(f"GitHub ERR: {name} -> {str(e)[:200]}")
    save_report()

# Wave 1: Tool A (GitHub + npm + PyPI + Go proxy)
push_github_repo(REPOS[0])

rc, out = run(["npm", "publish", "--access", "public", f"--//registry.npmjs.org/:_authToken={os.environ['NPM_TOKEN']}"], cwd=BASE / "vial-dilution-bench/packages/npm")
report["cli"]["npm"] = {"ok": rc == 0, "url": "https://www.npmjs.com/package/vial-dilution-bench", "out": out[-300:]}
log(f"npm: ok={rc==0}")

pydir = BASE / "vial-dilution-bench/packages/pypi"
if (pydir / "dist").exists():
    shutil.rmtree(pydir / "dist")
rc_b, out_b = run(["python3", "-m", "build"], cwd=pydir)
if rc_b == 0:
    files = [str(p) for p in (pydir / "dist").glob("*")]
    rc, out = run(["twine", "upload", "-u", "__token__", "-p", os.environ["PYPI_TOKEN"], "--non-interactive", *files], cwd=pydir)
else:
    rc, out = rc_b, out_b
report["cli"]["pypi"] = {"ok": rc == 0, "url": "https://pypi.org/project/vial-dilution-bench/", "out": out[-300:]}
log(f"pypi: ok={rc==0}")

# Warm pkg.go.dev via proxy.golang.org
rc, out = run(["go", "list", "-m", "github.com/nbkdevs/vial-dilution-bench@v1.0.0"], cwd="/tmp", extra_env={"GOPROXY": "https://proxy.golang.org"})
report["cli"]["go"] = {"ok": rc == 0, "url": "https://pkg.go.dev/github.com/nbkdevs/vial-dilution-bench@v1.0.0", "out": out[-300:]}
log(f"go proxy: ok={rc==0}")
save_report()

# Space >= 5 min before next GitHub repo
log("Sleeping 305s before Wave 2 (GitHub spacing >=5 min)...")
time.sleep(305)

# Wave 2: Tool B (GitHub + Hugging Face Space)
push_github_repo(REPOS[1])
try:
    from huggingface_hub import HfApi
    hf_dir = BASE / "coldchain-vial-monitor/space"
    api = HfApi(token=os.environ["HF_TOKEN"])
    repo_id = "iamnazzal/coldchain-vial-monitor"
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="static", exist_ok=True, private=False)
    api.upload_folder(folder_path=str(hf_dir), repo_id=repo_id, repo_type="space", commit_message="Initial release of coldchain-vial-monitor")
    report["cli"]["hf"] = {"ok": True, "url": f"https://huggingface.co/spaces/{repo_id}"}
    log("HF Space OK")
except Exception as e:
    report["cli"]["hf"] = {"ok": False, "url": "https://huggingface.co/spaces/iamnazzal/coldchain-vial-monitor", "out": str(e)[-300:]}
    log(f"HF Space ERR: {str(e)[:200]}")
save_report()

log("Sleeping 305s before Wave 3...")
time.sleep(305)

# Wave 3: Tool C (GitHub + crates.io + pub.dev)
push_github_repo(REPOS[2])
rc, out = run(["cargo", "publish", "--token", os.environ["CARGO_REGISTRY_TOKEN"], "--allow-dirty"], cwd=BASE / "coa-purity-verifier/packages/crates")
report["cli"]["crates"] = {"ok": rc == 0, "url": "https://crates.io/crates/coa_purity_verifier", "out": out[-300:]}
log(f"crates.io: ok={rc==0}")

rc, out = run(["dart", "pub", "publish", "--force"], cwd=BASE / "coa-purity-verifier/packages/pub")
report["cli"]["pub"] = {"ok": rc == 0, "url": "https://pub.dev/packages/coa_purity_verifier", "out": out[-300:]}
log(f"pub.dev: ok={rc==0}")
save_report()

log("Sleeping 305s before Wave 4...")
time.sleep(305)

# Wave 4: Tool D (GitHub + RubyGems + Docker Hub)
push_github_repo(REPOS[3])
gdir = BASE / "lab-batch-cost-ledger/packages/rubygems"
for old in gdir.glob("*.gem"):
    old.unlink()
rc_b, out_b = run(["gem", "build", "lab_batch_cost_ledger.gemspec"], cwd=gdir)
if rc_b == 0:
    gem_file = str(next(gdir.glob("*.gem")))
    rc, out = run(["gem", "push", gem_file], cwd=gdir, timeout=60, inp="\n")
    Path(gem_file).unlink(missing_ok=True)
else:
    rc, out = rc_b, out_b
report["cli"]["rubygems"] = {"ok": rc == 0, "url": "https://rubygems.org/gems/lab_batch_cost_ledger", "out": out[-300:]}
log(f"rubygems: ok={rc==0}")

ddir = BASE / "lab-batch-cost-ledger/packages/docker"
oci_cmd = [
    "/workspace/softrank/tools/ocipush/ocipush",
    "-base", "node:22-alpine",
    "-dir", str(ddir),
    "-dest", "iamnazzal/lab-batch-cost-ledger",
    "-tags", "1.0.0,latest",
    "-cmd", "node /app/server.js",
    "-port", "8080",
    "-env", "NODE_ENV=production;PORT=8080",
    "-labels", "org.opencontainers.image.title=lab-batch-cost-ledger;org.opencontainers.image.source=https://github.com/nbkdevs/lab-batch-cost-ledger;org.opencontainers.image.url=https://peptidescostarica.net/bulk-discounts/;org.opencontainers.image.licenses=MIT",
]
rc, out = run(oci_cmd, cwd=BASE, timeout=180)
readme_http = None
if rc == 0:
    try:
        readme_txt = (ddir / "README.md").read_text(encoding="utf-8")
        lreq = urllib.request.Request(
            "https://hub.docker.com/v2/users/login/",
            data=json.dumps({"username": "iamnazzal", "password": os.environ["DOCKERHUB_TOKEN"]}).encode(),
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(lreq) as resp:
            jwt = json.loads(resp.read().decode())["token"]
        preq = urllib.request.Request(
            "https://hub.docker.com/v2/repositories/iamnazzal/lab-batch-cost-ledger/",
            data=json.dumps({"description": "Laboratory multi-vial batch procurement and tiered cost-per-mg calculator", "full_description": readme_txt}).encode(),
            headers={"Content-Type": "application/json", "Authorization": f"JWT {jwt}"}, method="PATCH"
        )
        with urllib.request.urlopen(preq) as resp:
            readme_http = resp.status
    except Exception as e:
        readme_http = f"ERR:{e}"
report["cli"]["docker"] = {"ok": rc == 0, "url": "https://hub.docker.com/r/iamnazzal/lab-batch-cost-ledger", "readme_http": readme_http, "out": out[-300:]}
log(f"docker: ok={rc==0} readme_http={readme_http}")
save_report()

log("Sleeping 305s before Wave 5...")
time.sleep(305)

# Wave 5: Tool E (GitHub + ClawHub)
push_github_repo(REPOS[4])
rc, out = run([
    "/home/box/.local/bin/clawhub", "publish", str(BASE / "amino-buffer-prep-skill"),
    "--slug", "amino-buffer-prep-skill", "--name", "Amino & Buffer Lab Prep Skill",
    "--owner", "nbkdevs", "--version", "1.0.0", "--changelog", "Initial release", "--tags", "latest"
], cwd=BASE)
report["cli"]["clawhub"] = {"ok": rc == 0, "url": "https://clawhub.ai/nbkdevs/skills/amino-buffer-prep-skill", "out": out[-300:]}
log(f"clawhub: ok={rc==0}")

report["finished_at"] = datetime.now().isoformat()
save_report()
log("ALL WAVES COMPLETE!")
