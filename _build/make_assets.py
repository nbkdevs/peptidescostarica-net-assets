#!/usr/bin/env python3
import os, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/workspace/softrank/peptides-bulk/peptidescostarica.net")
KITS = BASE / "browser-kits"
SHOTS = BASE / "screenshots"
KITS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

def load_font(size):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def load_reg(size):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_icon(path: Path, size: int, bg1, accent, label):
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (size, size), bg1)
    d = ImageDraw.Draw(img)
    pad = max(2, size // 12)
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=max(4, size // 5), fill=bg1, outline=accent, width=max(2, size // 24))
    cx, cy = size // 2, size // 2
    r = size // 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)
    if size >= 48:
        f = load_font(max(12, size // 4))
        bbox = d.textbbox((0, 0), label, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text((cx - tw // 2, cy - th // 2 - 2), label, fill=bg1, font=f)
    img.save(path)

def make_screen(path: Path, w: int, h: int, title: str, subtitle: str, rows: list, accent=(56, 189, 248), footer="For laboratory research use only. Not medical advice."):
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (w, h), (15, 23, 42))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, int(h * 0.16)], fill=(30, 41, 59))
    d.rectangle([0, int(h * 0.16), w, int(h * 0.16) + 4], fill=accent)
    f_title = load_font(max(24, w // 28))
    f_sub = load_reg(max(16, w // 52))
    f_k = load_reg(max(16, w // 54))
    f_v = load_font(max(20, w // 42))
    d.text((int(w * 0.05), int(h * 0.04)), title, fill=accent, font=f_title)
    d.text((int(w * 0.05), int(h * 0.10)), subtitle, fill=(203, 213, 225), font=f_sub)
    y = int(h * 0.22)
    card_h = max(68, int((h * 0.64) / max(1, len(rows))) - 14)
    for k, v in rows:
        d.rounded_rectangle([int(w * 0.05), y, int(w * 0.95), y + card_h], radius=14, fill=(30, 41, 59), outline=(51, 65, 85), width=2)
        d.text((int(w * 0.08), y + 12), k, fill=(148, 163, 184), font=f_k)
        d.text((int(w * 0.08), y + int(card_h * 0.45)), v, fill=(248, 250, 252), font=f_v)
        y += card_h + 14
    d.text((int(w * 0.05), h - int(h * 0.07)), footer, fill=(148, 163, 184), font=load_reg(max(14, w // 64)))
    img.save(path)

# Icons for Firefox ext (Tool B), Edge ext (Tool D), VS Code ext (Tool C)
for sz in [16, 48, 128]:
    make_icon(BASE / f"coldchain-vial-monitor/firefox-ext/icons/icon{sz}.png", sz, (15, 23, 42, 255), (56, 189, 248, 255), "CC")
    make_icon(BASE / f"lab-batch-cost-ledger/edge-ext/icons/icon{sz}.png", sz, (15, 23, 42, 255), (34, 197, 94, 255), "BL")
make_icon(BASE / "coa-purity-verifier/vscode-ext/icon.png", 128, (15, 23, 42, 255), (168, 85, 247, 255), "QC")

# Store graphics
make_icon(SHOTS / "edge-logo-300x300.png", 300, (15, 23, 42, 255), (34, 197, 94, 255), "BL")
make_screen(KITS / "edge-tile-440x280.png", 440, 280, "Lab Batch Cost", "Tiered Vial Ledger", [("5-9 Vials", "-15% Tier"), ("10+ Vials", "-20% Tier")], accent=(34, 197, 94))
make_screen(SHOTS / "edge-batch-ledger-1280x800.png", 1280, 800, "Lab Batch Cost & Tier Ledger", "Offline Multi-Vial Procurement & Unit Cost Calculator", [
    ("Order Profile", "10 vials x $80.00 list price (10.0 mg net mass per vial)"),
    ("Volume Tier Applied", "10+ vials -> -20% single-lot tier discount"),
    ("Net Batch Total", "$640.00  (Total Savings: $160.00)"),
    ("Unit Economics", "$64.00 per vial  |  $6.4000 per mg"),
], accent=(34, 197, 94))

make_screen(SHOTS / "firefox-coldchain-1280x800.png", 1280, 800, "Cold-Chain Lab Storage Monitor", "Offline 2-8 C & -20 C Temperature Log & Excursion Auditor", [
    ("Storage Band", "Refrigerated 2-8 C (reconstituted laboratory solution)"),
    ("Sampled Readings (2 h interval)", "4.1, 4.4, 5.0, 6.2, 7.8, 9.4, 8.9, 6.5, 4.8, 4.3 C"),
    ("Audit Status", "MINOR EXCURSION: 2 readings outside 2-8 C (4.0 h total)"),
    ("Mean / Peak / Guidance", "Mean 6.1 C  |  Peak 9.4 C  |  20 days conservative window"),
], accent=(56, 189, 248))

make_icon(SHOTS / "amazon-icon-512x512.png", 512, (15, 23, 42, 255), (56, 189, 248, 255), "CC")
make_icon(SHOTS / "amazon-icon-114x114.png", 114, (15, 23, 42, 255), (56, 189, 248, 255), "CC")
make_screen(SHOTS / "amazon-feature-1024x500.png", 1024, 500, "Cold-Chain Lab Storage Monitor", "2-8 C & -20 C Temperature Excursion Audit for Research Labs", [
    ("Offline & Zero Permissions", "Audit refrigerator and freezer vial logs locally on Android"),
    ("Instant Stability Window", "Flags minor and major thermal excursions with peak C & hours"),
], accent=(56, 189, 248))
make_screen(SHOTS / "amazon-phone-1-1080x1920.png", 1080, 1920, "Cold-Chain Monitor", "2-8 C & -20 C Lab Storage Log", [
    ("Selected Band", "Refrigerated 2-8 C"),
    ("Sampling Interval", "2.0 hours per reading"),
    ("Readings Logged", "10 points (4.1 C to 9.4 C)"),
    ("Excursion Status", "MINOR EXCURSION (4.0 h out of range)"),
    ("Stability Window", "20 days conservative guidance"),
], accent=(56, 189, 248))
make_screen(SHOTS / "amazon-phone-2-1080x1920.png", 1080, 1920, "Freezer Storage Audit", "-25 to -15 C Lyophilized Band", [
    ("Selected Band", "Freezer -25 to -15 C"),
    ("Sampling Interval", "4.0 hours per reading"),
    ("Readings Logged", "-20.4, -19.8, -21.1, -18.9, -20.0 C"),
    ("Excursion Status", "IN-SPEC: 0.0 h out of range"),
    ("Stability Window", "365 days nominal guidance"),
], accent=(56, 189, 248))

make_icon(SHOTS / "ph-vial-dilution-512x512.png", 512, (15, 23, 42, 255), (251, 191, 36, 255), "VD")
make_screen(SHOTS / "ph-vial-dilution-1280x800.png", 1280, 800, "Vial Dilution Bench", "Stock Concentration, Molarity, Serial Dilution & Aliquot Planner", [
    ("Reconstituted Stock", "10 mg vial in 2.0 mL solvent -> 5.0 mg/mL (5000 ug/mL)"),
    ("Molarity (MW 1419.5 Da)", "3.5224 mM  |  3522.367 uM"),
    ("Serial Dilution (10x, 3 steps)", "0.5 -> 0.05 -> 0.005 mg/mL (100 uL transfer + 900 uL diluent)"),
    ("Aliquot Split (200 uL tubes)", "9 aliquots x 1000 ug each (50 uL dead volume allowance)"),
], accent=(251, 191, 36))

# Package Firefox and Edge zips
def zip_dir(src: Path, out_zip: Path, exclude=()):
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file() and p.name not in exclude:
                z.write(p, p.relative_to(src))

zip_dir(BASE / "coldchain-vial-monitor/firefox-ext", KITS / "firefox-ext.zip", exclude=("test_engine.js",))
zip_dir(BASE / "lab-batch-cost-ledger/edge-ext", KITS / "edge-ext.zip", exclude=("test_engine.js",))
print("Icons, screenshots, firefox-ext.zip, and edge-ext.zip built successfully!")
