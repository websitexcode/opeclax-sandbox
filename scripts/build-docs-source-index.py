#!/usr/bin/env python3
"""Build a safe, non-secret source inventory from the committed code.zip archive."""
import json, re, zipfile
from pathlib import Path, PurePosixPath

archive = Path("code.zip")
out = Path("dist/source-inventory.md")
if not archive.is_file():
    raise SystemExit("ERROR: code.zip is missing from repository root")
if not zipfile.is_zipfile(archive):
    raise SystemExit("ERROR: code.zip is not a valid ZIP archive")

with zipfile.ZipFile(archive) as zf:
    entries = [i for i in zf.infolist() if not i.is_dir()]
    bad = [i.filename for i in entries if PurePosixPath(i.filename).is_absolute() or ".." in PurePosixPath(i.filename).parts]
    if bad:
        raise SystemExit("ERROR: unsafe archive paths detected: " + ", ".join(bad[:5]))
    names = [i.filename for i in entries]
    manifests = []
    for info in entries:
        if PurePosixPath(info.filename).name == "package.json" and info.file_size < 1_000_000:
            try:
                data = json.loads(zf.read(info).decode("utf-8"))
                manifests.append((info.filename, data))
            except Exception:
                manifests.append((info.filename, None))
    route_hits = []
    route_pattern = re.compile(r"(?:\.get|\.post|\.put|\.patch|\.delete)\s*\(|createTRPCRouter|router\s*\(|procedure\s*=|\.query\s*\(|\.mutation\s*\(")
    for info in entries:
        suffix = PurePosixPath(info.filename).suffix.lower()
        if suffix not in {".ts", ".tsx", ".js", ".jsx"} or info.file_size > 500_000:
            continue
        try:
            source = zf.read(info).decode("utf-8", "ignore")
        except Exception:
            continue
        for line_no, line in enumerate(source.splitlines(), 1):
            if route_pattern.search(line):
                route_hits.append((info.filename, line_no, line.strip()[:180]))
                if len(route_hits) >= 250:
                    break
        if len(route_hits) >= 250:
            break

lines = [
    "# Generated source inventory", "",
    "> Generated in CI from the committed code.zip. Structural evidence only; this does not certify that every feature works.", "",
    "- Archive: code.zip",
    f"- Files in archive: {len(names)}",
    f"- Package manifests: {len(manifests)}",
    f"- Route/procedure source matches: {len(route_hits)}", "",
    "## Top-level paths", ""
]
roots = sorted({PurePosixPath(n).parts[0] for n in names if PurePosixPath(n).parts})
lines += [f"- {p}" for p in roots[:200]] or ["- No files found"]
lines += ["", "## Package manifests", ""]
if not manifests:
    lines.append("No package.json was found in the archive.")
for path, data in manifests:
    lines.append(f"### {path}")
    if data is None:
        lines.append("Manifest could not be parsed as JSON.")
        continue
    lines.append(f"- Name: {data.get('name', 'not declared')}")
    lines.append(f"- Version: {data.get('version', 'not declared')}")
    lines.append(f"- Package manager: {data.get('packageManager', 'not declared')}")
    scripts = data.get("scripts") or {}
    if scripts:
        lines.append("- Scripts:")
        lines.extend(f"  - {k}: {v}" for k, v in sorted(scripts.items()))
    deps = sorted(set((data.get("dependencies") or {}).keys()) | set((data.get("devDependencies") or {}).keys()))
    if deps:
        lines.append("- Direct dependencies: " + ", ".join(deps[:80]))
    lines.append("")
lines += ["## HTTP / tRPC route candidates", "", "Source-line matches for manual review, not a finalized API contract.", ""]
if route_hits:
    lines += [f"- {path}:{line} — {snippet}" for path, line, snippet in route_hits]
else:
    lines.append("No route/procedure pattern matched the current scan.")
lines += ["", "## Complete file path index", ""]
lines += [f"- {n}" for n in sorted(names)[:2500]]
if len(names) > 2500:
    lines.append(f"- {len(names) - 2500} additional paths omitted from this report.")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"PASS: inspected {len(names)} archive files; wrote {out}")
