"""Check local paths in inline Markdown links and images."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|([^\s)]+))")


def main():
    errors = []
    checked = 0
    for document in sorted(ROOT.rglob("*.md")):
        relative_document = document.relative_to(ROOT)
        if ".git" in relative_document.parts:
            continue
        for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
            for match in LINK.finditer(line):
                target = urlsplit(match.group(1) or match.group(2))
                if target.scheme or target.netloc or not target.path:
                    continue
                checked += 1
                path = (document.parent / unquote(target.path)).resolve()
                if not path.is_relative_to(ROOT) or not path.exists():
                    errors.append(f"{relative_document}:{number}: {target.path}")

    for error in errors:
        print(error)
    print(f"Проверено путей: {checked}. Ошибок: {len(errors)}.")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
