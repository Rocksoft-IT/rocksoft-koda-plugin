import contextlib
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import build_openai_package as bop  # noqa: E402


def png(width, height):
    """A valid solid-colour RGB PNG of the given size."""
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + b"\x20\x40\x80" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw))
            + chunk(b"IEND", b""))


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / "repo"
        self.out = self.tmp / "out"
        for rel in (".codex-plugin/plugin.json", ".claude-plugin/plugin.json", ".mcp.json",
                    "LICENSE", "README.md", "scripts/openai-mcp-auth.json"):
            dst = self.root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / rel, dst)
        shutil.copytree(REPO / "skills", self.root / "skills")
        (self.root / "assets").mkdir()
        (self.root / "assets/logo.png").write_bytes(png(64, 64))
        (self.root / "assets/icon.png").write_bytes(png(64, 64))

    def codex(self, mutate):
        path = self.root / ".codex-plugin/plugin.json"
        data = json.loads(path.read_text())
        mutate(data)
        path.write_text(json.dumps(data))

    def problems(self):
        return bop.collect_problems(self.root, [])

    def assertProblem(self, fragment):
        found = self.problems()
        self.assertTrue(any(fragment in p for p in found), "%r not in %r" % (fragment, found))


class GoodBuildTests(Fixture):
    def test_good_fixture_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_zip_has_exact_member_set_and_name(self):
        path = bop.build(self.root, self.out)
        manifest = json.loads((self.root / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(path.name, "rocksoft-koda-openai-%s.zip" % manifest["version"])
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
        self.assertEqual(names, sorted(names))
        expected = {".codex-plugin/plugin.json", ".mcp.json", "LICENSE", "README.md",
                    "assets/icon.png", "assets/logo.png"}
        expected |= {"skills/" + p.relative_to(REPO / "skills").as_posix()
                     for p in (REPO / "skills").rglob("*") if p.is_file()}
        self.assertEqual(set(names), expected)
        for name in names:
            segs = name.split("/")
            self.assertNotIn("hooks", segs)
            self.assertFalse(set(segs) & {"tests", "types", "context", "docs",
                                          ".claude-plugin", ".agents", "dist"})
            self.assertFalse(name.endswith("/") or "\\" in name)

    def test_packaged_mcp_json_carries_oauth_block(self):
        with zipfile.ZipFile(bop.build(self.root, self.out)) as zf:
            mcp = json.loads(zf.read(".mcp.json"))
        entry = mcp["mcpServers"]["rocksoft-koda"]
        self.assertEqual(entry["type"], "http")
        self.assertEqual(entry["url"], "https://mcp.rocksoft.pl/koda/")
        auth = entry["extensions"]["com.openai"]["auth"]
        self.assertEqual(auth, {
            "type": "oauth",
            "authorizationUrl": "https://mcp.rocksoft.pl/authorize",
            "tokenUrl": "https://mcp.rocksoft.pl/token",
            "registrationUrl": "https://mcp.rocksoft.pl/register",
            "client": {"mode": "dcr"},
            "baseScopes": ["api://8a265f85-d5a0-4abd-b9be-de7ede6518a2/mcp.access",
                           "offline_access"],
        })

    def test_packaged_manifest_is_verbatim_with_review_cases(self):
        with zipfile.ZipFile(bop.build(self.root, self.out)) as zf:
            raw = zf.read(".codex-plugin/plugin.json")
        self.assertEqual(raw, (self.root / ".codex-plugin/plugin.json").read_bytes())
        cases = json.loads(raw)["extensions"]["com.openai"]["review"]["test_cases"]
        self.assertEqual((len(cases["positive"]), len(cases["negative"])), (5, 3))
        for case in cases["positive"]:
            for key in ("description", "prompt", "tools_triggered", "expected_behavior"):
                self.assertTrue(case[key])

    def test_repository_mcp_json_stays_free_of_extensions(self):
        mcp = json.loads((REPO / ".mcp.json").read_text())
        self.assertNotIn("extensions", mcp["mcpServers"]["rocksoft-koda"])
        before = (self.root / ".mcp.json").read_bytes()
        bop.build(self.root, self.out)
        self.assertEqual((self.root / ".mcp.json").read_bytes(), before)

    def test_repository_manifests_have_no_hooks_and_equal_versions(self):
        codex = json.loads((REPO / ".codex-plugin/plugin.json").read_text())
        claude = json.loads((REPO / ".claude-plugin/plugin.json").read_text())
        self.assertNotIn("hooks", codex)
        self.assertEqual(codex["version"], claude["version"])

    def test_build_is_reproducible(self):
        first = bop.build(self.root, self.out).read_bytes()
        second = bop.build(self.root, self.tmp / "out2").read_bytes()
        self.assertEqual(first, second)

    def test_placeholder_demo_url_only_warns(self):
        self.codex(lambda d: d["extensions"]["com.openai"]["review"].update(
            demo_recording_url="https://example.com/replace-with-demo-recording"))
        warnings = []
        self.assertEqual(bop.collect_problems(self.root, warnings), [])
        self.assertTrue(any("demo_recording_url" in w for w in warnings))

    def test_real_demo_url_does_not_warn(self):
        warnings = []
        self.assertEqual(bop.collect_problems(self.root, warnings), [])
        self.assertFalse(any("demo_recording_url" in w for w in warnings))

    def test_svg_icon_is_accepted(self):
        (self.root / "assets/icon.png").unlink()
        (self.root / "assets/icon.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"></svg>')
        self.codex(lambda d: d["interface"].update(composerIcon="./assets/icon.svg"))
        self.assertEqual(self.problems(), [])


class MissingInputTests(Fixture):
    def test_missing_logo_and_icon_are_both_named_and_no_zip_is_written(self):
        (self.root / "assets/logo.png").unlink()
        (self.root / "assets/icon.png").unlink()
        with self.assertRaises(bop.BuildError) as ctx:
            bop.build(self.root, self.out)
        text = str(ctx.exception)
        self.assertIn("assets/logo.png", text)
        self.assertIn("assets/icon.png", text)
        self.assertFalse(list(self.out.glob("*.zip")) if self.out.exists() else False)

    def test_cli_reports_every_problem_and_exits_non_zero(self):
        shutil.rmtree(self.root / "assets")
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = bop.main(["--root", str(self.root), "--out-dir", str(self.out)])
        self.assertEqual(rc, 1)
        self.assertIn("2 problem(s)", err.getvalue())
        self.assertIn("assets/logo.png", err.getvalue())
        self.assertIn("assets/icon.png", err.getvalue())

    def test_cli_success_prints_zip_path(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = bop.main(["--root", str(self.root), "--out-dir", str(self.out)])
        self.assertEqual(rc, 0)
        self.assertTrue(out.getvalue().strip().endswith(".zip"))

    def test_non_square_icon(self):
        (self.root / "assets/icon.png").write_bytes(png(64, 48))
        self.assertProblem("assets/icon.png is not square")

    def test_too_small_icon(self):
        (self.root / "assets/icon.png").write_bytes(png(32, 32))
        self.assertProblem("assets/icon.png must be between 48 and 4096 px")

    def test_png_extension_with_wrong_content(self):
        (self.root / "assets/logo.png").write_bytes(b"not a png at all, just text")
        self.assertProblem("assets/logo.png has a .png extension but is not a PNG")

    def test_unsupported_image_format(self):
        (self.root / "assets/logo.png").rename(self.root / "assets/logo.webp")
        self.codex(lambda d: d["interface"].update(logo="./assets/logo.webp"))
        self.assertProblem("must be .png or .svg")


class ManifestProblemTests(Fixture):
    def test_invalid_json_manifest(self):
        (self.root / ".codex-plugin/plugin.json").write_text("{not json")
        self.assertProblem(".codex-plugin/plugin.json is not valid JSON")

    def test_missing_website_url(self):
        self.codex(lambda d: d["interface"].pop("websiteURL"))
        self.assertProblem("interface.websiteURL is missing")

    def test_over_long_display_name(self):
        self.codex(lambda d: d["interface"].update(displayName="x" * 31))
        self.assertProblem("interface.displayName is longer than 30")

    def test_four_positive_cases(self):
        self.codex(lambda d: d["extensions"]["com.openai"]["review"]["test_cases"]["positive"].pop())
        self.assertProblem("positive must have exactly 5 cases (found 4)")

    def test_positive_case_missing_field(self):
        def mutate(d):
            d["extensions"]["com.openai"]["review"]["test_cases"]["positive"][2].pop("tools_triggered")
        self.codex(mutate)
        self.assertProblem("positive test case 3 is missing tools_triggered")

    def test_negative_case_missing_prompt(self):
        def mutate(d):
            d["extensions"]["com.openai"]["review"]["test_cases"]["negative"][1].pop("prompt")
        self.codex(mutate)
        self.assertProblem("negative test case 2 is missing prompt")

    def test_version_mismatch(self):
        path = self.root / ".claude-plugin/plugin.json"
        data = json.loads(path.read_text())
        data["version"] = "0.0.1"
        path.write_text(json.dumps(data))
        self.assertProblem("manifest versions differ")

    def test_hooks_key_in_manifest(self):
        self.codex(lambda d: d.update(hooks="./hooks/hooks.json"))
        self.assertProblem("must not have a hooks key")

    def test_reviewer_credentials_rejected(self):
        def mutate(d):
            d["extensions"]["com.openai"]["review"]["test_credentials"] = {"user": "x"}
        self.codex(mutate)
        self.assertProblem("test_credentials must not appear")

    def test_non_https_listing_url(self):
        self.codex(lambda d: d["interface"].update(supportURL="http://rocksoft.pl/koda/support/"))
        self.assertProblem("interface.supportURL must be an HTTPS URL")

    def test_bad_brand_color(self):
        self.codex(lambda d: d["interface"].update(brandColor="blue"))
        self.assertProblem("brandColor")

    def test_mcp_json_without_koda_entry(self):
        (self.root / ".mcp.json").write_text(json.dumps({"mcpServers": {"other": {"type": "http", "url": "https://x"}}}))
        self.assertProblem("has no rocksoft-koda server entry")
        with self.assertRaises(bop.BuildError):
            bop.build(self.root, self.out)

    def test_incomplete_auth_data_file(self):
        path = self.root / "scripts/openai-mcp-auth.json"
        data = json.loads(path.read_text())
        data["auth"].pop("registrationUrl")
        data["auth"]["client"] = {"mode": "static"}
        path.write_text(json.dumps(data))
        self.assertProblem("auth.registrationUrl must be an HTTPS URL")
        self.assertProblem('auth.client.mode must be "dcr"')


class SkillsTreeTests(Fixture):
    def test_hooks_file_inside_skills(self):
        target = self.root / "skills/rs-feature/hooks"
        target.mkdir()
        (target / "hooks.json").write_text("{}")
        self.assertProblem("path segment named hooks")
        with self.assertRaises(bop.BuildError):
            bop.build(self.root, self.out)
        self.assertFalse(list(self.out.glob("*.zip")) if self.out.exists() else False)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks unavailable")
    def test_symlink_inside_skills(self):
        os.symlink(self.root / "README.md", self.root / "skills/rs-feature/link.md")
        self.assertProblem("is a symlink")

    def test_skill_without_skill_md(self):
        (self.root / "skills/rs-status/SKILL.md").unlink()
        self.assertProblem("skills/rs-status has no SKILL.md")

    def test_missing_license(self):
        (self.root / "LICENSE").unlink()
        self.assertProblem("LICENSE is missing")


class PostBuildCheckTests(Fixture):
    def test_check_zip_rejects_hooks_member(self):
        bad = self.tmp / "bad.zip"
        with zipfile.ZipFile(bad, "w") as zf:
            zf.writestr("hooks/hooks.json", "{}")
        problems = bop.check_zip(bad)
        self.assertTrue(any("segment named hooks" in p for p in problems))

    def test_check_zip_accepts_built_package(self):
        self.assertEqual(bop.check_zip(bop.build(self.root, self.out)), [])


if __name__ == "__main__":
    unittest.main()
