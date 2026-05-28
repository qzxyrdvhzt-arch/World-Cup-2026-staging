#!/usr/bin/env python3
"""
Sprint 20 / pre-domain prep: swap the canonical domain string across every
live surface in the WC 2026 repo.

Built domain-as-variable so the same script handles any future re-cut:
default swaps copa2026.news -> copa26.news, but pass --old / --new for any
other before/after pair.

Scans (the live-surface allowlist):
  - index.html
  - the single named current-stable file (via --version)
  - teams/*.html
  - stadiums/*.html
  - articles/*.html
  - library/articles/*.html
  - legal/*.html
  - sitemap.xml
  - robots.txt

Skips (intentionally):
  - All other world_cup_v*.html (frozen baselines stay frozen)
  - CLAUDE.md, SESSION_SUMMARY.md, README.md, anything under docs/, scripts/,
    .git/, .github/, .githooks/, mockups/, library/README, legal/README
    -> documentation references stay as documentation, not site URLs

Operation:
  - Plain literal substring replace. No regex weirdness on the domain itself.
  - Idempotent: re-running after a full pass finds nothing to swap.

Usage:
  python3 scripts/swap_domain.py --version world_cup_v7.0.1.html --dry-run
  python3 scripts/swap_domain.py --version world_cup_v7.0.1.html
  python3 scripts/swap_domain.py --version world_cup_v7.0.1.html \\
                                 --old copa2026.news --new copa26.news
  python3 scripts/swap_domain.py --version world_cup_v7.0.1.html --check-only
"""
import argparse
import sys
from pathlib import Path


def gather_targets(repo_root: Path, version_file: str) -> list[Path]:
    targets: list[Path] = []

    # Single-file targets
    for name in ("index.html", version_file, "sitemap.xml", "robots.txt"):
        p = repo_root / name
        if p.exists():
            targets.append(p)
        else:
            print(f"!! missing single-file target: {name}", file=sys.stderr)

    # Glob targets
    for subdir in ("teams", "stadiums", "articles", "library/articles", "legal"):
        d = repo_root / subdir
        if not d.is_dir():
            print(f"!! missing directory: {subdir}", file=sys.stderr)
            continue
        targets.extend(sorted(d.glob("*.html")))

    return targets


def swap_one(path: Path, old: str, new: str, dry_run: bool) -> int:
    """Return the number of occurrences replaced (0 if none)."""
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count == 0:
        return 0
    new_text = text.replace(old, new)
    if not dry_run:
        path.write_text(new_text, encoding="utf-8")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Domain swap across live WC surfaces. Idempotent."
    )
    parser.add_argument("--version", required=True,
                        help="The current-stable HTML filename (e.g. world_cup_v7.0.1.html). "
                             "Frozen baselines other than this one are skipped.")
    parser.add_argument("--old", default="copa2026.news",
                        help="String to find. Default: copa2026.news")
    parser.add_argument("--new", default="copa26.news",
                        help="String to replace with. Default: copa26.news")
    parser.add_argument("--dry-run", action="store_true",
                        help="Report changes without writing files.")
    parser.add_argument("--check-only", action="store_true",
                        help="Exit 1 if any target still contains --old.")
    args = parser.parse_args()

    if args.old == args.new:
        sys.exit("!! --old and --new are identical; nothing to do.")

    repo_root = Path(__file__).resolve().parent.parent
    targets = gather_targets(repo_root, args.version)

    print(f"Repo root: {repo_root}")
    print(f"Targets:   {len(targets)} files")
    print(f"Swap:      {args.old!r} -> {args.new!r}")
    print()

    if args.check_only:
        offenders = []
        for p in targets:
            if args.old in p.read_text(encoding="utf-8"):
                offenders.append(p.relative_to(repo_root))
        if offenders:
            print(f"!! {len(offenders)} files still contain {args.old!r}:")
            for o in offenders[:15]:
                print(f"   {o}")
            if len(offenders) > 15:
                print(f"   ... and {len(offenders) - 15} more")
            sys.exit(1)
        print(f"OK: no occurrences of {args.old!r} in any live surface.")
        return

    total_replacements = 0
    files_touched = 0
    for p in targets:
        n = swap_one(p, args.old, args.new, args.dry_run)
        if n:
            total_replacements += n
            files_touched += 1
            rel = p.relative_to(repo_root)
            tag = "[dry]" if args.dry_run else "[ok ]"
            print(f"  {tag} {n:>3} occ  {rel}")

    print()
    print(f"{'DRY RUN' if args.dry_run else 'WROTE'}: "
          f"{files_touched} files touched, {total_replacements} total replacements "
          f"({len(targets) - files_touched} files had no occurrences).")


if __name__ == "__main__":
    main()
