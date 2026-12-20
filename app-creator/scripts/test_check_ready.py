"""Tests for check_ready.py. Run: python3 -m unittest scripts/test_check_ready.py"""
import struct
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_ready as cr  # noqa: E402


def png(w, h):
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    chunk = struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + struct.pack(">I", zlib.crc32(b"IHDR" + ihdr))
    return b"\x89PNG\r\n\x1a\n" + chunk


def jpeg(w, h):
    sof = b"\xff\xc0" + struct.pack(">HBHHB", 11, 8, h, w, 1) + b"\x01\x11\x00"
    return b"\xff\xd8" + b"\xff\xe0" + struct.pack(">H", 4) + b"\x00\x00" + sof


def webp_vp8x(w, h):
    body = b"VP8X" + struct.pack("<I", 10) + b"\x00\x00\x00\x00" + (w - 1).to_bytes(3, "little") + (h - 1).to_bytes(3, "little")
    return b"RIFF" + struct.pack("<I", 4 + len(body)) + b"WEBP" + body


# URL templates, so the fixtures are not read as claims about real pages.
DEMO = "https://{}.vercel.app{}"
VERCEL = "https://vercel.com/{}"

GOOD = {"target": "tag", "enforcement": "active",
        "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}]}


class Ruleset(unittest.TestCase):
    def test_good(self):
        self.assertTrue(cr.ruleset_protects_tags([GOOD]))

    def test_all_tags_patterns(self):
        for p in ("~ALL", "refs/tags/*"):
            r = dict(GOOD, conditions={"ref_name": {"include": [p]}})
            self.assertTrue(cr.ruleset_protects_tags([r]), p)

    def test_needs_both_rules(self):
        for rules in ([{"type": "deletion"}], [{"type": "non_fast_forward"}], []):
            self.assertFalse(cr.ruleset_protects_tags([dict(GOOD, rules=rules)]))

    def test_evaluate_or_disabled_is_not_protection(self):
        for e in ("evaluate", "disabled"):
            self.assertFalse(cr.ruleset_protects_tags([dict(GOOD, enforcement=e)]))

    def test_branch_target_is_not_protection(self):
        self.assertFalse(cr.ruleset_protects_tags([dict(GOOD, target="branch")]))

    def test_other_pattern_or_excluded(self):
        self.assertFalse(cr.ruleset_protects_tags([dict(GOOD, conditions={"ref_name": {"include": ["refs/tags/release-*"]}})]))
        self.assertFalse(cr.ruleset_protects_tags([dict(GOOD, conditions={"ref_name": {"include": ["~ALL"], "exclude": ["refs/tags/v*"]}})]))


class Tag(unittest.TestCase):
    def test_pattern(self):
        for ok in ("v1.0.0", "v2", "v1.0.0-beta_1"):
            self.assertTrue(cr.tag_ok(ok), ok)
        for bad in ("1.0.0", "V1.0.0", "v", "v1/0", "v" + "1" * 64, "v1 0"):
            self.assertFalse(cr.tag_ok(bad), bad)


class Images(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(cr.image_size(png(512, 512)), ("png", 512, 512))
        self.assertEqual(cr.image_size(jpeg(1440, 900)), ("jpeg", 1440, 900))
        self.assertEqual(cr.image_size(webp_vp8x(780, 1688)), ("webp", 780, 1688))
        self.assertIsNone(cr.image_size(b"GIF89a....."))

    def test_judge(self):
        self.assertEqual(cr.judge_image("logo", "png", 512, 512, 1000)[0], "PASS")
        self.assertEqual(cr.judge_image("logo", "png", 1024, 1024, 1000)[0], "PASS")  # same ratio, scaled
        self.assertEqual(cr.judge_image("screenshot_desktop", "png", 1440, 1200, 1000)[0], "WARN")  # cropped
        self.assertEqual(cr.judge_image("logo", "png", 512, 512, 3 * 1024 * 1024)[0], "FAIL")
        self.assertEqual(cr.judge_image("screenshot_mobile", None, 0, 0, 10)[0], "FAIL")


class Demo(unittest.TestCase):
    def test_demo_url(self):
        self.assertTrue(cr.demo_url_ok(DEMO.format("my-app", "")))
        self.assertTrue(cr.demo_url_ok(DEMO.format("my-app", "/")))
        for bad in (DEMO.format("my-app", "").replace("https", "http"), DEMO.format("my-app-git-main-me", "/x"),
                    DEMO.format("a.b", ""), DEMO.format("My-App", ""), DEMO.format("-app", ""),
                    DEMO.format("my-app", "/?a=1"), DEMO.format("my-app", "") + ".evil.test", "", "not a url"):
            self.assertFalse(cr.demo_url_ok(bad), bad)

    def test_csp(self):
        self.assertTrue(cr.csp_allows_site("frame-ancestors 'self' agentskills.co.il *.agentskills.co.il"))
        self.assertTrue(cr.csp_allows_site("default-src 'self'; frame-ancestors https://agentskills.co.il"))
        self.assertFalse(cr.csp_allows_site("frame-ancestors 'none'"))
        self.assertFalse(cr.csp_allows_site("frame-ancestors 'self'"))
        self.assertFalse(cr.csp_allows_site(None))

    def test_login_wall(self):
        demo = DEMO.format("my-app", "/")
        self.assertTrue(cr.looks_like_login_wall(VERCEL.format("login?next=x"), 200, ""))
        self.assertTrue(cr.looks_like_login_wall(VERCEL.format("sso-api?x=1"), 200, ""))
        self.assertFalse(cr.looks_like_login_wall(VERCEL.format("docs"), 200, ""))
        self.assertTrue(cr.looks_like_login_wall(demo, 401, ""))
        self.assertTrue(cr.looks_like_login_wall(demo, 200, "<title>Authentication Required</title>"))
        self.assertFalse(cr.looks_like_login_wall(demo, 200, "<html lang=\"he\">"))

    def test_frame_option_blocks(self):
        self.assertTrue(cr.xfo_blocks("DENY"))
        self.assertTrue(cr.xfo_blocks("sameorigin"))
        self.assertFalse(cr.xfo_blocks(None))


class CurlParse(unittest.TestCase):
    def test_last_response_wins(self):
        raw = ("HTTP/2 307\r\nlocation: https://x.test/\r\n\r\n"
               "HTTP/2 200\r\ncontent-security-policy: frame-ancestors 'self' agentskills.co.il\r\n"
               "x-frame-options: DENY\r\n\r\n")
        status, headers = cr.parse_curl_headers(raw)
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Content-Security-Policy"), "frame-ancestors 'self' agentskills.co.il")
        self.assertEqual(headers.get("x-frame-options"), "DENY")



class BannerAndWall(unittest.TestCase):
    def test_template_banner_detected(self):
        self.assertTrue(cr.has_demo_banner('<div class="demo-banner" role="status"><strong>x</strong></div>'))
        self.assertTrue(cr.has_demo_banner("<div role=\"status\" class=\"x demo-banner\">"))

    def test_other_live_region_is_not_the_banner(self):
        self.assertFalse(cr.has_demo_banner('<p role="status">3 items</p>'))
        self.assertFalse(cr.has_demo_banner('<div class="demo-banner-old">'))

    def test_plain_403_is_not_a_login_wall(self):
        self.assertFalse(cr.looks_like_login_wall(DEMO.format("my-app", "/"), 403, "<h1>Forbidden</h1>"))
        self.assertTrue(cr.looks_like_login_wall(DEMO.format("my-app", "/"), 403, "Authentication Required"))


class Tooling(unittest.TestCase):
    def test_missing_tool_is_reported_not_raised(self):
        code, out, err = cr.run(["definitely-not-a-real-tool-xyz"])
        self.assertEqual(code, 127)
        self.assertIn("not found", err)


class TagSnapshot(unittest.TestCase):
    def test_snapshot_holds_only_the_tagged_commit(self):
        import subprocess, tempfile, pathlib
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d) / "app"
            repo.mkdir()
            g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)
            g("init", "-q"); g("config", "user.email", "t@t.test"); g("config", "user.name", "t")
            (repo / "APP.md").write_text("tagged\n")
            g("add", "APP.md"); g("commit", "-qm", "c1"); g("tag", "-a", "v1.0.0", "-m", "v1.0.0")
            (repo / "APP.md").write_text("changed after tag\n")
            (repo / ".next").mkdir(); (repo / ".next" / "x").write_text("build")
            (repo / "untracked.txt").write_text("u")
            with tempfile.TemporaryDirectory() as out:
                ok, err = cr.snapshot_tag(repo, "v1.0.0", pathlib.Path(out))
                self.assertTrue(ok, err)
                self.assertEqual((pathlib.Path(out) / "APP.md").read_text(), "tagged\n")
                self.assertFalse((pathlib.Path(out) / ".next").exists())
                self.assertFalse((pathlib.Path(out) / "untracked.txt").exists())

    def test_snapshot_of_missing_tag_fails(self):
        import tempfile, pathlib, subprocess
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "-C", d, "init", "-q"], check=True)
            with tempfile.TemporaryDirectory() as out:
                ok, err = cr.snapshot_tag(pathlib.Path(d), "v9.9.9", pathlib.Path(out))
                self.assertFalse(ok)


class Redirect(unittest.TestCase):
    def test_same_host_is_fine(self):
        self.assertFalse(cr.redirected_away(DEMO.format("my-app", "/"), DEMO.format("my-app", "/he")))

    def test_other_host_is_flagged(self):
        self.assertTrue(cr.redirected_away(DEMO.format("my-app", "/"), "https://www.example.test/"))


class SafeExtractFallback(unittest.TestCase):
    def _tar(self, d, members):
        import tarfile, io, pathlib
        path = pathlib.Path(d) / "t.tar"
        with tarfile.open(path, "w") as t:
            for name, kind in members:
                info = tarfile.TarInfo(name)
                if kind == "sym":
                    info.type = tarfile.SYMTYPE; info.linkname = "/etc/passwd"; t.addfile(info)
                else:
                    data = b"x"; info.size = len(data); t.addfile(info, io.BytesIO(data))
        return path

    def test_fallback_extracts_plain_files(self):
        import tempfile, pathlib
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
            cr.safe_extract(self._tar(d, [("a/b.txt", "file")]), pathlib.Path(out), use_filter=False)
            self.assertTrue((pathlib.Path(out) / "a" / "b.txt").is_file())

    def test_fallback_refuses_escape_and_links(self):
        import tempfile, pathlib
        for bad in ([("../x.txt", "file")], [("/abs.txt", "file")], [("link", "sym")]):
            with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as out:
                with self.assertRaises(ValueError):
                    cr.safe_extract(self._tar(d, bad), pathlib.Path(out), use_filter=False)


class UpdateRule(unittest.TestCase):
    def test_update_rule_detected(self):
        base = {"target": "tag", "enforcement": "active",
                "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}}}
        two = dict(base, rules=[{"type": "deletion"}, {"type": "non_fast_forward"}])
        three = dict(base, rules=two["rules"] + [{"type": "update"}])
        self.assertTrue(cr.ruleset_protects_tags([two]))
        self.assertFalse(cr.ruleset_protects_tags([two], require_update=True))
        self.assertTrue(cr.ruleset_protects_tags([three], require_update=True))


class ValidatorVerdict(unittest.TestCase):
    def test_warning_is_shown_but_does_not_block(self):
        st, detail = cr.validator_verdict(0, {"ok": True, "errors": [], "warnings": [{"code": "undeclared_rules"}]})
        self.assertEqual(st, "WARN")
        self.assertIn("undeclared_rules", detail)

    def test_clean_pass(self):
        self.assertEqual(cr.validator_verdict(0, {"ok": True, "errors": [], "warnings": []})[0], "PASS")

    def test_errors_fail_and_exit2_errors(self):
        self.assertEqual(cr.validator_verdict(1, {"ok": False, "errors": [{"code": "x"}], "warnings": []})[0], "FAIL")
        self.assertEqual(cr.validator_verdict(2, {})[0], "ERROR")


class SecretScanning(unittest.TestCase):
    def test_states(self):
        on = {"security_and_analysis": {"secret_scanning": {"status": "enabled"}}}
        off = {"security_and_analysis": {"secret_scanning": {"status": "disabled"}}}
        self.assertEqual(cr.secret_scanning_status(on), "PASS")
        self.assertEqual(cr.secret_scanning_status(off), "FAIL")
        self.assertEqual(cr.secret_scanning_status({}), "ERROR")
        self.assertEqual(cr.secret_scanning_status({"security_and_analysis": None}), "ERROR")


if __name__ == "__main__":
    unittest.main()
