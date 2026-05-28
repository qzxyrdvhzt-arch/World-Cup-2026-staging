#!/usr/bin/env python3
"""
Sprint 20 / pre-domain prep: inject Privacy + Cookies links into every
live page footer that doesn't already have them.

Targets:
- teams/*.html          (48 pages, <footer class="team-footer">)
- stadiums/*.html       (16 pages, <footer class="ws-foot">)
- articles/*.html       (1 live page,  <footer class="article-footer">)
- library/articles/*.html  (60 pages, <footer class="article-footer">)

Skips:
- legal/*.html (they're the targets, not the linkers)
- Anything that already contains the marker.

Conventions:
- Marker text "<!-- footer-legal-v1 -->" identifies a wired footer.
  Re-running the script is a no-op on already-wired files.
- Each subdirectory's relative path to /legal/ is computed from its depth.
- Inline styles only; no CSS injection. Page-local color tokens still apply
  via color:inherit on the <a> elements.

Usage:
  python3 scripts/patch_footer_legal_links.py --dry-run
  python3 scripts/patch_footer_legal_links.py
  python3 scripts/patch_footer_legal_links.py --check-only  (exit 1 if any unwired)
"""
import argparse
import re
import sys
from pathlib import Path

MARKER = "<!-- footer-legal-v1 -->"

# Path from each target dir to the /legal/ folder at repo root.
RELPATH = {
    "teams": "../legal",
    "stadiums": "../legal",
    "articles": "../legal",
    "library/articles": "../../legal",
}

# Footer class names we expect, by subdir. None means "any <footer>".
EXPECTED_CLASS = {
    "teams": "team-footer",
    "stadiums": "ws-foot",
    "articles": "article-footer",
    "library/articles": "article-footer",
}


def make_block(legal_path: str) -> str:
    """The HTML snippet to inject just before </footer>."""
    return (
        f'  {MARKER}\n'
        f'  <nav class="footer-legal" aria-label="Legal" '
        f'style="display:flex; gap:0.5rem; justify-content:center; align-items:center; '
        f'margin-top:0.7rem; font-size:0.78rem; color:var(--ink-muted, #5a6473);">\n'
        f'    <a href="{legal_path}/privacy.html" '
        f'style="color:inherit; text-decoration:underline;">Privacy</a>\n'
        f'    <span aria-hidden="true">&middot;</span>\n'
        f'    <a href="{legal_path}/cookies.html" '
        f'style="color:inherit; text-decoration:underline;">Cookies</a>\n'
        f'  </nav>\n'
    )


def gather_targets(repo_root: Path):
    targets = []
    for subdir, legal_path in RELPATH.items():
        d = repo_root / subdir
        if not d.is_dir():
            print(f"!! missing directory: {subdir}", file=sys.stderr)
            continue
        for f in sorted(d.glob("*.html")):
            targets.append((f, legal_path, EXPECTED_CLASS[subdir]))
    return targets


def patch_one(path: Path, legal_path: str, expected_class: str | None,
              dry_run: bool) -> str:
    """Return one of: 'skip-marker', 'no-footer', 'patched', 'class-mismatch'."""
    html = path.read_text(encoding="utf-8")

    if MARKER in html:
        return "skip-marker"

    # Find the last </footer> close — we inject just before it.
    # Use the last occurrence so we don't get fooled by a <footer> inside <main>.
    matches = list(re.finditer(r"</footer>", html))
    if not matches:
        return "no-footer"

    # Sanity check: find the matching opening <footer ...> just before this close
    # and verify its class includes what we expect (if specified).
    last_close = matches[-1]
    # Find the nearest preceding <footer ...>
    open_re = re.compile(r"<footer\b[^>]*>", re.IGNORECASE)
    opens = list(open_re.finditer(html, 0, last_close.start()))
    if not opens:
        return "no-footer"
    last_open = opens[-1]
    open_tag = last_open.group(0)

    if expected_class and f'class="{expected_class}"' not in open_tag \
            and f"class='{expected_class}'" not in open_tag \
            and expected_class not in open_tag:
        return f"class-mismatch:{open_tag[:60]}"

    block = make_block(legal_path)
    new_html = html[:last_close.start()] + block + html[last_close.start():]

    if not dry_run:
        path.write_text(new_html, encoding="utf-8")

    return "patched"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check-only", action="store_true",
                        help="Exit 1 if any target page is missing the marker.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    targets = gather_targets(repo_root)
    print(f"Repo root: {repo_root}")
    print(f"Targets:   {len(targets)} files\n")

    if args.check_only:
        missing = []
        for p, _, _ in targets:
            if MARKER not in p.read_text(encoding="utf-8"):
                missing.append(p.relative_to(repo_root))
        if missing:
            print(f"!! {len(missing)} files missing marker:")
            for m in missing[:10]:
                print(f"   {m}")
            if len(missing) > 10:
                print(f"   ... and {len(missing) - 10} more")
            sys.exit(1)
        print(f"OK: all {len(targets)} files carry the marker.")
        return

    counts = {"patched": 0, "skip-marker": 0, "no-footer": 0, "class-mismatch": 0}
    mismatches = []
    no_footers = []
    for p, legal_path, expected in targets:
        result = patch_one(p, legal_path, expected, args.dry_run)
        rel = p.relative_to(repo_root)
        if result == "patched":
            counts["patched"] += 1
            print(f"  {'[dry]' if args.dry_run else '[ok ]'} patched   {rel}")
        elif result == "skip-marker":
            counts["skip-marker"] += 1
        elif result == "no-footer":
            counts["no-footer"] += 1
            no_footers.append(rel)
        elif result.startswith("class-mismatch"):
            counts["class-mismatch"] += 1
            mismatches.append((rel, result))

    print(f"\n{'DRY RUN — no writes' if args.dry_run else 'WROTE'} {counts['patched']} files")
    print(f"Skipped (already wired): {counts['skip-marker']}")
    if counts["no-footer"]:
        print(f"!! No <footer> tag found in {counts['no-footer']} file(s):")
        for f in no_footers[:5]:
            print(f"   {f}")
    if counts["class-mismatch"]:
        print(f"!! Class mismatch in {counts['class-mismatch']} file(s):")
        for rel, why in mismatches[:5]:
            print(f"   {rel}  — {why}")


if __name__ == "__main__":
    main()
