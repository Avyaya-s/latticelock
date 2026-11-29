#!/usr/bin/env python3
"""Build the monochrome, two-page submission brief (requires reportlab).

Run from any folder: python docs/brief/build_brief.py
The HTML companion carries the same content for easy editing and review.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUTPUT = ROOT / "output" / "pdf" / "yugaantar-two-page-brief.pdf"
VIDEO = "https://youtu.be/TWbXa_CcRn4"
REPO = "https://github.com/MadhurSikarwar/latticelock"
COMMIT = subprocess.check_output(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
).strip()
DATE = "27 Nov 2026"
TEAM = "Sleep Deprived"
MEMBERS = "Madhur Rishi Sikarwar, Mayur M Deekshith, Bhavya Chawat, Avyaya S Yekkar"

USP = (
    "A lost device should lose access everywhere, while other owners keep working. "
    "Our protected-file service combines post-quantum device signatures, bounded revocation "
    "and verifiable decision logs. Every decision carries its rule; operators can explain "
    "denials and verify history against an external pin. Nodes with stale revocation data "
    "deny access, and a transparent rules-based detector links verified events to evidence-backed alerts."
)

IMPLEMENTATION = [
    "<b>Adapter.</b> Five JSON operations: <b>setup, read, revoke, audit, protected_read</b>. "
    "A new process validates each request and applies owner, disabled and revoked rules. "
    "It authorizes the supplied actor; it does not authenticate the caller.",
    "<b>Post-quantum primitives.</b> Python 3.12, <b>pqcrypto 0.4.0</b>: ML-KEM-768 "
    "encapsulates a secret for the protected_read HMAC-SHA256 proof over challenge + body; "
    "ML-DSA-65 signs device requests, revocation lists and audit checkpoints. SHA-256 "
    "chains log entries. Keys are generated at runtime, outside the repository.",
    "<b>State and recovery.</b> Locked, atomic, HMAC-tagged state; journalled rotation "
    "(PREPARED / COMMITTED), cutoff C &gt; now + T + s, no grace period; authenticated "
    "backups. Authority restore re-applies later revocations and key versions from its vault ledger.",
    "<b>Operator tools.</b> Verify-log, pinned heads, explain, storage status and a "
    "fixed-rule detector over verified logs. The React / TypeScript console connects "
    "to the real backend through a local bridge; imported snapshots remain unverified claims.",
]

EVIDENCE = [
    ("Test suite", "Linux: <b>985 passed, 0 skipped</b>, 64 subtests. Windows: 965 passed, 20 POSIX skips."),
    ("Security / E2E", "<b>251 attack checks</b> and <b>16 end-to-end checks</b>, all pass; Linux and Windows CI green."),
    ("Contract / demo", "Official validator exits 0; judging-worker simulator and one-command demo pass."),
    ("Earlier measures", "<b>1,000 SIGKILLs</b>, 0 failures; Linux p50 <b>55-64 ms</b>. Neither rerun at this revision."),
    ("Revocation", "4 nodes, 20 runs: <b>62 s bound</b> held, 0 violations. Simulated time."),
    ("Detector", "22/22 practice; 12,060 held-out events: <b>99.7%</b> labels correct, binary <b>F1 0.971</b>."),
    ("Alert quality", "Median <b>0.239 s</b> on the event timeline; 0 false alerts / 1,000 benign events (11,314 benign)."),
]

ASSETS = (
    "File bodies: confidentiality against callers (plaintext on disk). Owners, grants and "
    "revocations: integrity and persistence. Device, signing and state keys: secrecy. "
    "Audit history: tamper evidence. Legitimate owners: service availability."
)
ADVERSARIES = (
    "Arbitrary JSON callers claiming any actor; holders of stolen devices and keys; "
    "couriers that delay, drop, replay or alter traffic; hostile identifiers / log injectors; "
    "and local attackers able to read or write state directories."
)

BOUNDARIES = [
    ("Caller -> adapter", "Strict input validation and owner / disabled / revoked policy. Actor identity is claimed, not proven; setup and revoke have no caller credential."),
    ("Device -> node", "ML-DSA signature, node binding, owner = actor, active key version, time window and single-use nonce, then authorization policy."),
    ("Authority -> node", "Signed, numbered revocation lists reject forged / older versions. A list exactly T old is stale; the node then denies all access."),
    ("Process -> disk", "HMAC-tagged state, locking, atomic writes and signed hash chains. Keys share the storage trust boundary."),
    ("Operator -> external pin", "Keep the trusted public key and pinned head outside the state folder to expose rewrites / rollback up to that pin."),
]

DEFENSES = [
    "<b>Unauthorized access.</b> Deny by default with uniform read denials; strict JSON "
    "validation returns generic errors without tracebacks. Revocations persist before "
    "acknowledgement; other owners remain unaffected.",
    "<b>Stolen devices and replay.</b> Nodes reject forged, replayed and misdirected "
    "requests and lists. Every honest node enforces revocation by <b>r + T + s</b>; "
    "r is the revocation time, T = 60 s and clock skew s = 2 s. Rotation rejects old keys after cutoff.",
    "<b>Tampering and rollback.</b> Hash chains, signatures and external pins expose "
    "edits, deletion, reordering and pinned truncation, identifying the first bad entry. "
    "Detected damaged / shortened logs and state-only rollback fail closed and raise "
    "alerts in a second signed log; hostile text cannot forge entries.",
    "<b>Crashes and failed logging.</b> Rotation and restore recover at each step. "
    "Revocations, removed grants and accepted lists still take effect when logging fails; "
    "entries are queued atomically, flushed exactly once later and reported as degraded logging.",
    "<b>Explainable detection.</b> Verify source logs first; do not attribute unverified "
    "signatures, replayed or forwarded requests to the named actor. Detect unapproved "
    "privilege changes, their use and movement across services; cite rule and event IDs.",
    "<b>Recovery / key limits.</b> Restores lose newer enrolments and grants and need "
    "a current vault ledger. revoke_key stops device signing only; authority revoke_device "
    "or rotation is needed for node-wide refusal. No per-version revocation list.",
]

LIMITS = [
    "<b>Largest risk: caller identity.</b> The adapter and authority operator are "
    "unauthenticated; anyone reaching them can claim an actor, revoke or reset setup. "
    "The web bridge is loopback-only and provides no authentication.",
    "<b>Storage compromise.</b> File bodies and backups are unencrypted; backups contain "
    "private keys. Directory writers can replace keys and rebuild history. Whole-directory "
    "rollback is invisible locally; only external pins protect pinned history. Some tail "
    "truncation after the latest checkpoint / pin can go unnoticed. Old node state can re-enable replay within its time window.",
    "<b>Capacity and verification.</b> Logs grow without limit (about 7-14 KB / node request; "
    "5-25 KB / hostile 4 KiB read). New-name revocations exhaust state around 700,000 "
    "entries at 72 bytes each. Full-chain checks: every write to 256 KiB, every 16th to "
    "8 MiB, newest entries above that; schedule verify-log with external pins. The "
    "10,000-ID index raises cold-read latency (WSL2 median about 80 to 250 ms).",
    "<b>Protocol scope.</b> No transport encryption; protected_read accepts reused "
    "challenges. Goal 9 is demo-only: ML-KEM + HKDF + ChaCha20-Poly1305 "
    "(cryptography 50.0.2), signed headers, recipient checks and restart-safe replay "
    "counters. Goals 10-12: no forward secrecy, delivery guarantee or session resumption.",
    "<b>Detector / runtime limits.</b> Fixed rules, synthetic-only evaluation; actor + "
    "session grouping and 60 s steps can miss changed-session or slow movement. "
    "Approval expiry is detector-only; node grants need ungrant. Unknown roles alert. "
    "Alert time is reconstructed, not measured emission. Compiled-library side channels "
    "are unassessed; Python secrets cannot be reliably erased.",
]

ASSUMPTIONS = (
    "Trust the caller's actor at the adapter boundary, uncompromised authority / nodes, "
    "clocks within 2 s, correct pqcrypto and an external trusted pin. POSIX state folders "
    "use 0700 and a private subfolder in shared temp; Windows inherits parent ACLs, so use "
    "a private user folder. Detector: known clock offsets up to +/-5 s, delivery delays "
    "up to 60 s; uncertain order is flagged. Local checks are not the organizers' sandbox."
)


def register_fonts() -> None:
    candidates = [
        (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", "arial.ttf", "arialbd.ttf", "georgia.ttf", "consola.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu"), "DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSerif.ttf", "DejaVuSansMono.ttf"),
    ]
    for folder, normal, bold, display, mono in candidates:
        if all((folder / name).is_file() for name in (normal, bold, display, mono)):
            for alias, name in zip(("Body", "BodyBold", "Display", "Code"), (normal, bold, display, mono)):
                pdfmetrics.registerFont(TTFont(alias, str(folder / name)))
            pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold", italic="Body", boldItalic="BodyBold")
            return
    raise RuntimeError("Install Arial/Georgia/Consolas or DejaVu fonts to build this brief.")


class Brief:
    def __init__(self, path: Path):
        self.width, self.height = A4
        self.margin = 39
        self.content = self.width - 2 * self.margin
        self.c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1, invariant=1)
        self.c.setTitle("Trust, but verify | Sleep Deprived | Two-page brief")
        self.c.setAuthor(TEAM + ": " + MEMBERS)
        self.c.setSubject("Yugaantar DevForge Track 4: architecture, evidence, demo and threat model")
        self.c.setFillGray(0)
        self.c.setStrokeGray(0)
        self.metrics = []
        self.page = 0

    def para(self, text, x, y, width, size=9.1, leading=11.7, after=5, font="Body"):
        style = ParagraphStyle(
            "brief", fontName=font, fontSize=size, leading=leading,
            textColor=colors.black, alignment=TA_LEFT, borderPadding=0,
            allowWidows=0, allowOrphans=0,
        )
        p = Paragraph(text, style)
        _, height = p.wrap(width, 2000)
        p.drawOn(self.c, x, y - height)
        self.metrics.append({"page": self.page, "top": round(y, 2), "bottom": round(y-height, 2), "text": re.sub("<[^>]+>", "", text)[:70]})
        if y - height < 52:
            raise ValueError(f"Page {self.page} overflows: {text[:60]} (bottom={y-height:.1f})")
        return y - height - after

    def label(self, text, x, y, width):
        self.c.setLineWidth(0.55)
        self.c.line(x, y-14, x+width, y-14)
        self.para(text.upper(), x, y, width, size=8.1, leading=10, after=0, font="BodyBold")
        return y-23

    def start(self, number, title, subtitle):
        self.page = number
        c = self.c
        c.setFillGray(0)
        c.setStrokeGray(0)
        c.setLineWidth(1.2)
        c.line(self.margin, self.height-31, self.width-self.margin, self.height-31)
        y = self.height-43
        self.para("YUGAANTAR DEVFORGE  /  TRACK 4", self.margin, y, self.content, size=8, leading=10, after=0, font="BodyBold")
        c.setFont("Body", 8)
        c.drawRightString(self.width-self.margin, y-8, DATE)
        y -= 24
        y = self.para(title, self.margin, y, self.content, size=27 if number == 1 else 25, leading=31, after=4, font="Display")
        return self.para(subtitle, self.margin, y, self.content, size=10.2, leading=13, after=12)

    def footer(self):
        c = self.c
        c.setLineWidth(0.5)
        c.line(self.margin, 37, self.width-self.margin, 37)
        c.setFont("Body", 7.3)
        c.drawString(self.margin, 24, f"SLEEP DEPRIVED  |  TRUST, BUT VERIFY  |  {COMMIT[:7]}")
        c.drawRightString(self.width-self.margin, 24, f"{self.page} / 2")
        c.showPage()

    def table(self, rows, x, y, widths, size=8.5, leading=10.5, pad=4):
        style = ParagraphStyle("cell", fontName="Body", fontSize=size, leading=leading, textColor=colors.black)
        data = [[Paragraph(f"<b>{left}</b>", style), Paragraph(right, style)] for left, right in rows]
        t = Table(data, colWidths=widths, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING", (0,0), (0,-1), 0),
            ("LEFTPADDING", (1,0), (1,-1), 7),
            ("RIGHTPADDING", (0,0), (-1,-1), 3),
            ("TOPPADDING", (0,0), (-1,-1), pad),
            ("BOTTOMPADDING", (0,0), (-1,-1), pad),
            ("LINEBELOW", (0,0), (-1,-1), 0.3, colors.black),
        ]))
        _, height = t.wrap(sum(widths), 2000)
        t.drawOn(self.c, x, y-height)
        self.metrics.append({"page": self.page, "table_bottom": round(y-height,2)})
        if y-height < 52:
            raise ValueError(f"Table overflows page {self.page}: {y-height}")
        return y-height-7

    def diagram(self, y):
        c, x, width = self.c, self.margin, self.content
        box_w, box_h = 144, 30
        gap = (width-3*box_w)/2
        positions = [x, x+box_w+gap, x+2*(box_w+gap)]
        def box(text, at, top):
            c.setLineWidth(0.6)
            c.rect(at, top-box_h, box_w, box_h)
            self.para(text, at+7, top-5, box_w-14, size=8, leading=10, after=0)
        def arrow(a, b, top):
            mid = top-box_h/2
            c.line(a, mid, b, mid)
            c.line(b-4, mid+2.5, b, mid)
            c.line(b-4, mid-2.5, b, mid)
        box("<b>Caller JSON</b><br/>claimed actor", positions[0], y)
        box("<b>Adapter / policy</b><br/>five operations", positions[1], y)
        box("<b>Atomic state + audit</b><br/>HMAC / chain / checkpoints", positions[2], y)
        arrow(positions[0]+box_w,positions[1],y)
        arrow(positions[1]+box_w,positions[2],y)
        y -= 37
        box("<b>Device signature</b><br/>owner / nonce / node binding", positions[0], y)
        box("<b>Nodes A / B / C</b><br/>deny if revocation list stale", positions[1], y)
        box("<b>Authority</b><br/>signed lists via courier", positions[2], y)
        arrow(positions[0]+box_w,positions[1],y)
        mid = y-box_h/2
        c.line(positions[2],mid,positions[1]+box_w,mid)
        c.line(positions[1]+box_w+4,mid+2.5,positions[1]+box_w,mid)
        c.line(positions[1]+box_w+4,mid-2.5,positions[1]+box_w,mid)
        return y-box_h-9

    def build(self):
        x, width = self.margin, self.content
        gutter = 18
        col = (width-gutter)/2
        right = x+col+gutter
        y = self.start(1, "Trust, but verify", "Post-quantum protected files with verifiable decisions")
        y = self.para(f"<b>TEAM {TEAM.upper()}</b>  |  {MEMBERS}", x, y, width, size=8.7, leading=11.2, after=5)
        y = self.para(f'<b>Repository</b> <link href="{REPO}" color="black">{REPO}</link><br/><b>Verified code revision</b> {COMMIT}', x, y, width, size=8, leading=10.4, after=9)
        y = self.label("01  Unique selling proposition", x, y, width)
        y = self.para(USP, x, y, width, size=9.4, leading=12.1, after=9)
        y = self.label("02  Architecture and implementation", x, y, width)
        y = self.diagram(y)
        left_y = y
        for item in IMPLEMENTATION:
            left_y = self.para(item, x, left_y, col, size=8.9, leading=11.25, after=6)
        right_y = self.label("03  Recorded results", right, y, col)
        right_y = self.para("Recorded 27 Nov 2026: Linux / WSL2 (Python 3.12.3) and Windows, pqcrypto 0.4.0. Synthetic data; not the organizers' sandbox.", right, right_y, col, size=8.3, leading=10.5, after=3)
        right_y = self.table(EVIDENCE, right, right_y, [65,col-65], size=8.2, leading=10.1, pad=3.3)
        y = min(left_y,right_y)-5
        y = self.label("04  Fallback demo video", x, y, width)
        y = self.para(f'<link href="{VIDEO}" color="black"><u><b>{VIDEO}</b></u></link>  |  <b>4 min 36 s</b>  |  Link checked without sign-in: {DATE}', x, y, width, size=9.2, leading=12, after=5)
        y = self.para("Demo flow: owner read and protected-read proof; lost-device revocation and explained denial; peer access preserved; signed node requests, rotation and stale-node lockout; detector alerts and pinned-log tamper detection.", x, y, width, size=8.9, leading=11.2, after=9)
        y = self.label("05  Reproduce and inspect", x, y, width)
        y = self.para("Install: Python 3.12; pip install -r requirements.txt -r requirements-dev.txt<br/>Demo: python demo/run_demo.py<br/>Validate: python ../Track-4-Toolkit/validate.py --entry ./track4_service.py<br/>Checks: python scripts/check_all.py --toolkit ../Track-4-Toolkit", x, y, width, size=7.7, leading=10, after=4, font="Code")
        y = self.para("Toolkit is a sibling checkout. Optional messaging: requirements-demo.txt. Console: build frontend, run python tools/bridge.py, open 127.0.0.1:8765/#/console. Further evidence and commands: repository README.", x, y, width, size=8, leading=10, after=0)
        self.footer()

        y = self.start(2, "One-page threat model", "Assets, adversaries, trust boundaries, defenses and remaining risks")
        a = self.label("01  Assets", x, y, col)
        a = self.para(ASSETS, x, a, col, size=8.9, leading=11.2, after=6)
        b = self.label("02  Adversaries", right, y, col)
        b = self.para(ADVERSARIES, right, b, col, size=8.9, leading=11.2, after=6)
        y = min(a,b)-4
        y = self.label("03  Trust boundaries", x, y, width)
        y = self.table(BOUNDARIES, x, y, [114,width-114], size=8.5, leading=10.3, pad=3.3)
        a = self.label("04  Defenses, recovery and evidence", x, y, col)
        b = self.label("05  Exclusions and remaining risks", right, y, col)
        for item in DEFENSES:
            a = self.para(item, x, a, col, size=8.7, leading=10.8, after=5)
        for item in LIMITS:
            b = self.para(item, right, b, col, size=8.45, leading=10.3, after=4.5)
        y = min(a,b)-3
        y = self.label("06  Assumptions and deployment", x, y, width)
        y = self.para(ASSUMPTIONS, x, y, width, size=8.5, leading=10.6, after=0)
        self.footer()
        self.c.save()
        return self.metrics


def write_html() -> None:
    """Keep the repository's editable HTML brief in sync with the generated PDF."""
    def paragraphs(items):
        return "\n".join(f"<p>{item}</p>" for item in items)
    def table(rows):
        return '<table>' + ''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a,b in rows) + '</table>'
    def section(title, content):
        return f"<h2>{title}</h2>\n{content}"
    source = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Trust, but verify | Sleep Deprived</title>
<style>
@page {{ size: A4; margin: 13.76mm; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; color: black; background: white; font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.28; }}
a {{ color: black; }}
header {{ border-top: 1.2pt solid black; padding-top: 4mm; font-size: 8pt; font-weight: bold; }}
h1 {{ font-family: Georgia, serif; font-weight: normal; font-size: 27pt; line-height: 1.1; margin: 4mm 0 1mm; }}
.subtitle {{ font-size: 10.2pt; margin: 0 0 3mm; }}
h2 {{ font-size: 8.1pt; text-transform: uppercase; border-bottom: .55pt solid black; padding-bottom: 1.3mm; margin: 2.5mm 0 1.5mm; }}
p {{ margin: 0 0 1.5mm; }}
.columns {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6.35mm; align-items: start; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; line-height: 1.23; }}
th, td {{ text-align: left; vertical-align: top; border-bottom: .3pt solid black; padding: 1.2mm 1mm 1.2mm 0; }}
th {{ width: 25%; }}
td {{ padding-left: 2mm; }}
.diagram {{ display: grid; grid-template-columns: 1fr 8mm 1fr 8mm 1fr; gap: 2mm 0; margin-bottom: 3mm; }}
.diagram .node {{ border: .6pt solid black; padding: 1.5mm 2mm; font-size: 8pt; }}
.arrow {{ align-self: center; text-align: center; }}
.page {{ break-after: page; }} .page:last-child {{ break-after: auto; }}
footer {{ border-top: .5pt solid black; margin-top: 3mm; padding-top: 2mm; font-size: 7.3pt; display: flex; justify-content: space-between; }}
pre {{ font-family: Consolas, monospace; font-size: 7.7pt; line-height: 1.28; margin: 0 0 1.5mm; white-space: pre-wrap; }}
.risks {{ font-size: 8.1pt; line-height: 1.22; }}
@media screen {{ body {{ max-width: 210mm; margin: 8mm auto; }} .page {{ padding: 10mm; border: 1px solid black; margin-bottom: 6mm; }} }}
</style></head><body>
<section class="page"><header>YUGAANTAR DEVFORGE / TRACK 4 <span style="float:right">{DATE}</span></header>
<h1>Trust, but verify</h1><p class="subtitle">Post-quantum protected files with verifiable decisions</p>
<p><b>TEAM {TEAM.upper()}</b> | {MEMBERS}</p>
<p><b>Repository</b> <a href="{REPO}">{REPO}</a><br><b>Source revision</b> {COMMIT} (main)</p>
{section('01 Unique selling proposition', paragraphs([USP]))}
<h2>02 Architecture and implementation</h2>
<div class="diagram">
<div class="node"><b>Caller JSON</b><br>claimed actor</div><div class="arrow">&rarr;</div><div class="node"><b>Adapter / policy</b><br>five operations</div><div class="arrow">&rarr;</div><div class="node"><b>Atomic state + audit</b><br>HMAC / chain / checkpoints</div>
<div class="node"><b>Device signature</b><br>owner / nonce / node binding</div><div class="arrow">&rarr;</div><div class="node"><b>Nodes A / B / C</b><br>deny if revocation list stale</div><div class="arrow">&larr;</div><div class="node"><b>Authority</b><br>signed lists via courier</div>
</div>
<div class="columns"><div>{paragraphs(IMPLEMENTATION)}</div><div>
{section('03 Recorded results', '<p>Reported 27 Nov 2026: local Linux / Docker, Python 3.12.16, pqcrypto 0.4.0, no network. Synthetic data; not the organizers\' sandbox.</p>' + table(EVIDENCE))}
</div></div>
{section('04 Fallback demo video', f'<p><b><a href="{VIDEO}">{VIDEO}</a> | 4 min 36 s</b> | Link checked without sign-in: {DATE}</p><p>Demo flow: owner read and protected-read proof; lost-device revocation and explained denial; peer access preserved; signed node requests, rotation and stale-node lockout; detector alerts and pinned-log tamper detection.</p>')}
<h2>05 Reproduce and inspect</h2>
<pre>Install: Python 3.12; pip install -r requirements.txt -r requirements-dev.txt
Demo: python demo/run_demo.py
Validate: python ../Track-4-Toolkit/validate.py --entry ./track4_service.py
Checks: python scripts/check_all.py --toolkit ../Track-4-Toolkit</pre>
<p>Toolkit is a sibling checkout. Optional messaging: requirements-demo.txt. Console: build frontend, run python tools/bridge.py, open 127.0.0.1:8765/#/console. Further evidence and commands: repository README.</p>
<footer><span>SLEEP DEPRIVED | TRUST, BUT VERIFY | {COMMIT[:7]}</span><span>1 / 2</span></footer></section>
<section class="page"><header>YUGAANTAR DEVFORGE / TRACK 4 <span style="float:right">{DATE}</span></header>
<h1>One-page threat model</h1><p class="subtitle">Assets, adversaries, trust boundaries, defenses and remaining risks</p>
<div class="columns"><div>{section('01 Assets', paragraphs([ASSETS]))}</div><div>{section('02 Adversaries', paragraphs([ADVERSARIES]))}</div></div>
{section('03 Trust boundaries', table(BOUNDARIES))}
<div class="columns"><div>{section('04 Defenses, recovery and evidence', paragraphs(DEFENSES))}</div><div class="risks">{section('05 Exclusions and remaining risks', paragraphs(LIMITS))}</div></div>
{section('06 Assumptions and deployment', paragraphs([ASSUMPTIONS]))}
<footer><span>SLEEP DEPRIVED | TRUST, BUT VERIFY | {COMMIT[:7]}</span><span>2 / 2</span></footer></section>
</body></html>
'''
    # ReportLab markup differs from HTML only in link spelling; all content is shared.
    (HERE / "brief.html").write_text(source, encoding="utf-8", newline="\n")


def main():
    register_fonts()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    metrics = Brief(OUTPUT).build()
    shutil.copyfile(OUTPUT, HERE / "brief.pdf")
    shutil.copyfile(OUTPUT, ROOT / "yugaantar-two-page-brief.pdf")
    print(OUTPUT)
    for page in (1,2):
        bottom = min(row.get("bottom", row.get("table_bottom", 900)) for row in metrics if row["page"] == page)
        print(f"Page {page}: lowest content at {bottom:.1f} pt; footer at 24 pt")


if __name__ == "__main__":
    main()
