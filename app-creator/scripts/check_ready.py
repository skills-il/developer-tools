#!/usr/bin/env python3
"""Pre-submission readiness check for a Skills IL App.

Checks what the App validator does not: the validator build you ran, the git tag, the tag
ruleset on GitHub, the Live demo as the site will load it, the listing images, and that the value
check (references/value.md) was filled in. It cannot tell whether the answers are true.

    python3 scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0 \
        --value ../<name>-listing/VALUE.md [--logo logo.png --mobile mobile.png --desktop desktop.png] [--json]

Exit codes: 0 ready (warnings allowed), 1 at least one FAIL, 2 something could not be checked
(never a pass). Needs git, node and an authenticated gh CLI. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse
from pathlib import Path

TAG_RE = re.compile(r"^v[0-9A-Za-z._-]{1,63}$")
LABEL_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")
SITE = "agentskills.co.il"
TAG_PATTERNS = {"~ALL", "refs/tags/v*", "refs/tags/*"}

# The submit form re-encodes to these sizes with a centred (logo) or top-anchored crop, so an
# image of another aspect ratio loses part of itself.
IMAGE_SPECS = {
    "logo": {"size": (512, 512), "max_bytes": 2 * 1024 * 1024},
    "screenshot_mobile": {"size": (780, 1688), "max_bytes": 5 * 1024 * 1024},
    "screenshot_desktop": {"size": (1440, 900), "max_bytes": 5 * 1024 * 1024},
}


# ---------- pure helpers (unit tested) ----------

def ruleset_protects_tags(rulesets: list[dict]) -> bool:
    """Same test the Skills IL backend applies: an active tag ruleset that covers v* tags and
    blocks deletion, non-fast-forward updates and, with the update rule, moving a tag forward."""
    for r in rulesets:
        ref = (r.get("conditions") or {}).get("ref_name") or {}
        include = ref.get("include") or []
        exclude = ref.get("exclude") or []
        covers = any(p in TAG_PATTERNS for p in include) and not any(p in TAG_PATTERNS for p in exclude)
        types = {x.get("type") for x in (r.get("rules") or [])}
        if r.get("target") == "tag" and r.get("enforcement") == "active" and covers and {"deletion", "non_fast_forward", "update"} <= types:
            return True
    return False


def tag_ok(tag: str) -> bool:
    return bool(TAG_RE.match(tag))


def demo_url_ok(url: str) -> bool:
    """https, host exactly <one-label>.vercel.app, no path beyond "/", no query or fragment."""
    try:
        p = urlparse(url or "")
    except ValueError:
        return False
    host = p.netloc
    if p.scheme != "https" or not host.endswith(".vercel.app") or p.path not in ("", "/") or p.query or p.fragment:
        return False
    return bool(LABEL_RE.match(host[: -len(".vercel.app")]))


def image_size(data: bytes):
    """(format, width, height) for PNG, JPEG or WebP, else None. Reads headers only."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return ("png", w, h)
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return ("jpeg", w, h)
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + seg
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            w = int.from_bytes(data[24:27], "little") + 1
            h = int.from_bytes(data[27:30], "little") + 1
            return ("webp", w, h)
        if kind == b"VP8 " and len(data) >= 30:
            w, h = struct.unpack("<HH", data[26:30])
            return ("webp", w & 0x3FFF, h & 0x3FFF)
        if kind == b"VP8L" and len(data) >= 25:
            b = data[21:25]
            w = 1 + (((b[1] & 0x3F) << 8) | b[0])
            h = 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            return ("webp", w, h)
    return None


def judge_image(kind: str, fmt, w: int, h: int, nbytes: int):
    spec = IMAGE_SPECS[kind]
    tw, th = spec["size"]
    if fmt is None:
        return ("FAIL", "not a PNG, JPEG or WebP image")
    if nbytes > spec["max_bytes"]:
        return ("FAIL", f"{nbytes} bytes, over the {spec['max_bytes']} byte limit")
    if (w, h) == (tw, th):
        return ("PASS", f"{w}x{h} {fmt}")
    if w * th == h * tw:
        return ("PASS", f"{w}x{h} {fmt}, same ratio as {tw}x{th}, will be scaled")
    return ("WARN", f"{w}x{h} {fmt}: not the {tw}x{th} ratio, the site will crop it")


def csp_allows_site(csp) -> bool:
    if not csp:
        return False
    for directive in csp.split(";"):
        parts = directive.strip().split()
        if parts and parts[0].lower() == "frame-ancestors":
            for src in parts[1:]:
                host = re.sub(r"^https?://", "", src.lower()).rstrip("/")
                if host in (SITE, "*." + SITE, "*"):
                    return True
            return False
    return False


def has_demo_banner(body: str) -> bool:
    """The template's DemoBanner: an element with class demo-banner AND role="status"."""
    for tag in re.findall(r"<[a-zA-Z][^>]*>", body or ""):
        cls = re.search(r'class\s*=\s*"([^"]*)"', tag)
        if cls and "demo-banner" in cls.group(1).split() and re.search(r'role\s*=\s*"status"', tag):
            return True
    return False


def looks_like_login_wall(final_url: str, status: int, body: str) -> bool:
    if status == 401:
        return True
    p = urlparse(final_url or "")
    if p.hostname == "vercel.com" and p.path.startswith(("/login", "/sso")):
        return True
    return "Authentication Required" in body or "vercel.com/sso-api" in body


def redirected_away(url: str, final_url: str) -> bool:
    """The site frames demo.url itself; a redirect to another host means the listing shows a different site."""
    return (urlparse(url).hostname or "") != (urlparse(final_url or url).hostname or "")


def xfo_blocks(value) -> bool:
    return bool(value) and value.strip().upper() in ("DENY", "SAMEORIGIN")


class Headers(dict):
    """Case-insensitive header lookup, like http.client's message object."""

    def get(self, key, default=None):
        return super().get(key.lower(), default)


def parse_curl_headers(raw: str):
    """Status and headers of the LAST response in `curl -sSL -D -` output (after redirects)."""
    blocks = [b for b in raw.replace("\r\n", "\n").split("\n\n") if b.strip().startswith("HTTP/")]
    if not blocks:
        return 0, Headers()
    lines = blocks[-1].strip().split("\n")
    status = int(lines[0].split()[1])
    headers = Headers()
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    return status, headers


VALUE_FIELDS = ("Who and when", "Today", "Why switch", "Proof", "Result", "Decision", "Real task")
VALUE_DECISIONS = {"build": "PASS", "build without proof": "WARN"}
VALUE_BLANK_RE = re.compile(r"^(?:[.\u2026\s]*|<.*>|todo|tbd|not known|none|no|n/a|אין|לא)[.\s]*$", re.I)


def judge_value(text: str):
    """Is the value check filled in, with a decision to build and a real job done in the App?"""
    fields = {}
    for line in text.splitlines():
        label, colon, value = line.strip().lstrip("-* ").partition(":")
        if colon and label.strip("* ") in VALUE_FIELDS:
            fields[label.strip("* ")] = value.strip("* ")
    decision = fields.get("Decision", "").rstrip(".").lower()
    missing = [f for f in VALUE_FIELDS if VALUE_BLANK_RE.match(fields.get(f, ""))]
    # Someone may choose to build without answers, but nobody may skip the real job.
    blocking = [f for f in missing if f == "Real task"] if decision == "build without proof" else missing
    if blocking:
        return "FAIL", "not answered: " + ", ".join(blocking)
    if decision not in VALUE_DECISIONS:
        return "FAIL", f"Decision is {decision!r}, not 'build' or 'build without proof'"
    if VALUE_DECISIONS[decision] == "WARN":
        unknown = f" (not known: {', '.join(missing)})" if missing else ""
        return "WARN", f"built without proof that anyone wants it{unknown}; say so in the reviewer notes"
    return "PASS", "every question is answered (the script cannot tell whether the answers are true)"


# ---------- checks with side effects ----------

class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, check, detail, fix=""):
        self.rows.append({"status": status, "check": check, "detail": detail, "fix": fix})

    def exit_code(self):
        statuses = {r["status"] for r in self.rows}
        if "FAIL" in statuses:
            return 1
        if "ERROR" in statuses:
            return 2
        return 0


def run(cmd, cwd=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    except FileNotFoundError:
        return 127, "", f"command not found: {cmd[0]}"
    return p.returncode, p.stdout, p.stderr


def snapshot_tag(app: Path, tag: str, dest: Path):
    """Extract exactly the tagged commit (what the site checks), without untracked or build files."""
    code, _, err = run(["git", "-C", str(app), "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"])
    if code != 0:
        return False, f"tag {tag} not found locally{(': ' + err.strip()) if err.strip() else ''}"
    tar = dest / ".snapshot.tar"
    code, _, err = run(["git", "-C", str(app), "archive", "--format=tar", "-o", str(tar), f"refs/tags/{tag}"])
    if code != 0:
        return False, err.strip()[:200]
    safe_extract(tar, dest)
    tar.unlink()
    return True, ""


def safe_extract(tar_path: Path, dest: Path, use_filter: bool = True):
    """Extract a git archive safely on any Python 3. The "data" filter exists only on 3.12+ and
    security backports; older Pythons (Apple's /usr/bin/python3) get the same checks by hand."""
    import tarfile
    with tarfile.open(tar_path) as t:
        if use_filter:
            try:
                t.extractall(dest, filter="data")
                return
            except TypeError:
                pass  # this Python predates the filter argument
        root = dest.resolve()
        for m in t.getmembers():
            target = (dest / m.name).resolve()
            if m.name.startswith("/") or (target != root and root not in target.parents):
                raise ValueError(f"unsafe path in archive: {m.name}")
            if not (m.isfile() or m.isdir()):
                raise ValueError(f"links and special files are not extracted: {m.name}")
        t.extractall(dest)


def check_validator(rep, app: Path, checks: Path, tag: str):
    cli = checks / "tools" / "app-validator.cjs"
    src = checks / "tools" / "SOURCE.md"
    if not cli.is_file() or not src.is_file():
        rep.add("ERROR", "validator", f"{cli} not found", "Clone skills-il/app-checks and pass its folder as --app-checks.")
        return None
    want = re.search(r"sha256:\s*([0-9a-f]{64})", src.read_text())
    got = hashlib.sha256(cli.read_bytes()).hexdigest()
    if not want or want.group(1) != got:
        rep.add("FAIL", "validator build", "tools/app-validator.cjs does not match the sha256 in tools/SOURCE.md",
                "The clone was edited. Re-clone skills-il/app-checks; do not edit the bundled validator.")
        return None
    import tempfile
    with tempfile.TemporaryDirectory() as snap:
        ok, why = snapshot_tag(app, tag, Path(snap))
        if not ok:
            rep.add("ERROR", "validator", f"could not read the tagged commit: {why}", "Create and push the tag first (Step 8).")
            return None
        # No --local: the site validates the tagged commit as committed, build folders included.
        code, out, err = run(["node", str(cli), snap, "--json"])
    try:
        result = json.loads(out)
        if not isinstance(result, dict):
            raise json.JSONDecodeError("not an object", out, 0)
    except json.JSONDecodeError:
        rep.add("ERROR", "validator", f"exit {code}, no JSON output: {err.strip()[:200]}", "Check node is 22 or later.")
        return None
    status, detail = validator_verdict(code, result)
    fix = {"ERROR": "Read its stderr; usually a wrong path.",
           "FAIL": "Fix each code (see references/validator-codes.md) and re-run.",
           "WARN": "Fix each one you can. The reviewer reads every warning before deciding, so explain any you keep in the reviewer notes.",
           "PASS": ""}[status]
    rep.add(status, "validator", detail, fix)
    return result.get("manifest")


def validator_verdict(code: int, result: dict):
    """Errors block submission. Warnings do not block Approval: the site lists each one for the
    reviewer, so they are reported as WARN, to fix or to explain in the reviewer notes."""
    if code == 2 or not isinstance(result, dict):
        return "ERROR", "the validator itself failed (exit 2), which is never a pass"
    errs = [e.get("code") for e in result.get("errors", []) or []]
    warns = [w.get("code") for w in result.get("warnings", []) or []]
    if code != 0 or errs or not result.get("ok"):
        return "FAIL", "errors: " + ", ".join(map(str, errs))
    if warns:
        return "WARN", "warnings the reviewer will read: " + ", ".join(map(str, warns))
    return "PASS", "passed with no warnings"


def secret_scanning_status(repo_info: dict) -> str:
    """PASS when GitHub secret scanning is enabled. The field is only returned to repo admins,
    so a missing field means we could not tell (ERROR), never a pass."""
    sa = (repo_info or {}).get("security_and_analysis")
    if not isinstance(sa, dict) or not isinstance(sa.get("secret_scanning"), dict):
        return "ERROR"
    return "PASS" if sa["secret_scanning"].get("status") == "enabled" else "FAIL"


def check_git(rep, app: Path, tag: str):
    if not tag_ok(tag):
        rep.add("FAIL", "tag name", f"{tag!r} is not v followed by 1 to 63 of [0-9A-Za-z._-]", "Use a tag like v1.0.0.")
        return
    code, out, _ = run(["git", "status", "--porcelain"], cwd=app)
    if code != 0:
        rep.add("ERROR", "git", "not a git repository", "Run this from the App's clone.")
        return
    if out.strip():
        rep.add("WARN", "working tree", "uncommitted changes: the submitted tag will not include them", "Commit, then tag again with a new version.")
    code, local, _ = run(["git", "rev-parse", f"refs/tags/{tag}^{{commit}}"], cwd=app)
    if code != 0:
        rep.add("FAIL", "tag", f"{tag} does not exist locally", f"git tag -a {tag} -m \"{tag}\" && git push origin {tag}")
        return
    local = local.strip()
    _, head, _ = run(["git", "rev-parse", "HEAD"], cwd=app)
    if head.strip() != local:
        rep.add("WARN", "tag", f"{tag} points at {local[:12]}, not HEAD {head.strip()[:12]}", "Make sure the tag holds the code you mean to submit.")
    code, remote, _ = run(["git", "ls-remote", "--tags", "origin", f"refs/tags/{tag}", f"refs/tags/{tag}^{{}}"], cwd=app)
    shas = {line.split()[0] for line in remote.splitlines() if line.strip()}
    if code != 0:
        rep.add("ERROR", "tag on GitHub", "could not reach origin", "Check the remote and your network.")
    elif not shas:
        rep.add("FAIL", "tag on GitHub", f"{tag} is not pushed", f"git push origin {tag}")
    elif local not in shas:
        rep.add("FAIL", "tag on GitHub", f"origin's {tag} points at a different commit", "Never move a published tag. Tag the new commit as a new version.")
    else:
        rep.add("PASS", "tag", f"{tag} -> {local[:12]}, pushed")


def origin_repo(app: Path):
    _, url, _ = run(["git", "remote", "get-url", "origin"], cwd=app)
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+?)(\.git)?$", url.strip())
    return (m.group(1), m.group(2)) if m else None


def gh_json(path):
    code, out, err = run(["gh", "api", path])
    if code != 0:
        raise RuntimeError(err.strip()[:200] or f"gh api {path} failed")
    return json.loads(out)


def check_github(rep, app: Path):
    repo = origin_repo(app)
    if not repo:
        rep.add("ERROR", "GitHub repo", "origin is not a github.com repository", "")
        return
    o, r = repo
    try:
        info = gh_json(f"repos/{o}/{r}")
        rep.add("FAIL" if info.get("private") else "PASS", "repo is public",
                f"{o}/{r} is {'private' if info.get('private') else 'public'}",
                "Make the repository public; the site links to its code." if info.get("private") else "")
        ss = secret_scanning_status(info)
        rep.add(ss, "secret scanning", {"PASS": "enabled", "FAIL": "disabled",
                                        "ERROR": "GitHub did not report it (only repo admins can see it)"}[ss],
                {"PASS": "", "FAIL": "Turn it on: see Step 7 in SKILL.md.",
                 "ERROR": "Run this as a repo admin (gh auth status)."}[ss])
        lic = (info.get("license") or {}).get("spdx_id")
        rep.add("PASS" if lic == "MIT" else "FAIL", "license", f"GitHub detects {lic or 'no license'}",
                "" if lic == "MIT" else "Keep the template's MIT LICENSE file unchanged.")
        listing = gh_json(f"repos/{o}/{r}/rulesets?targets=tag&includes_parents=true")
        full = [gh_json(f"repos/{o}/{r}/rulesets/{x['id']}") for x in listing]
        if ruleset_protects_tags(full):
            rep.add("PASS", "tag ruleset", "an active tag ruleset blocks deleting, force-pushing and moving v* tags")
        else:
            rep.add("FAIL", "tag ruleset", "no active tag ruleset covering v* with all of deletion, non_fast_forward and update",
                    "Create it with the command in references/tag-ruleset.md.")
    except RuntimeError as e:
        rep.add("ERROR", "GitHub", str(e), "Run gh auth login, then retry.")


def check_demo(rep, manifest):
    url = ((manifest or {}).get("demo") or {}).get("url")
    if not url:
        rep.add("ERROR", "demo", "no demo.url in a valid APP.md", "Fix the validator errors first.")
        return
    if not demo_url_ok(url):
        rep.add("FAIL", "demo url", f"{url} is not https://<one-label>.vercel.app/", "Use the project's production domain, not a preview URL.")
        return
    req = urllib.request.Request(url, headers={"User-Agent": "skills-il-app-creator-check"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status, final, headers = resp.status, resp.geturl(), resp.headers
            body = resp.read(400_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            err_body = e.read(400_000).decode("utf-8", "replace")
        except Exception:
            err_body = ""
        status, final, headers, body = e.code, e.geturl(), e.headers, err_body
    except (urllib.error.URLError, OSError) as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e):
            rep.add("ERROR", "demo", f"could not load {url}: {e}", "Check the deployment finished.")
            return
        # Some Python installs cannot find CA certificates; curl uses the system store.
        code, raw, err = run(["curl", "-sSL", "--max-time", "20", "-D", "-", "-o", "-", "-w", "\n%{url_effective}", url])
        if code != 0:
            rep.add("ERROR", "demo", f"could not load {url}: {err.strip()[:200]}", "Check the deployment finished.")
            return
        final = raw.rsplit("\n", 1)[-1]
        status, headers = parse_curl_headers(raw)
        body = raw[:400_000]
    if status == 200 and redirected_away(url, final) and not looks_like_login_wall(final, status, body):
        rep.add("FAIL", "demo url", f"{url} redirects to {final}",
                "demo.url must serve the demo itself. Remove the redirect (for example to a custom domain) from the vercel.app domain.")
        return
    if status == 403 and not looks_like_login_wall(final, status, body):
        rep.add("FAIL", "demo loads", f"{url} answers 403 (no Vercel login page seen)",
                "Check Deployment Protection and any firewall rule on the project, then retry.")
        return
    if looks_like_login_wall(final, status, body):
        rep.add("FAIL", "demo is public", f"{url} answers {status} behind a Vercel login",
                "Turn off Vercel Authentication for the production domain (Project Settings, Deployment Protection).")
        return
    if status != 200:
        rep.add("FAIL", "demo loads", f"{url} answers {status}", "Redeploy, then retry.")
        return
    rep.add("PASS", "demo loads", f"{url} answers 200")
    csp = headers.get("Content-Security-Policy")
    rep.add("PASS" if csp_allows_site(csp) else "FAIL", "demo can be framed",
            f"frame-ancestors: {csp or 'none'}",
            "" if csp_allows_site(csp) else "Keep the template's headers() in next.config.ts so agentskills.co.il can frame the demo.")
    if xfo_blocks(headers.get("X-Frame-Options")):
        rep.add("FAIL", "X-Frame-Options", headers.get("X-Frame-Options"), "Remove X-Frame-Options; the CSP frame-ancestors rule replaces it.")
    html_tag = re.search(r"<html[^>]*>", body, re.I)
    rtl = bool(html_tag) and 'lang="he"' in html_tag.group(0) and 'dir="rtl"' in html_tag.group(0)
    rep.add("PASS" if rtl else "FAIL", "demo is Hebrew RTL", html_tag.group(0) if html_tag else "no <html> tag", "" if rtl else "Redeploy from the commit that passed the validator.")
    banner = has_demo_banner(body)
    rep.add("PASS" if banner else "FAIL", "demo mode is on", "demo banner found" if banner else "no demo banner (class demo-banner, role=\"status\") on the first page",
            "" if banner else "Set NEXT_PUBLIC_DEMO_MODE=1 for the Production environment and redeploy, so the build bakes it in.")


def check_value(rep, value, app: Path):
    fix = "Follow references/value.md."
    if not value:
        rep.add("ERROR", "value check", "no --value file given, so nothing shows that the App is useful to anyone", fix)
        return
    path = Path(value).resolve()
    if not path.is_file():
        rep.add("FAIL", "value check", f"{value} not found", fix)
        return
    if app in path.parents:
        rep.add("FAIL", "value check", "the file is inside the App's folder, which is public, and it may name real people",
                "Move it to ../<name>-listing/ and make sure it was never committed.")
        return
    status, detail = judge_value(path.read_text(encoding="utf-8"))
    rep.add(status, "value check", detail, "" if status == "PASS" else fix)


def check_images(rep, paths: dict):
    for kind, p in paths.items():
        if not p:
            continue
        path = Path(p)
        if not path.is_file():
            rep.add("FAIL", kind, f"{p} not found", "")
            continue
        data = path.read_bytes()
        found = image_size(data[:65536])
        fmt, w, h = found if found else (None, 0, 0)
        status, detail = judge_image(kind, fmt, w, h, len(data))
        rep.add(status, kind, detail, "" if status == "PASS" else "Re-capture with the sizes in references/submission.md.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--app", default=".")
    ap.add_argument("--app-checks", required=True, help="path to a clone of skills-il/app-checks")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--value", help="path to VALUE.md, kept outside the App's folder")
    ap.add_argument("--logo")
    ap.add_argument("--mobile")
    ap.add_argument("--desktop")
    ap.add_argument("--skip-demo", action="store_true", help="before the first deploy")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    app, checks = Path(a.app).resolve(), Path(a.app_checks).resolve()
    rep = Report()
    def guarded(name, fn, *args):
        try:
            return fn(*args)
        except Exception as e:  # a crash in one check must read as "could not check", never as a pass
            rep.add("ERROR", name, f"check crashed: {type(e).__name__}: {e}", "Fix the cause and re-run.")
            return None
    manifest = guarded("validator", check_validator, rep, app, checks, a.tag)
    guarded("git", check_git, rep, app, a.tag)
    guarded("github", check_github, rep, app)
    if a.skip_demo:
        rep.add("ERROR", "demo", "skipped with --skip-demo, so this run cannot say the App is ready", "Deploy, then run without --skip-demo.")
    else:
        guarded("demo", check_demo, rep, manifest)
    guarded("value check", check_value, rep, a.value, app)
    guarded("images", check_images, rep, {"logo": a.logo, "screenshot_mobile": a.mobile, "screenshot_desktop": a.desktop})
    code = rep.exit_code()
    if a.json:
        print(json.dumps({"ready": code == 0, "exit": code, "checks": rep.rows}, ensure_ascii=False, indent=2))
    else:
        for r in rep.rows:
            print(f"[{r['status']:5}] {r['check']}: {r['detail']}" + (f"\n        fix: {r['fix']}" if r["fix"] else ""))
        print({0: "READY to submit.", 1: "NOT READY: fix every FAIL.", 2: "UNKNOWN: some checks could not run (never a pass)."}[code])
    return code


if __name__ == "__main__":
    sys.exit(main())
