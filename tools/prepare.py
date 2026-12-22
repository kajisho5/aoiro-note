"""公開の前に、記事の内容から次の2つを作る。

- assets/gen/heading.woff2 … 見出しに使う文字だけに絞った書体
- static/ogp/<記事>.png     … SNSで記事が共有されたときの画像
"""
import pathlib
import re
import shutil
from concurrent.futures import ProcessPoolExecutor

import budoux
from fontTools import subset
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "assets/fonts/LINESeedJP-ExtraBold.ttf"
WORDS = budoux.load_default_japanese_parser()
NO_HEAD = "、。，．・：；？！）」』】〉》ーぁぃぅぇぉっゃゅょァィゥェォッャュョ々％円%)]"  # 行の先頭に置かない文字


def front(text, key):
    m = re.search(rf'^{key}:\s*(.+?)\s*$', text.split("---", 2)[1], re.M)
    return m[1].strip("\"'") if m else ""


# ---------------------------------------------------------------- 書体

def heading_font():
    """見出し、ボタン、画面の文言に出てくる文字を集めて書体を絞り込む"""
    chars = {chr(c) for c in range(0x20, 0x7F)}
    for path in (ROOT / "content").rglob("*.md"):
        text = path.read_text()
        chars.update(text.split("---", 2)[1])
        for line in text.splitlines():
            if line.startswith("#") or re.search(r"<(strong|a |th|div)", line) or line.startswith("|"):
                chars.update(line)
    for folder in ("layouts", "data"):
        for path in (ROOT / folder).rglob("*"):
            if path.suffix in (".html", ".yaml") and not path.name.startswith("flow-"):
                chars.update(path.read_text())
    chars.update((ROOT / "hugo.toml").read_text())
    chars = {c for c in chars if c.isprintable()}
    options = subset.Options(flavor="woff2", layout_features=["kern", "palt", "liga", "locl", "ccmp"], hinting=False)
    font = subset.load_font(str(FONT), options)
    missing = sorted(c for c in chars if ord(c) not in font.getBestCmap())
    tool = subset.Subsetter(options)
    tool.populate(text="".join(chars))
    tool.subset(font)
    out = ROOT / "assets/gen/heading.woff2"
    out.parent.mkdir(parents=True, exist_ok=True)
    subset.save_font(font, str(out), options)
    print(f"書体: {len(chars)}文字、{out.stat().st_size // 1024}KB" + (f"（書体に無い文字: {''.join(missing)}）" if missing else ""))


# ---------------------------------------------------------------- 共有画像

def font(size, cache={}):
    return cache.setdefault(size, ImageFont.truetype(str(FONT), size))


def pieces(text):
    """文節の区切りで分ける。区切り文字は前の文節に付ける"""
    out = []
    for piece in (p for w in WORDS.parse(text) for p in re.split(r"(?<=[：／・、。？！」])", w) if p):
        if out and piece[0] in NO_HEAD:
            out[-1] += piece
        else:
            out.append(piece)
    return out


def wrap(parts, size, width):
    """区切りの切れ目で折り返す。1つの区切りが幅を超えるときはNoneを返す"""
    lines = [""]
    for piece in parts:
        if font(size).getlength(piece.rstrip("、。")) > width:
            return None
        if font(size).getlength((lines[-1] + piece).rstrip("、。")) > width:
            lines.append(piece)
        else:
            lines[-1] += piece
    return lines


def balanced(parts, size, width):
    """行数を増やさずに、行の長さがそろう幅を探す"""
    best = wrap(parts, size, width)
    if not best:
        return best
    w = width
    while w > width * .4:
        w -= 12
        lines = wrap(parts, size, w)
        if not lines or len(lines) > len(best):
            break
        best = lines
    return best


def split_title(title):
    """題名を、大きく出す前半と小さく出す後半に分ける"""
    for mark, keep in (("：", ""), ("？", "？"), (" ", ""), ("　", "")):
        # 「する？しない？～」のように続くときは、最後の「？」で分ける
        head, found, tail = title.rpartition(mark) if mark == "？" else title.partition(mark)
        if found and len(head) >= 4 and len(tail) >= 6 and (mark == "：" or len(title) > 22):
            return head + keep, tail
    return title, ""


def layout(title):
    """枠に入るいちばん大きい文字の大きさを決める。文節で入らなければ1文字ずつ折り返す"""
    main, sub = split_title(title)
    for split in (pieces, list):
        for size in range(88, 27, -2):
            small = max(26, round(size * .42))
            big = balanced(split(main), size, 690)
            rest = balanced(split(sub), small, 700) if sub else []
            if big is None or rest is None or len(big) > (3 if sub else 4) or len(rest) > 3:
                continue
            height = len(big) * size * 1.3 + (24 + len(rest) * small * 1.5 if rest else 0)
            if height <= 350:
                return size, big, small, rest
    print(f"::warning::共有画像に題名が入りきりません: {title}")
    return 28, wrap(list(title), 28, 690)[:9], 26, []


def ogp_image(path):
    size, big, small, rest = layout(front(path.read_text(), "title"))
    image = Image.open(ROOT / "assets/ogp/base.png").convert("RGB")
    draw = ImageDraw.Draw(image)
    y = 156
    for line in big:
        draw.text((62, y), line, "#fff", font(size))
        y += size * 1.3
    y += 24
    for line in rest:
        draw.text((64, y), line, "#fff", font(small))
        y += small * 1.5
    image.quantize(256, dither=Image.Dither.NONE).save(ROOT / f"static/ogp/{path.stem}.png", optimize=True)


def ogp_images():
    folder = ROOT / "static/ogp"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    paths = [p for p in sorted((ROOT / "content/articles").glob("*.md")) if not p.name.startswith("_")]
    with ProcessPoolExecutor() as pool:
        list(pool.map(ogp_image, paths, chunksize=8))
    print(f"共有画像: {len(paths)}枚")


if __name__ == "__main__":
    heading_font()
    ogp_images()
