"""public/ を公開前に確かめる。

止めるもの: 見た目や検索が全体で壊れる問題（終了コード1）
知らせるだけのもの: 1記事だけの問題。公開は続け、GitHub Actionsの画面に警告を出す
"""
import json
import pathlib
import re
import sys
import urllib.parse
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://aoiro-note.com"
errors, warnings = [], []


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.meta, self.h1, self.ld, self._ld = [], set(), {}, 0, [], False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        if tag == "h1":
            self.h1 += 1
        if tag == "meta":
            self.meta[a.get("property") or a.get("name")] = a.get("content")
        for key in ("href", "src", "data-index"):
            if a.get(key):
                self.links.append(a[key])
        self._ld = tag == "script" and a.get("type") == "application/ld+json"

    def handle_data(self, data):
        if self._ld:
            self.ld.append(data)

    def handle_endtag(self, tag):
        self._ld = False


def target(url, page):
    """サイト内のリンクなら、対応するファイルと#以降を返す"""
    url = urllib.parse.urljoin(f"{SITE}/{page.relative_to(PUBLIC).as_posix().removesuffix('index.html')}", url)
    if not url.startswith(SITE + "/"):
        return None
    part = urllib.parse.urlsplit(url)
    path = PUBLIC / urllib.parse.unquote(part.path).lstrip("/")
    return (path / "index.html" if part.path.endswith("/") else path), urllib.parse.unquote(part.fragment)


pages = {p: Page(p.read_text()) for p in PUBLIC.rglob("*.html") if p.name in ("index.html", "404.html") and "export-data" not in p.parts}
articles = [p for p in (ROOT / "content/articles").glob("*.md") if not p.name.startswith("_")]
categories = {p.name for p in (ROOT / "content/categories").iterdir() if p.is_dir()}

for article in articles:
    if not (PUBLIC / "articles" / article.stem / "index.html").exists():
        warnings.append(f"記事が出力されていません（日付が未来か、下書きになっています）: {article.name}")
    m = re.search(r'^categories:\s*\["?([\w-]+)', article.read_text(), re.M)
    if not m or m[1] not in categories:
        warnings.append(f"分類がないため、記事一覧の「そのほか」に入ります: {article.name}")

for path, page in pages.items():
    name = "/" + path.relative_to(PUBLIC).as_posix().removesuffix("index.html")
    if page.h1 != 1:
        warnings.append(f"大見出し（h1）が{page.h1}個あります: {name}")
    if not page.meta.get("description"):
        warnings.append(f"説明文がありません: {name}")
    try:
        for text in page.ld:
            json.loads(text)
        if not page.ld:
            errors.append(f"構造化データがありません: {name}")
    except ValueError as e:
        errors.append(f"構造化データが壊れています: {name}（{e}）")
    for url in [*page.links, page.meta.get("og:image") or ""]:
        found = target(url, path)
        if not found or "/cdn-cgi/" in url:
            continue
        file, mark = found
        if not file.exists():
            (errors if file.suffix in (".css", ".js", ".json", ".woff2", ".svg") else warnings).append(f"リンク先がありません: {name} → {url}")
        elif mark and file in pages and mark not in pages[file].ids:
            warnings.append(f"ページ内の移動先がありません: {name} → {url}")

for need in ("index.html", "404.html", "sitemap.xml", "robots.txt", "ads.txt", "_redirects", "ogp.png", "favicon.svg", "google0626e90b6e35666a.html", "export-data/index.html"):
    if not (PUBLIC / need).exists():
        errors.append(f"必要なファイルがありません: {need}")
if not list(PUBLIC.glob("gen/heading.*.woff2")):
    errors.append("見出しの書体が作られていません")

for text in sorted(set(warnings)):
    print(f"::warning::{text}")
for text in sorted(set(errors)):
    print(f"::error::{text}")
print(f"確認: {len(pages)}ページ、記事{len(articles)}本、エラー{len(set(errors))}件、警告{len(set(warnings))}件")
sys.exit(1 if errors else 0)
