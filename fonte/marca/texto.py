"""Texto -> contornos SVG (path), com kerning e ligaduras via HarfBuzz."""
import io, functools
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FS = '/tmp/fs2/node_modules/@fontsource'
def fonte(nome, peso, estilo='normal'):
    return f'{FS}/{nome}/files/{nome}-latin-{peso}-{estilo}.woff2'

@functools.lru_cache(None)
def _carrega(path):
    tt = TTFont(path); tt.flavor = None
    b = io.BytesIO(); tt.save(b); data = b.getvalue()
    tt = TTFont(io.BytesIO(data))
    face = hb.Face(data); font = hb.Font(face)
    return tt, face, font

def num(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s

def contorno(path, texto, tam, x=0.0, y=0.0, track=0.0, feats=None):
    """Devolve (d, largura, (xmin,ymin,xmax,ymax)) com a linha de base em y. track em px."""
    tt, face, font = _carrega(path)
    upem = face.upem; esc = tam / upem
    buf = hb.Buffer(); buf.add_str(texto); buf.guess_segment_properties()
    hb.shape(font, buf, feats or {'kern': True, 'liga': True})
    gs = tt.getGlyphSet(); ordem = tt.getGlyphOrder()
    partes = []; cx = 0.0
    bp = BoundsPen(gs)
    n = len(buf.glyph_infos)
    for i, (inf, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        g = ordem[inf.codepoint]
        ox = x + (cx + pos.x_offset) * esc
        oy = y - pos.y_offset * esc
        sp = SVGPathPen(gs, ntos=num)
        gs[g].draw(TransformPen(sp, (esc, 0, 0, -esc, ox, oy)))
        gs[g].draw(TransformPen(bp, (esc, 0, 0, -esc, ox, oy)))
        c = sp.getCommands()
        if c: partes.append(c)
        cx += pos.x_advance + (track / esc if i < n - 1 else 0)
    return ' '.join(partes), cx * esc, bp.bounds

def metricas(path):
    tt, face, font = _carrega(path)
    os2 = tt['OS/2']; u = face.upem
    return {'cap': getattr(os2, 'sCapHeight', 0) / u, 'x': getattr(os2, 'sxHeight', 0) / u,
            'asc': tt['hhea'].ascent / u, 'desc': tt['hhea'].descent / u}
