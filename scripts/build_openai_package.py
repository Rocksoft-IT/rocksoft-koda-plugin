#!/usr/bin/env python3
"""Assemble and validate the OpenAI Plugin Directory package of rocksoft-koda.

The ZIP holds the plugin root only: the Codex manifest, ``.mcp.json`` with the
OAuth block injected from ``scripts/openai-mcp-auth.json``, ``skills/``,
``assets/``, ``LICENSE`` and ``README.md``. Hooks and every other directory stay
out. Every problem found is collected and reported at once. Standard library
only.
"""
import argparse
import json
import os
import re
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

AUTH_FILE = "scripts/openai-mcp-auth.json"
CODEX_MANIFEST = ".codex-plugin/plugin.json"
CLAUDE_MANIFEST = ".claude-plugin/plugin.json"
MCP_FILE = ".mcp.json"
ROOT_FILES = ("LICENSE", "README.md")
TREES = ("skills", "assets")
ALLOWED_FILES = {CODEX_MANIFEST, MCP_FILE, *ROOT_FILES}
EXCLUDED_SEGMENTS = {
    "hooks", "tests", "types", "context", "docs",
    ".claude-plugin", ".agents", "dist",
}
REQUIRED_INTERFACE = (
    "displayName", "shortDescription", "longDescription", "developerName",
    "category", "capabilities", "websiteURL", "supportURL",
    "privacyPolicyURL", "termsOfServiceURL", "logo", "composerIcon",
)
URL_FIELDS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MIN_PX, MAX_PX = 48, 4096
MAX_ENTRIES = 5000
MAX_SEGMENTS = 20
MAX_ZIP_BYTES = 100 * 1000 * 1000
MAX_UNCOMPRESSED = 512 * 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
SERVER = "rocksoft-koda"


class BuildError(Exception):
    """Raised with every problem found, not just the first."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__(format_problems(self.problems))


def format_problems(problems):
    lines = ["build-openai-package: %d problem(s):" % len(problems)]
    lines += ["- " + p for p in problems]
    return "\n".join(lines)


def _load_json(path, label, problems):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append("%s is missing" % label)
        return None
    except (ValueError, UnicodeDecodeError) as exc:
        problems.append("%s is not valid JSON (%s)" % (label, exc))
        return None
    if not isinstance(data, dict):
        problems.append("%s is not a JSON object" % label)
        return None
    return data


def _nonempty(value):
    if isinstance(value, str):
        return bool(value.strip())
    return bool(value)


def _is_https(value):
    if not isinstance(value, str) or len(value) > 1024:
        return False
    m = re.match(r"^https://([^/?#]+)", value)
    return bool(m) and "@" not in m.group(1)


def _rel_asset(value):
    """Normalise a manifest path like ./assets/logo.png; None if unusable."""
    if not isinstance(value, str) or not value:
        return None
    p = PurePosixPath(value[2:] if value.startswith("./") else value)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        return None
    return str(p)


def _svg_dimension(text):
    m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*(?:px)?\s*", text or "")
    return float(m.group(1)) if m else None


def _image_size(path, rel):
    """Return ((w, h), None) or (None, problem)."""
    ext = Path(rel).suffix.lower()
    if ext not in (".png", ".svg"):
        return None, "%s must be .png or .svg (found %s)" % (rel, ext or "no extension")
    if path.stat().st_size > MAX_IMAGE_BYTES:
        return None, "%s is larger than 5 MiB" % rel
    data = path.read_bytes()
    if ext == ".png":
        if not data.startswith(PNG_SIGNATURE):
            return None, "%s has a .png extension but is not a PNG file" % rel
        if len(data) < 24 or data[12:16] != b"IHDR":
            return None, "%s has no valid PNG header" % rel
        return struct.unpack(">II", data[16:24]), None
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        return None, "%s is not valid SVG (%s)" % (rel, exc)
    if not root.tag.endswith("svg"):
        return None, "%s is not an SVG document" % rel
    vb = root.get("viewBox")
    if vb:
        parts = re.split(r"[\s,]+", vb.strip())
        try:
            nums = [float(x) for x in parts]
        except ValueError:
            nums = []
        if len(nums) == 4:
            return (nums[2], nums[3]), None
    w, h = _svg_dimension(root.get("width")), _svg_dimension(root.get("height"))
    if w is not None and h is not None:
        return (w, h), None
    return None, "%s needs a numeric viewBox or width and height" % rel


def _fmt(n):
    return str(int(n)) if float(n).is_integer() else str(n)


def _check_image(root, value, field, problems):
    rel = _rel_asset(value)
    if rel is None or not rel.startswith("assets/"):
        problems.append("interface.%s must point to a file under ./assets/ (found %r)" % (field, value))
        return
    path = root / rel
    if not path.is_file():
        problems.append("%s (interface.%s) is missing" % (rel, field))
        return
    size, problem = _image_size(path, rel)
    if problem:
        problems.append(problem)
        return
    w, h = size
    if w != h:
        problems.append("%s is not square (%sx%s)" % (rel, _fmt(w), _fmt(h)))
    elif not MIN_PX <= w <= MAX_PX:
        problems.append("%s must be between %d and %d px (found %s)" % (rel, MIN_PX, MAX_PX, _fmt(w)))


def _check_text_limits(codex, iface, problems):
    def limit(label, value, maximum):
        if isinstance(value, str) and len(value) > maximum:
            problems.append("%s is longer than %d characters (%d)" % (label, maximum, len(value)))

    limit("interface.displayName", iface.get("displayName"), 30)
    limit("interface.shortDescription", iface.get("shortDescription"), 30)
    limit("interface.longDescription", iface.get("longDescription"), 4000)
    limit("interface.developerName", iface.get("developerName"), 80)
    limit("description", codex.get("description"), 1024)
    kw = codex.get("keywords")
    if isinstance(kw, list) and len(kw) > 25:
        problems.append("keywords has more than 25 items (%d)" % len(kw))
    dp = iface.get("defaultPrompt")
    if dp is not None:
        if not isinstance(dp, list) or len(dp) > 3:
            problems.append("interface.defaultPrompt must be a list of at most 3 items")
        elif any(not isinstance(p, str) or len(p) > 128 for p in dp):
            problems.append("interface.defaultPrompt items must be strings of at most 128 characters")
    caps = iface.get("capabilities")
    if caps is not None and (
            not isinstance(caps, list) or len(caps) > 20
            or any(not isinstance(c, str) or len(c) > 120 for c in caps)):
        problems.append("interface.capabilities must be at most 20 strings of at most 120 characters")
    for f in URL_FIELDS:
        if f in iface and not _is_https(iface[f]):
            problems.append("interface.%s must be an HTTPS URL without credentials, at most 1024 characters" % f)
    for f in ("homepage", "repository"):
        if f in codex and not _is_https(codex[f]):
            problems.append("%s must be an HTTPS URL without credentials" % f)
    bc = iface.get("brandColor")
    if bc is not None and not (isinstance(bc, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", bc)):
        problems.append("interface.brandColor must be #RRGGBB")


def _has_key(node, key):
    if isinstance(node, dict):
        return key in node or any(_has_key(v, key) for v in node.values())
    if isinstance(node, list):
        return any(_has_key(v, key) for v in node)
    return False


def _check_review(codex, problems, warnings):
    for key in ("test_credentials", "reviewer_instructions"):
        if _has_key(codex, key):
            problems.append("%s must not appear in the manifest (credentials go in the OpenAI dashboard)" % key)
    ext = codex.get("extensions")
    openai = ext.get("com.openai") if isinstance(ext, dict) else None
    review = openai.get("review") if isinstance(openai, dict) else None
    if not isinstance(review, dict):
        problems.append('extensions["com.openai"].review is missing')
        return
    cases = review.get("test_cases")
    if not isinstance(cases, dict):
        problems.append("review.test_cases is missing")
        return
    pos, neg = cases.get("positive"), cases.get("negative")
    if not isinstance(pos, list) or len(pos) != 5:
        problems.append("review.test_cases.positive must have exactly 5 cases (found %s)"
                        % (len(pos) if isinstance(pos, list) else "none"))
    else:
        for n, c in enumerate(pos, 1):
            for k in ("description", "prompt", "tools_triggered", "expected_behavior"):
                if not (isinstance(c, dict) and isinstance(c.get(k), str) and c[k].strip()):
                    problems.append("positive test case %d is missing %s" % (n, k))
    if not isinstance(neg, list) or len(neg) != 3:
        problems.append("review.test_cases.negative must have exactly 3 cases (found %s)"
                        % (len(neg) if isinstance(neg, list) else "none"))
    else:
        for n, c in enumerate(neg, 1):
            for k in ("description", "prompt"):
                if not (isinstance(c, dict) and isinstance(c.get(k), str) and c[k].strip()):
                    problems.append("negative test case %d is missing %s" % (n, k))
    url = review.get("demo_recording_url")
    if isinstance(url, str) and "example.com" in url:
        warnings.append("review.demo_recording_url is still a placeholder (%s)" % url)


def _check_auth(auth_doc, mcp, problems):
    if auth_doc is None:
        return
    server = auth_doc.get("server")
    auth = auth_doc.get("auth")
    if not isinstance(server, str) or not server:
        problems.append("%s needs a non-empty server name" % AUTH_FILE)
    if not isinstance(auth, dict):
        problems.append("%s needs an auth object" % AUTH_FILE)
        return
    if auth.get("type") != "oauth":
        problems.append('%s: auth.type must be "oauth"' % AUTH_FILE)
    for k in ("authorizationUrl", "tokenUrl", "registrationUrl"):
        if not _is_https(auth.get(k)):
            problems.append("%s: auth.%s must be an HTTPS URL" % (AUTH_FILE, k))
    client = auth.get("client")
    if not isinstance(client, dict) or client.get("mode") != "dcr":
        problems.append('%s: auth.client.mode must be "dcr"' % AUTH_FILE)
    scopes = auth.get("baseScopes")
    if not isinstance(scopes, list) or not scopes or not all(isinstance(s, str) and s for s in scopes):
        problems.append("%s: auth.baseScopes must be a non-empty list of strings" % AUTH_FILE)
    if mcp is not None and isinstance(server, str):
        servers = mcp.get("mcpServers")
        if not isinstance(servers, dict) or not isinstance(servers.get(server), dict):
            problems.append("%s has no %s server entry to attach the OAuth block to" % (MCP_FILE, server))


def _walk(base):
    """Yield (posix path relative to base's parent, Path) for every entry, links included."""
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        dirnames.sort()
        for name in sorted(dirnames + filenames):
            full = Path(dirpath) / name
            yield full.relative_to(base.parent).as_posix(), full


def _check_trees(root, problems):
    skills = root / "skills"
    if not skills.is_dir():
        problems.append("skills/ is missing")
    else:
        for sd in sorted(p for p in skills.iterdir() if p.is_dir() and not p.is_symlink()):
            if not (sd / "SKILL.md").is_file():
                problems.append("skills/%s has no SKILL.md" % sd.name)
    for tree in TREES:
        base = root / tree
        if not base.is_dir():
            continue
        for rel, full in _walk(base):
            segs = rel.split("/")
            if full.is_symlink():
                problems.append("%s is a symlink (only regular files are allowed)" % rel)
            elif full.is_file():
                pass
            elif not full.is_dir():
                problems.append("%s is not a regular file" % rel)
            for seg in segs:
                if seg in EXCLUDED_SEGMENTS:
                    problems.append("%s has a path segment named %s, which must not ship" % (rel, seg))
                    break
            if len(segs) > MAX_SEGMENTS:
                problems.append("%s has more than %d path segments" % (rel, MAX_SEGMENTS))


def collect_problems(root, warnings=None):
    """Return every problem with the source tree; warnings (a list) get the soft ones."""
    root = Path(root)
    problems = []
    warnings = warnings if warnings is not None else []
    codex = _load_json(root / CODEX_MANIFEST, CODEX_MANIFEST, problems)
    claude = _load_json(root / CLAUDE_MANIFEST, CLAUDE_MANIFEST, problems)
    mcp = _load_json(root / MCP_FILE, MCP_FILE, problems)
    auth_doc = _load_json(root / AUTH_FILE, AUTH_FILE, problems)

    if codex is not None:
        version = codex.get("version")
        if not (isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+", version)):
            problems.append("%s version must look like 1.2.3 (found %r)" % (CODEX_MANIFEST, version))
        if claude is not None and claude.get("version") != version:
            problems.append("manifest versions differ: Claude %r, Codex %r" % (claude.get("version"), version))
        if "hooks" in codex:
            problems.append("%s must not have a hooks key (OpenAI does not accept plugins with hooks)" % CODEX_MANIFEST)
        iface = codex.get("interface")
        if not isinstance(iface, dict):
            problems.append("%s has no interface object" % CODEX_MANIFEST)
            iface = {}
        for k in REQUIRED_INTERFACE:
            if not _nonempty(iface.get(k)):
                problems.append("interface.%s is missing or empty" % k)
        _check_text_limits(codex, iface, problems)
        for field in ("logo", "composerIcon"):
            if _nonempty(iface.get(field)):
                _check_image(root, iface[field], field, problems)
        _check_review(codex, problems, warnings)

    _check_auth(auth_doc, mcp, problems)
    _check_trees(root, problems)
    for f in ROOT_FILES:
        if not (root / f).is_file():
            problems.append("%s is missing" % f)
    return problems


def _members(root, mcp_bytes):
    """Sorted (archive name, bytes) pairs of the package."""
    out = {
        CODEX_MANIFEST: (root / CODEX_MANIFEST).read_bytes(),
        MCP_FILE: mcp_bytes,
    }
    for f in ROOT_FILES:
        out[f] = (root / f).read_bytes()
    for tree in TREES:
        base = root / tree
        if not base.is_dir():
            continue
        for rel, full in _walk(base):
            if full.is_file() and not full.is_symlink():
                out[rel] = full.read_bytes()
    return sorted(out.items())


def _inject_auth(root):
    mcp = json.loads((root / MCP_FILE).read_text(encoding="utf-8"))
    doc = json.loads((root / AUTH_FILE).read_text(encoding="utf-8"))
    entry = mcp["mcpServers"][doc["server"]]
    ext = entry.setdefault("extensions", {})
    ext.setdefault("com.openai", {})["auth"] = doc["auth"]
    return (json.dumps(mcp, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def check_zip(zip_path):
    """Re-open the written ZIP and return its problems."""
    problems = []
    zp = Path(zip_path)
    if zp.stat().st_size > MAX_ZIP_BYTES:
        problems.append("ZIP is larger than 100 MB")
    try:
        with zipfile.ZipFile(zp) as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ENTRIES:
                problems.append("ZIP has more than %d entries (%d)" % (MAX_ENTRIES, len(infos)))
            if sum(i.file_size for i in infos) > MAX_UNCOMPRESSED:
                problems.append("ZIP is larger than 512 MiB uncompressed")
            names = [i.filename for i in infos]
            for i in infos:
                n = i.filename
                segs = n.split("/")
                if n.endswith("/") or "\\" in n or n.startswith("/") or ".." in segs:
                    problems.append("ZIP member %r is not a plain relative file path" % n)
                    continue
                if (i.external_attr >> 16) & 0o170000 not in (0, 0o100000):
                    problems.append("ZIP member %s is not a regular file" % n)
                if len(segs) > MAX_SEGMENTS:
                    problems.append("ZIP member %s has more than %d path segments" % (n, MAX_SEGMENTS))
                bad = [s for s in segs if s in EXCLUDED_SEGMENTS]
                if bad:
                    problems.append("ZIP member %s has a path segment named %s" % (n, bad[0]))
                elif n not in ALLOWED_FILES and segs[0] not in TREES:
                    problems.append("ZIP member %s is not part of the allowed package layout" % n)
            for required in sorted(ALLOWED_FILES):
                if required not in names:
                    problems.append("ZIP is missing %s" % required)
            if len(set(names)) != len(names):
                problems.append("ZIP has duplicate members")
            for name in (CODEX_MANIFEST, MCP_FILE):
                if name in names:
                    try:
                        if not isinstance(json.loads(zf.read(name).decode("utf-8")), dict):
                            problems.append("packaged %s is not a JSON object" % name)
                    except ValueError as exc:
                        problems.append("packaged %s is not valid JSON (%s)" % (name, exc))
            if MCP_FILE in names and not problems:
                try:
                    doc = json.loads(zf.read(MCP_FILE).decode("utf-8"))
                    auth = doc["mcpServers"][SERVER]["extensions"]["com.openai"]["auth"]
                    if auth.get("type") != "oauth":
                        raise KeyError("type")
                except (KeyError, TypeError, AttributeError, ValueError):
                    problems.append("packaged %s has no OAuth block for %s" % (MCP_FILE, SERVER))
    except zipfile.BadZipFile as exc:
        problems.append("ZIP cannot be read (%s)" % exc)
    return problems


def build(root, out_dir, warnings=None):
    """Build the package and return the ZIP path; raise BuildError listing every problem."""
    root = Path(root).resolve()
    warnings = warnings if warnings is not None else []
    problems = collect_problems(root, warnings)
    if problems:
        raise BuildError(problems)
    version = json.loads((root / CODEX_MANIFEST).read_text(encoding="utf-8"))["version"]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / ("rocksoft-koda-openai-%s.zip" % version)
    try:
        members = _members(root, _inject_auth(root))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, data in members:
                info = zipfile.ZipInfo(name, FIXED_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                zf.writestr(info, data)
        post = check_zip(zip_path)
    except Exception:
        zip_path.unlink(missing_ok=True)
        raise
    if post:
        zip_path.unlink(missing_ok=True)
        raise BuildError(post)
    return zip_path


def main(argv=None):
    default_root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Build the OpenAI Plugin Directory package.")
    ap.add_argument("--root", default=str(default_root), help="plugin repository root")
    ap.add_argument("--out-dir", default=None, help="output directory (default <root>/dist)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    out_dir = Path(args.out_dir) if args.out_dir else root / "dist"
    warnings = []
    try:
        path = build(root, out_dir, warnings)
    except BuildError as exc:
        for w in warnings:
            print("warning: " + w, file=sys.stderr)
        print(format_problems(exc.problems), file=sys.stderr)
        return 1
    for w in warnings:
        print("warning: " + w, file=sys.stderr)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
