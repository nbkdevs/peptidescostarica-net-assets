#!/usr/bin/env python3
import fcntl, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

BASE = Path("/workspace/softrank/peptides-bulk/peptidescostarica.net")
lock = open(BASE / "_build/publisher.lock", "a+")
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    sys.exit("Another publisher is already running")

src = (BASE / "_build/publish_all.py").read_text()
prefix = src.split("# Local step: clean build artifacts")[0]
# Keep helper functions, including push_github_repo, without rerunning earlier waves.
helpers = src[src.index('tok = os.environ["GITHUB_TOKEN"]'):src.index("# Wave 1:")]
end = src[:src.index("# Wave 5:")]
middle = end[end.index("# Wave 4:"):]
exec(prefix)
exec(helpers)
report = json.loads(REPORT_FILE.read_text())

# Never modify an existing repository belonging to another project.
import urllib.request
def push_new(r):
    name = r["name"]
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/nbkdevs/{name}", headers=headers))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return push_github_repo(r)
        report["github"][name] = {"ok": False, "url": f"https://github.com/nbkdevs/{name}", "out": str(e)}
        log(f"GitHub ERR checking {name}: {e.code}")
        save_report()
        return
    report["github"][name] = {"ok": False, "url": f"https://github.com/nbkdevs/{name}", "out": "Existing repository; skipped to avoid overwriting it"}
    log(f"GitHub skipped existing repository: {name}")
    save_report()

def wait_until(s, label):
    target = datetime.fromisoformat(s)
    log(f"Waiting until {s} PKT before {label}")
    while True:
        remaining = (target - datetime.now()).total_seconds()
        if remaining <= 0:
            break
        time.sleep(min(remaining, 30))

def publish_hf():
    try:
        from huggingface_hub import HfApi
        hf_dir = BASE / "coldchain-vial-monitor/space"
        p = hf_dir / "README.md"
        p.write_text(p.read_text().replace("colorTo: cyan", "colorTo: green"))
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

def gh_api(method, path, data=None):
    req = urllib.request.Request("https://api.github.com" + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers=headers, method=method)
    with urllib.request.urlopen(req) as resp:
        body = resp.read()
        return json.loads(body) if body else {}

log(f"Resumed locked publisher PID {os.getpid()}; ClawHub disabled")
wait_until("2026-12-31T16:51:30", "Wave 4")
middle = middle.replace("push_github_repo(REPOS[3])", "push_new(REPOS[3])")
# Recover failed Hugging Face upload during wave 4? Run before the middle content.
publish_hf()
try:
    exec(middle)
except Exception as e:
    log(f"Wave 4 error: {type(e).__name__}: {str(e)[:200]}")
    save_report()

last = datetime.now()
target5 = max(datetime.fromisoformat("2026-12-31T16:56:40"), last + __import__("datetime").timedelta(seconds=305))
wait_until(target5.isoformat(timespec="seconds"), "Wave 5")

# Tool E is now a static GitHub Pages documentation site. No ClawHub.
push_new(REPOS[4])
if report["github"].get(REPOS[4]["name"], {}).get("ok"):
    name = REPOS[4]["name"]
    try:
        gh_api("POST", f"/repos/nbkdevs/{name}/pages", {"source": {"branch": "main", "path": "/docs"}})
        report["cli"]["pages"] = {"ok": True, "url": f"https://nbkdevs.github.io/{name}/"}
        log("GitHub Pages enabled")
    except Exception as e:
        report["cli"]["pages"] = {"ok": False, "url": f"https://nbkdevs.github.io/{name}/", "out": str(e)[:200]}
        log(f"GitHub Pages ERR: {str(e)[:200]}")

# Publish Tool A under a distinct repository because the original name belongs to another project.
project = REPOS[0].copy()
# The local replacement repository is prepared before wave 5.
alt = BASE / "serial-dilution-aliquot-bench"
if alt.exists():
    last = datetime.now()
    wait_until((last + __import__("datetime").timedelta(seconds=305)).isoformat(timespec="seconds"), "replacement Tool A repository")
    project["name"] = "serial-dilution-aliquot-bench"
    push_new(project)
    if report["github"].get(project["name"], {}).get("ok"):
        time.sleep(5)
        rc, out = run(["go", "list", "-m", f"github.com/nbkdevs/{project['name']}@v1.0.0"], cwd="/tmp", extra_env={"GOPROXY": "https://proxy.golang.org"})
        report["cli"]["go"] = {"ok": rc == 0, "url": f"https://pkg.go.dev/github.com/nbkdevs/{project['name']}@v1.0.0", "out": out[-300:]}
        log(f"go proxy: ok={rc==0}")

report["finished_at"] = datetime.now().isoformat()
save_report()
log("ALL WAVES COMPLETE!")
