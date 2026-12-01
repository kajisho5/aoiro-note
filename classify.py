#!/usr/bin/env python3
"""aoiro-note 記事へのカテゴリ/タグ付与スクリプト。
使い方: python3 classify.py          -> ドライラン（対応表を表示）
        python3 classify.py --apply  -> フロントマターへ書き込み
対象: 本番 content/articles/*.md と キュー ~/workspace/aoiro-queue/[0-9]*.md
"""
import re, sys, pathlib

PROD = pathlib.Path.home() / "workspace/aoiro-note-prod/content/articles"
QUEUE = pathlib.Path.home() / "workspace/aoiro-queue"

CAT = {
    # 経費の付け方 (keihi)
    "haiso-keihi": "keihi", "inshoku-keihi": "keihi", "salon-keihi": "keihi",
    "kouji-keihi": "keihi", "web-keihi": "keihi", "writer-keihi": "keihi",
    "creator-keihi": "keihi", "ec-keihi": "keihi", "koshi-keihi": "keihi",
    "sejjutsu-keihi": "keihi", "kouri-keihi": "keihi", "zaitaku-keihi": "keihi",
    "keihi-kihon": "keihi", "keihi-handan": "keihi", "kaji-anbun": "keihi",
    "sharyo-hi": "keihi", "genka-shokyakku": "keihi", "fukugyo-keihi": "keihi",
    "ryoshusho-nakushita": "keihi",
    # 控除 (kojo)
    "fuyo-kojo": "kojo", "haigusha-kojo": "kojo", "hitori-oya-kojo": "kojo",
    "iryo-hi-kojo": "kojo", "seimei-hoken-kojo": "kojo", "shakai-hoken-kojo": "kojo",
    "zatsu-son-kojo": "kojo", "kifukin-kojo": "kojo", "kojo-ichiran": "kojo",
    "kojo-checklist": "kojo", "ideco-shomeisho": "kojo", "kyosai-ideco": "kojo",
    "furusato-nozei": "kojo", "iryo-shukei": "kojo",
    # 確定申告の手順 (shinkoku)
    "aoiro-kessansho": "shinkoku", "etax-hajimekata": "shinkoku",
    "fukugyo-shinkoku": "shinkoku", "hakushoku-uchiwake": "shinkoku",
    "kaigyo-1nenme-miss": "shinkoku", "kakutei-shinkoku-flow": "shinkoku",
    "kanpu-itsugo": "shinkoku", "nenmatsu-junbi": "shinkoku",
    "shiharai-chosho": "shinkoku", "shinkoku-daiichi": "shinkoku",
    "shinkoku-daini": "shinkoku", "shinkoku-hikae": "shinkoku",
    "shusei-shinkoku": "shinkoku", "tsuki-betsu-uriage": "shinkoku",
    "fukugyo-20man": "shinkoku", "nenmatsu-vs-kakutei": "shinkoku",
    "taishoku-shinkoku": "shinkoku", "shinkoku-mochimono": "shinkoku",
    "shinkoku-saishu-check": "shinkoku", "shinkoku-ato": "shinkoku",
    "rainen-shikumi": "shinkoku",
    # 開業・事業運営 (kaigyo)
    "aoiro-kirikae": "kaigyo", "aoiro-shinkoku-guide": "kaigyo",
    "kaigyo-todoke-guide": "kaigyo", "invoice-toroku-handan": "kaigyo",
    "jigyo-koza": "kaigyo", "seikyusho-kakikata": "kaigyo",
    "urikake-kaishu": "kaigyo", "kakaku-neage": "kaigyo",
    "hojinka-line": "kaigyo", "hojinka-tetsuzuki": "kaigyo",
    "yakuin-hoshu": "kaigyo", "haigyo-tetsuzuki": "kaigyo",
    "jigyo-shokei": "kaigyo", "kazoku-senju": "kaigyo",
    "yago-kimekata": "kaigyo", "tempo-kyoka": "kaigyo",
    "fukugyo-dokuritsu": "kaigyo", "shikin-guri-hyo": "kaigyo",
    "gesshi-review": "kaigyo", "seikyu-cycle": "kaigyo",
    "shunyu-fuan": "kaigyo", "hojokin-sagashi": "kaigyo", "yushi-kihon": "kaigyo",
    # 税金と社会保険 (zeikin)
    "gaichu-gensen": "zeikin", "joto-shotoku": "zeikin", "juminzei": "zeikin",
    "kani-kazei": "zeikin", "kasan-zei": "zeikin", "kokuho": "zeikin",
    "nenkin-menjo": "zeikin", "nozei-chi": "zeikin", "nozei-houhou": "zeikin",
    "shohizei-todokede": "zeikin", "shotoku-10shurui": "zeikin",
    "yotei-nozei": "zeikin", "zatsu-shotoku": "zeikin", "zeimu-chosa": "zeikin",
    "zeimusho-soudan": "zeikin", "zeirishi-irai": "zeikin",
    "fukugyo-juminzei": "zeikin", "invoice-keisan": "zeikin",
    "henpin-invoice": "zeikin", "invoice-keika": "zeikin",
    "shohizei-shinkoku": "zeikin", "menzei-ikou": "zeikin",
    "shohizei-chukan": "zeikin", "ryoshusho-invoice": "zeikin",
    "fuka-nenkin": "zeikin", "nenkin-kikin": "zeikin", "kokuho-keigen": "zeikin",
    "koyo-hoken-nai": "zeikin", "rosai-tokubetsu": "zeikin",
    "shobyo-sonae": "zeikin", "sansen-menjo": "zeikin", "kaigo-hoken": "zeikin",
    "shikin-calendar": "zeikin", "zeikin-tsumitate": "zeikin",
    # 会計ソフトと帳簿 (software)
    "denchoho": "software", "freee-mf-yayoi-hikaku": "software",
    "freee-muse-automation": "software", "genkin-kiroku": "software",
    "jidou-shiwake-rules": "software", "ryoshusho-seiri": "software",
    "fukushiki-boki": "software", "shiwake-rei": "software",
    "kamoku-rule": "software", "gesshi-routine": "software",
    "cloud-vs-install": "software", "kaikei-app": "software",
    "shorui-hokan": "software", "urikake-choubo": "software",
    "zeikomi-zeinuki": "software", "tatekae-seisan": "software",
}

PROF_TAGS = {
    "haiso-keihi": "配送ドライバー", "inshoku-keihi": "飲食店",
    "salon-keihi": "美容師", "kouji-keihi": "建設業",
    "web-keihi": "Web・エンジニア", "writer-keihi": "ライター",
    "creator-keihi": "クリエイター", "ec-keihi": "ネットショップ",
    "koshi-keihi": "講師・コンサル", "sejjutsu-keihi": "整体・治療院",
    "kouri-keihi": "小売店", "zaitaku-keihi": "在宅ワーク",
}

def tags_for(slug, title):
    tags = []
    if slug in PROF_TAGS:
        tags.append(PROF_TAGS[slug])
    if slug.startswith("fukugyo") or slug in ("fukugyo-shinkoku",):
        tags.append("副業")
    if "invoice" in slug or slug in ("ryoshusho-invoice",):
        tags.append("インボイス")
    if any(k in slug for k in ("shohizei", "kazei", "menzei", "zeikomi")):
        tags.append("消費税")
    if "etax" in slug:
        tags.append("e-Tax")
    if "hojinka" in slug or slug == "yakuin-hoshu":
        tags.append("法人化")
    if slug in ("freee-mf-yayoi-hikaku", "freee-muse-automation"):
        tags.append("freee")
    if slug == "freee-mf-yayoi-hikaku":
        tags += ["マネーフォワード", "弥生"]
    if "kokuho" in slug:
        tags.append("国民健康保険")
    if "nenkin" in slug:
        tags.append("国民年金")
    if slug in ("aoiro-shinkoku-guide", "aoiro-kirikae", "aoiro-kessansho"):
        tags.append("青色申告")
    if slug == "hakushoku-uchiwake":
        tags.append("白色申告")
    # 重複除去・最大3つ
    seen, out = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t); out.append(t)
    return out[:3]

def slug_of(path):
    name = path.name[:-3]  # .md
    return re.sub(r"^\d+-", "", name)

def process(path, apply):
    slug = slug_of(path)
    if slug not in CAT:
        return (slug, None, None, "NO-CATEGORY")
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return (slug, CAT[slug], None, "NO-FRONTMATTER")
    fm = m.group(1)
    title_m = re.search(r'^title:\s*"?([^"\n]+)"?\s*$', fm, re.M)
    title = title_m.group(1) if title_m else ""
    tags = tags_for(slug, title)
    if apply:
        fm_new = fm
        # 旧 tag 行を除去
        fm_new = re.sub(r'^tag:.*\n', '', fm_new, flags=re.M)
        # categories / tags を挿入（title の直後あたり=先頭に置く）
        lines = []
        lines.append(f'categories: ["{CAT[slug]}"]')
        if tags:
            lines.append("tags: [" + ", ".join(f'"{t}"' for t in tags) + "]")
        fm_new = fm_new.rstrip("\n") + "\n" + "\n".join(lines)
        # 署名を統一
        fm_new = re.sub(r'^authorline:.*$', 'authorline: "梶山 翔悟"', fm_new, flags=re.M)
        path.write_text(text[:m.start(1)] + fm_new + text[m.end(1):], encoding="utf-8")
    return (slug, CAT[slug], tags, "OK")

def main():
    apply = "--apply" in sys.argv
    files = sorted(PROD.glob("*.md")) + sorted(QUEUE.glob("[0-9]*.md"))
    files = [f for f in files if f.name != "_index.md"]
    bad = 0
    counts = {}
    for f in files:
        slug, cat, tags, status = process(f, apply)
        if status != "OK":
            print(f"!! {f.name}: {status}"); bad += 1; continue
        counts[cat] = counts.get(cat, 0) + 1
        print(f"{slug:28s} {cat:9s} {tags}")
    print("\nカテゴリ別件数:", counts, "| 合計:", sum(counts.values()), "| 問題:", bad)

if __name__ == "__main__":
    main()
