"""Regenera la lista de feeds de public/about.html a partir de feeds.json.

Sustituye lo que hay entre los marcadores FEEDS:START y FEEDS:END.
"""
import html
import json
import os
import re
import unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FEEDS = os.path.join(ROOT, "container", "lambda", "parser", "feeds.json")
ABOUT = os.path.join(ROOT, "public", "about.html")

START = "<!-- FEEDS:START -->"
END = "<!-- FEEDS:END -->"

# Categorías, en el mismo orden que la barra de secciones
SECTIONS = [("news", "News"), ("videos", "Videos"), ("releases", "Releases"), ("more", "More")]


def sortKey(feed):
    """Orden alfabético sin distinguir mayúsculas ni acentos ("é" va con la "e", no tras la "z")."""
    name = unicodedata.normalize("NFKD", feed["name"].casefold())
    return "".join(c for c in name if not unicodedata.combining(c))


def feedList():
    with open(FEEDS, encoding="utf-8") as f:
        languages = json.load(f)
    blocks = []
    for lang in languages.values():
        sections = []
        for key, label in SECTIONS:
            feeds = lang["entries"].get(key, [])
            if not feeds:
                continue
            items = "".join(
                '<li>%s: <a href="%s">%s</a></li>\n' % (html.escape(f["name"]), html.escape(f["url"], quote=True), html.escape(f["url"]))
                for f in sorted(feeds, key=sortKey)
            )
            sections.append("<p><em>%s</em></p>\n<ul>\n%s</ul>\n" % (label, items))
        if sections:
            blocks.append("<p><strong>%s</strong></p>\n%s" % (html.escape(lang["langFull"]), "".join(sections)))
    return "<p>Feeds used:</p>\n" + "\n".join(blocks)


def main():
    with open(ABOUT, encoding="utf-8") as f:
        page = f.read()
    pattern = re.compile(re.escape(START) + ".*?" + re.escape(END), re.S)
    if not pattern.search(page):
        raise SystemExit("Markers %s / %s not found in %s" % (START, END, ABOUT))
    page = pattern.sub(lambda m: START + "\n" + feedList() + END, page)
    with open(ABOUT, "w", encoding="utf-8") as f:
        f.write(page)


if __name__ == "__main__":
    main()
