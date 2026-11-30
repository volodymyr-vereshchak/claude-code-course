#!/usr/bin/env python3
"""Собирает статический сайт курса в docs/ (для GitHub Pages).

    pip install markdown
    python tools/build_site.py

Уроки и README → HTML-страницы с оглавлением; ссылки на файлы проекта
(practice/, reference/) → на GitHub.
"""

from __future__ import annotations

import html
import posixpath
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
REPO_URL = "https://github.com/volodymyr-vereshchak/claude-code-course"
BLOB = f"{REPO_URL}/blob/main/"
TREE = f"{REPO_URL}/tree/main/"
TITLE = "Claude Code для разработчиков"
SUBTITLE = "Делегируй код агенту — отвечай за прод"

MODULES = [
    ("lessons/module-1-basics", "Модуль 1. Базовый workflow"),
    ("lessons/module-2-verification", "Модуль 2. Контур самопроверки"),
    ("lessons/module-3-team-and-prod", "Модуль 3. Команда, CI и прод"),
    ("lessons/module-4-legacy", "Модуль 4. Legacy-код"),
]
EXTRA = [  # (источник, имя страницы, заголовок в меню)
    ("practice/README.md", "practice.html", "Учебный проект"),
    ("reference/README.md", "reference.html", "Эталонные решения"),
]


def page_name(src: str) -> str:
    if src == "README.md":
        return "index.html"
    for s, name, _ in EXTRA:
        if s == src:
            return name
    return Path(src).stem + ".html"


def collect() -> tuple[list[tuple[str, str, list[tuple[str, str]]]], list[str]]:
    groups, order = [], ["README.md"]
    for folder, title in MODULES:
        items = []
        for md in sorted((ROOT / folder).glob("*.md")):
            rel = md.relative_to(ROOT).as_posix()
            first = md.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
            items.append((rel, first))
            order.append(rel)
        groups.append((folder, title, items))
    order += [s for s, _, _ in EXTRA]
    return groups, order


def rewrite_links(body: str, src: str, pages: set[str]) -> str:
    base = posixpath.dirname(src)

    def fix(m: re.Match[str]) -> str:
        url = m.group(2)
        if re.match(r"^(https?:|mailto:|#)", url):
            if url.startswith("http"):
                return f'{m.group(1)}"{url}" target="_blank" rel="noopener"'
            return m.group(0)
        path, _, anchor = url.partition("#")
        target = posixpath.normpath(posixpath.join(base, path))
        if target in pages:
            new = page_name(target) + (f"#{anchor}" if anchor else "")
        elif (ROOT / target).is_dir():
            new = TREE + target
        else:
            new = BLOB + target
        ext = "" if target in pages else ' target="_blank" rel="noopener"'
        return f'{m.group(1)}"{new}"{ext}'

    return re.sub(r'(href=)"([^"]+)"', fix, body)


def add_checklists(body: str, key: str) -> str:
    """«- [ ] …» → чекбоксы, состояние хранится в localStorage."""
    n = 0

    def box(m: re.Match[str]) -> str:
        nonlocal n
        n += 1
        checked = " checked" if m.group(1).lower() == "x" else ""
        return (
            f'<li class="task"><label><input type="checkbox" data-key="{key}:{n}"{checked}> '
        )

    body = re.sub(r"<li>\[([ xX])\]\s*", box, body)
    return body.replace('<li class="task"><label>', '<li class="task"><label>', -1)


def close_labels(body: str) -> str:
    return re.sub(r'(<li class="task"><label>.*?)(</li>)', r"\1</label>\2", body, flags=re.S)


def sidebar(groups, current: str) -> str:
    def link(src: str, text: str) -> str:
        cls = ' class="active"' if src == current else ""
        num = ""
        m = re.match(r"(\d\d)\.\s*(.*)", text)
        if m:
            num, text = f'<span class="num">{m.group(1)}</span>', m.group(2)
        done = f'<span class="done" data-page="{page_name(src)}"></span>'
        return f'<li><a href="{page_name(src)}"{cls}>{num}{html.escape(text)}{done}</a></li>'

    parts = ['<ul>', link("README.md", "О курсе")]
    for s, _, label in EXTRA:
        parts.append(link(s, label))
    parts.append("</ul>")
    for _, title, items in groups:
        parts.append(f'<div class="mod">{html.escape(title)}</div><ul>')
        parts += [link(s, t) for s, t in items]
        parts.append("</ul>")
    return "\n".join(parts)


TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="style.css">
<script>try{{if(localStorage.getItem("ccc:sidebar")==="hidden")document.documentElement.classList.add("sb-hidden")}}catch(e){{}}</script>
<script defer src="app.js"></script>
</head>
<body>
<input type="checkbox" id="menu-toggle">
<label for="menu-toggle" class="menu-btn" title="Оглавление">☰</label>
<button class="sb-toggle" type="button" title="Скрыть / показать панель"></button>
<aside class="sidebar">
  <a class="book-title" href="index.html">{site}</a>
  <div class="book-sub">{sub}</div>
  <div class="progress"><div class="bar"><span></span></div><small></small></div>
  <nav class="toc">{nav}</nav>
</aside>
<main>
<article data-page="{page}">
{body}
</article>
<nav class="pager">{prev}{next}</nav>
</main>
</body>
</html>
"""


def main() -> None:
    groups, order = collect()
    pages = set(order)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for asset in ("style.css", "app.js"):
        shutil.copy(ROOT / "tools" / "site" / asset, OUT / asset)
    (OUT / ".nojekyll").write_text("")

    titles = {"README.md": "О курсе"}
    for _, _, items in groups:
        titles.update(dict(items))
    titles.update({s: label for s, _, label in EXTRA})

    for i, src in enumerate(order):
        text = (ROOT / src).read_text(encoding="utf-8")
        md = markdown.Markdown(extensions=["tables", "fenced_code", "md_in_html", "toc", "sane_lists"])
        body = md.convert(text)
        body = rewrite_links(body, src, pages)
        body = close_labels(add_checklists(body, page_name(src)))
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        title = re.sub("<[^>]+>", "", h1.group(1)) if h1 else TITLE

        prev = next_ = ""
        if i > 0:
            p = order[i - 1]
            prev = f'<a class="prev" href="{page_name(p)}">← {html.escape(titles[p])}</a>'
        if i < len(order) - 1:
            n = order[i + 1]
            next_ = f'<a class="next" href="{page_name(n)}">{html.escape(titles[n])} →</a>'

        (OUT / page_name(src)).write_text(
            TEMPLATE.format(
                title=html.escape(f"{title} — {TITLE}" if src != "README.md" else TITLE),
                site=TITLE,
                sub=SUBTITLE,
                nav=sidebar(groups, src),
                page=page_name(src),
                body=body,
                prev=prev,
                next=next_,
            ),
            encoding="utf-8",
        )
    print(f"OK: {len(order)} страниц → {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
