"""Monta os SVGs de cada marca: logo horizontal (claro/escuro), logo empilhado, símbolo e perfil."""
import math
from texto import contorno
from marcas import MARCAS

H = 240  # altura do símbolo no logo


def _linhas(m, tema, S):
    """Devolve (svg, largura, ymin, ymax) do bloco de texto com a primeira linha na base y=0."""
    partes = []; largura = 0; y = 0.0; ymin = 1e9; ymax = -1e9; prim = True
    for linha in m['linhas']:
        x = 0.0; trechos = []; lmin = 1e9; lmax = -1e9
        tam_linha = S * linha[0][2] / 100
        if not prim:
            # coloca a linha seguinte abaixo da anterior, com o respiro pedido
            cap = tam_linha * 0.86
            y = ymax + m.get('entre_linhas', 0.2) * S + cap
        for seg in linha:
            texto, fonte, tam, c_claro, c_escuro = seg[:5]
            track = (seg[5] if len(seg) > 5 else 0) * S / 100
            d, w, b = contorno(fonte, texto, S * tam / 100, x=x, y=y, track=track)
            cor = c_claro if tema == 'claro' else c_escuro
            if d:
                trechos.append(f'<path d="{d}" fill="{cor}"/>')
            if b:
                lmin = min(lmin, b[1]); lmax = max(lmax, b[3])
            x += w + track
        partes.append(''.join(trechos))
        largura = max(largura, x)
        ymin = min(ymin, lmin); ymax = max(ymax, lmax); prim = False
    svg = ''.join(partes)
    sk = m.get('skew')
    if sk:
        t = math.tan(math.radians(-sk))
        svg = f'<g transform="skewX({sk})">{svg}</g>'
        largura += t * (-ymin)
    return svg, largura, ymin, ymax


def logo_horizontal(chave, tema='claro', margem=0.06):
    m = MARCAS[chave]
    s_in, sw, sh = m['simbolo'](tema)
    k = H / sh; SW = sw * k
    S = m['alt_texto'] * H
    txt, tw, ymin, ymax = _linhas(m, tema, S)
    gap = m['gap'] * H
    # centraliza a tinta do texto na altura do símbolo
    meio_txt = (ymin + ymax) / 2
    ty = H / 2 - meio_txt
    mg = margem * H
    W = mg * 2 + SW + gap + tw; HH = mg * 2 + H
    body = (f'<g transform="translate({mg:.2f} {mg:.2f}) scale({k:.5f})">{s_in}</g>'
            f'<g transform="translate({mg + SW + gap:.2f} {mg + ty:.2f})">{txt}</g>')
    return _svg(W, HH, body), W, HH


def logo_empilhado(chave, tema='claro', margem=0.08):
    m = MARCAS[chave]
    s_in, sw, sh = m['simbolo'](tema)
    k = H / sh; SW = sw * k
    S = m['alt_texto'] * H * 0.92
    txt, tw, ymin, ymax = _linhas(m, tema, S)
    gap = 0.16 * H
    mg = margem * H
    W = mg * 2 + max(SW, tw)
    ty = mg + H + gap - ymin
    HH = ty + ymax + mg
    body = (f'<g transform="translate({(W - SW) / 2:.2f} {mg:.2f}) scale({k:.5f})">{s_in}</g>'
            f'<g transform="translate({(W - tw) / 2:.2f} {ty:.2f})">{txt}</g>')
    return _svg(W, HH, body), W, HH


def simbolo(chave, tema='claro'):
    m = MARCAS[chave]
    s_in, sw, sh = m['simbolo'](tema)
    return _svg(sw, sh, s_in), sw, sh


def perfil(chave, lado=1080):
    """Foto de perfil quadrada: símbolo no centro sobre a cor da marca (o Instagram corta em círculo)."""
    m = MARCAS[chave]
    tema = 'escuro'
    s_in, sw, sh = m['simbolo'](tema)
    alvo = lado * 0.62
    k = alvo / max(sw, sh)
    x = (lado - sw * k) / 2; y = (lado - sh * k) / 2
    body = (f'<rect width="{lado}" height="{lado}" fill="{m["fundo_perfil"]}"/>'
            f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f})">{s_in}</g>')
    return _svg(lado, lado, body), lado, lado


def _svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.0f}" height="{h:.0f}">{body}</svg>')
