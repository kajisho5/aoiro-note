"""トップの帯の図と、共有画像の下地のSVGを作る。色や形を変えたときだけ手で動かす。

使い方: python3 tools/flow.py
出力: layouts/partials/flow-pc.html, layouts/partials/flow-sp.html, assets/ogp/base.svg
"""
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLUE, PALE, LIGHT = "#1238DC", "#DCE5FF", "#8FA9FF"
VAR = {BLUE: "var(--ao)", PALE: "var(--pale)", LIGHT: "var(--light)"}


def fill(color):
    """端末のダークモードで色が切り替わるよう、CSSの変数を優先する。fill属性は変数を使えないブラウザ用"""
    return f'fill="{color}" style="fill:{VAR[color]}"'


def mix(a, b, t):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))


def turn(cx, cy, r, big, start, end, c0, c1, n=64, page=True):
    """帯が曲がりながら色が抜ける部分。細い扇形を少しずつ重ねて描く。pageは、ページの配色に合わせて色を変えるか"""
    def point(q, a):
        return f"{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}"

    sweep = 1 if end > start else 0
    out = ""
    for i in range(n):
        s = math.radians(start + (end - start) * i / n)
        e = math.radians(start + (end - start) * min(1, (i + 1.6) / n))
        t = i / (n - 1)
        t = t * t * (3 - 2 * t)
        style = f' style="fill:color-mix(in srgb,{VAR[c1]} {t * 100:.1f}%,{VAR[c0]})"' if page else ""
        out += (f'<path fill="{mix(c0, c1, t)}"{style} d="M{point(big, s)}A{big} {big} 0 0 {sweep} {point(big, e)}'
                f'L{point(r, e)}A{r} {r} 0 0 {1 - sweep} {point(r, s)}Z"/>')
    return out


def dots(name, bar, line):
    """控除がない場合の税金を示す点線。barの帯に重なる所だけ別の色で描き直す"""
    return (f'<path fill="none" stroke="{BLUE}" style="stroke:var(--link)" {line}/><clipPath id="{name}"><path d="{bar}"/></clipPath>'
            f'<path fill="none" stroke="{BLUE}" style="stroke:var(--bar-dot)" clip-path="url(#{name})" {line}/>')


PC = (
    f'<svg class="flow pc" viewBox="0 0 1440 720" aria-hidden="true"><path {fill(BLUE)} d="M0 0H1440V136H822V410H532V640H0Z"/>'
    f'<path {fill(LIGHT)} d="M820 136H1440V180H820Z"/>'
    + turn(530, 668, 28, 258, -90, 0, BLUE, PALE) + f'<path {fill(PALE)} d="M558 667H788V720H558Z"/>'
    + turn(820, 438, 28, 258, -90, 0, BLUE, PALE) + f'<path {fill(PALE)} d="M848 437H1078V720H848Z"/>'
    + dots("bar", "M820 136H1440V180H820Z", 'stroke-width="2.6" stroke-dasharray="1 9" stroke-linecap="round" d="M822 137A302 302 0 0 1 1122 438V720"') + "</svg>"
)
SP = (
    f'<svg viewBox="0 0 390 590" aria-hidden="true"><path {fill(BLUE)} d="M0 -1H252V262H108V590H0Z"/><path {fill(BLUE)} d="M0 -1H390V22H0Z"/>'
    + turn(414, 20, 24, 164, 180, 90, BLUE, PALE)
    + turn(274, 260, 24, 143, 180, 90, BLUE, PALE) + f'<path {fill(PALE)} d="M273 284H390V403H273Z"/>'
    f'<path {fill(LIGHT)} d="M107 261H131V590H107Z"/>'
    + dots("bar-sp", "M107 261H131V590H107Z", 'stroke-width="2.2" stroke-dasharray="1 7" stroke-linecap="round" d="M108 262A167 167 0 0 0 274 428H390"') + "</svg>"
)


def base():
    """共有画像の下地。左の青い面に題名を書き込む"""
    logo = (ROOT / "assets/logo/lockup-white.svg").read_text()
    inner = logo[logo.index(">") + 1:logo.rindex("</svg>")]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><path fill="#fff" d="M0 0H1200V630H0Z"/>'
        f'<path fill="{BLUE}" d="M0 0H1200V150H790V545H0Z"/>'
        + turn(788, 575, 30, 425, -90, 0, BLUE, PALE, page=False) + f'<path fill="{PALE}" d="M818 574H1213V630H818Z"/>'
        f'<g transform="translate(56 50) scale(.2422)">{inner}</g></svg>'
    )


if __name__ == "__main__":
    (ROOT / "layouts/partials/flow-pc.html").write_text("{{/* tools/flow.py で生成 */}}" + PC + "\n")
    (ROOT / "layouts/partials/flow-sp.html").write_text("{{/* tools/flow.py で生成 */}}" + SP + "\n")
    (ROOT / "assets/ogp/base.svg").write_text(base() + "\n")
