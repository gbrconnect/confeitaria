import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-confeitaria/274ae989-8f3d-5084-bbbf-3c31b86e8616/scratchpad")
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F = TTFont("/usr/share/fonts/truetype/freefont/FreeSerif.ttf")
GS = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm
OUT = "/home/user/confeitaria/monograma"

def fit(ch, x0, y0, x1, y1):
    n = CM[ord(ch)]; bp = BoundsPen(GS); GS[n].draw(bp)
    a, b, c, d = bp.bounds
    sx = (x1 - x0) / (c - a); sy = (y1 - y0) / (d - b)
    pen = SVGPathPen(GS)
    GS[n].draw(TransformPen(pen, (sx, 0, 0, -sy, x0 - a * sx, y0 + d * sy)))
    return pen.getCommands()

def text(txt, size, cx, base, track):
    s = size / UPM; hm = F["hmtx"]
    adv = [hm[CM[ord(c)]][0] * s + track for c in txt]
    x = cx - (sum(adv) - track) / 2; out = []
    for c, a in zip(txt, adv):
        pen = SVGPathPen(GS); GS[CM[ord(c)]].draw(TransformPen(pen, (s, 0, 0, -s, x, base)))
        out.append(pen.getCommands()); x += a
    return " ".join(out)

D = fit("D", 316, 292, 566, 585)
L = fit("L", 418, 225, 643, 663)
S_ = fit("S", 517, 292, 684, 585)
NAME = text("DANIEL LOPES SOUSA", 47, 500, 773, 7)

def build(bg, ink, transparent=False):
    gap, thin = 6, 5   # thin: afina o traço das letras (erosão do contorno)
    if transparent:
        def mask(id_, own, *above):
            k = "".join(f'<path d="{q}" fill="#000" stroke="#000" stroke-width="{gap*2}" stroke-linejoin="round"/>' for q in above)
            return (f'<mask id="{id_}"><rect width="1000" height="1000" fill="#fff"/>{k}'
                    f'<path d="{own}" fill="none" stroke="#000" stroke-width="{thin}"/></mask>')
        defs = f'<defs>{mask("mS", S_, D, L)}{mask("mD", D, L)}{mask("mL", L)}</defs>'
        body = (f'{defs}<path d="{S_}" fill="{ink}" mask="url(#mS)"/>'
                f'<path d="{D}" fill="{ink}" mask="url(#mD)"/><path d="{L}" fill="{ink}" mask="url(#mL)"/>')
        bgr = ""
    else:
        def letter(q, halo=True):
            h = f'<path d="{q}" fill="none" stroke="{bg}" stroke-width="{gap*2}" stroke-linejoin="round"/>' if halo else ""
            return h + f'<path d="{q}" fill="{ink}" stroke="{bg}" stroke-width="{thin}"/>'
        body = letter(S_, False) + letter(D) + letter(L)
        bgr = f'<rect width="1000" height="1000" fill="{bg}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">'
            f'<title>Monograma DLS — Daniel Lopes Sousa</title>{bgr}{body}'
            f'<path d="{NAME}" fill="{ink}"/></svg>\n')

open(f"{OUT}/dls-classico.svg", "w").write(build("#14233f", "#d9bc84"))
open(f"{OUT}/dls-classico-claro.svg", "w").write(build("#f7f2e8", "#14233f"))
open(f"{OUT}/dls-classico-transparente.svg", "w").write(build(None, "#c9a96e", transparent=True))
print("ok")
