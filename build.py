"""ix09 site 1.1 builder.

Wraps every page in src/ with the shared header and footer and writes the
finished .html files next to this script (GitHub Pages serves the repo root).
Run: python build.py
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
import _settings as S  # noqa: E402

PAGES = ["index", "roles", "interview-guide", "retail-trader", "videos", "disclosure", "privacy"]
NAV = [("roles", "Roles"), ("interview-guide", "Interview guide"), ("videos", "Videos")]

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><div class="wrap"><a class="logo" href="index.html">ix09</a><nav>{nav}</nav></div></header>
<div class="notice"><div class="wrap">Independent guide, not affiliated with any hiring platform. We may get a referral reward if you sign up through our links. <a href="disclosure.html">Disclosure</a></div></div>
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap"><a href="disclosure.html">Disclosure</a><a href="privacy.html">Privacy</a><span>&copy; 2026 ix09</span></div></footer>
</body>
</html>
"""


def meta(text, key):
    m = re.search(r"<!--\s*" + key + r":\s*(.*?)\s*-->", text)
    if not m:
        raise SystemExit(f"missing {key} comment")
    return m.group(1)


def form_button():
    link = S.TRADER_FORM_LINK.strip()
    if link:
        return f'<a class="btn ghost" href="{html.escape(link)}" rel="noopener" target="_blank">Fill in the referral form</a>'
    return '<span class="btn off">Form coming soon</span>'


def build():
    for name in PAGES:
        raw = (SRC / f"{name}.html").read_text(encoding="utf-8")
        title = meta(raw, "title")
        desc = meta(raw, "desc")
        body = re.sub(r"<!--\s*(title|desc):.*?-->\n?", "", raw).strip()
        body = (body.replace("{{REF}}", html.escape(S.REFERRAL_LINK))
                    .replace("{{CHECKED}}", S.LAST_CHECKED)
                    .replace("{{FORM_BTN}}", form_button()))
        if "{{" in body:
            raise SystemExit(f"{name}: unknown placeholder left")
        on = ' class="on"'
        nav = "".join(
            f'<a href="{slug}.html"{on if slug == name else ""}>{label}</a>'
            for slug, label in NAV)
        full_title = f"ix09: {title}" if name == "index" else f"{title} | ix09"
        out = TEMPLATE.format(title=html.escape(full_title), desc=html.escape(desc), nav=nav, body=body)
        (ROOT / f"{name}.html").write_text(out, encoding="utf-8", newline="\n")
        print("built", name + ".html")


if __name__ == "__main__":
    build()
