"""src/ と docs/data/works.csv から、公開用の docs/*.html と sitemap.xml を生成する。

使い方: python build.py (標準ライブラリのみ)
"""
import base64
import csv
import re
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, DOCS = ROOT / "src", ROOT / "docs"
SITE = "https://profile.mini-hiori.info/"
NAME = "みーにと自己紹介"

# ファイル名, メニュー名, 公開URL, title, description
PAGES = [
    ("index.html", "ABOUT", SITE, NAME,
     "みーにの自己紹介です。作曲・音楽ゲーム・イラスト・エンジニアリングのことや、楽曲制作のご依頼について載せています。"),
    ("works.html", "WORKS", SITE + "works.html", f"works | {NAME}",
     "みーにの制作楽曲の一覧です。音楽ゲームへの収録曲、提供曲、アルバムなどを年ごとに載せています。"),
    ("links.html", "LINKS", SITE + "links.html", f"links | {NAME}",
     "みーにのSNS、YouTube、ニコニコ動画、pixiv、GitHubなどのリンク集です。"),
]


def link(url, text):
    return f'<a href="{escape(url)}">{escape(text)}</a>' if url else escape(text)


def render_song(row):
    lines = []
    if row["song_name"]:
        feat = f'(feat. {link(row["feat_url"], row["feat_name"])})' if row["feat_name"] else ""
        lines.append(f'<p>{escape(row["song_prefix"])}{link(row["song_url"], row["song_name"])}{feat}</p>')
    for note in ("note1", "note2"):
        if row[note]:
            lines.append(f'<p>{link(row[note + "_url"], row[note])}</p>')
    return lines


def render_works():
    """CSVの並び順のまま、年 → イベントの順にまとめる。"""
    years = {}
    with open(DOCS / "data/works.csv", encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            row = {key: (value or "").strip() for key, value in raw.items()}
            if row["year"]:
                events = years.setdefault(row["year"], {})
                events.setdefault((row["event_name"], row["event_url"]), []).append(row)

    out = ["<h2>works</h2>", '<nav class="year-nav" aria-label="年別">']
    out += [f'  <a href="#y{escape(year)}">{escape(year)}</a>' for year in years]
    out.append("</nav>")
    for year, events in years.items():
        out += ['<section class="year">', f'  <h3 id="y{escape(year)}">{escape(year)}年</h3>', "  <ul>"]
        for (name, url), rows in events.items():
            out += ["    <li>", f"      <h4>{link(url, name)}</h4>"]
            out += [f"      {line}" for row in rows for line in render_song(row)]
            out.append("    </li>")
        out += ["  </ul>", "</section>"]
    return "\n".join(out)


def render_style():
    """通信を増やさないよう、CSSが参照するフォントを埋め込む。"""
    def embed(match):
        data = base64.b64encode((SRC / match[1]).read_bytes()).decode()
        return f'url("data:font/woff2;base64,{data}")'

    css = (SRC / "style.css").read_text(encoding="utf-8").strip()
    return re.sub(r'url\("(fonts/[^"]+)"\)', embed, css)


def render_page(filename, url, title, description):
    nav = []
    for name, label, *_ in PAGES:
        href = "./" if name == "index.html" else name
        current = ' aria-current="page"' if name == filename else ""
        nav.append(f'        <a href="{href}"{current}>{label}</a>')
    content = render_works() if filename == "works.html" else (SRC / "pages" / filename).read_text(encoding="utf-8")
    values = {
        "title": escape(title),
        "description": escape(description),
        "url": url,
        "style": render_style(),
        "nav": "\n".join(nav),
        "content": content.strip(),
    }
    layout = (SRC / "layout.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], layout)


def write_if_changed(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    print("updated:", path.relative_to(ROOT).as_posix())
    return True


def main():
    sitemap = DOCS / "sitemap.xml"
    old = sitemap.read_text(encoding="utf-8") if sitemap.exists() else ""
    lastmod = dict(re.findall(r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>", old))
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()

    entries = []
    for filename, _, url, title, description in PAGES:
        # 内容が変わったページだけ更新日を進める
        if write_if_changed(DOCS / filename, render_page(filename, url, title, description)) or url not in lastmod:
            lastmod[url] = today
        entries.append(f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{lastmod[url]}</lastmod>\n  </url>\n")
    write_if_changed(
        sitemap,
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(entries) + "</urlset>\n",
    )


if __name__ == "__main__":
    main()
