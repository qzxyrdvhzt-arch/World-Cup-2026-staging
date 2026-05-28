"""
scripts/remove_sp_label.py — strip the <span class="sp-label"> apologetic header
from every staff-prediction block across all article files.

The label was internal editorial guidance ("a footnote, not the point") that
shouldn't appear in published copy. The wrapper .staff-prediction div + the
actual prediction text in .sp-text both stay. Only the label span is removed.

Variants in the wild (all match the single regex):
  Staff prediction · A footnote, not the point
  Staff prediction · Final standings · Footnote
  Pronóstico de la redacción · Una nota al pie, no el punto
  Palpite da redação · Uma nota de rodapé, não o ponto

Usage:
  python3 scripts/remove_sp_label.py                    # dry-run
  python3 scripts/remove_sp_label.py --apply            # actually write
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = [
    ROOT / 'articles',
    ROOT / 'articles' / 'es',
    ROOT / 'articles' / 'pt',
    ROOT / 'library' / 'articles',
]

# Match the full <span class="sp-label">...</span> element AND the surrounding
# whitespace (leading indentation + trailing newline) so we don't leave a
# blank line behind.
SP_LABEL_RE = re.compile(
    r'[ \t]*<span class="sp-label">.*?</span>\s*\n',
    re.DOTALL,
)

def process(path: Path, apply: bool) -> int:
    """Return number of label spans removed from this file."""
    html = path.read_text(encoding='utf-8')
    new_html, n = SP_LABEL_RE.subn('', html)
    if n and apply:
        path.write_text(new_html, encoding='utf-8')
    return n

def main():
    apply = '--apply' in sys.argv
    total_files = 0
    total_changes = 0
    for target in TARGETS:
        if not target.exists():
            continue
        for f in sorted(target.glob('*.html')):
            n = process(f, apply)
            if n:
                total_files += 1
                total_changes += n
                rel = f.relative_to(ROOT)
                action = 'WRITE' if apply else 'dry-run'
                print(f'  {action}  {rel}: {n} sp-label{"s" if n != 1 else ""} removed')
    print()
    print(f'TOTAL: {total_changes} label{"s" if total_changes != 1 else ""} across {total_files} file{"s" if total_files != 1 else ""}')
    if not apply:
        print('(dry-run — re-run with --apply to write changes)')

if __name__ == '__main__':
    main()
