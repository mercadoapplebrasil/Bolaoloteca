"""Ícones dos 4 sites com símbolo novo: favicon.svg/.ico/-32, apple-touch, 192, 512 e maskable."""
import subprocess, os
from PIL import Image
from compor import simbolo
CFG = {  # site: (chave, cor de fundo, escala normal, escala maskable)
    'folhinhadobrasil': ('folhinha', '#E9F6ED', 0.84, 0.70),
    'betrack': ('bettrack', '#16223F', 1.00, 0.86),
    'timenovermelho': ('tnv', '#141012', 0.84, 0.72),
    'roosterfighterbrasil': ('rooster', '#D7261E', 1.00, 0.86),
}
def render(svgpath, px):
    out = f'/tmp/_s_{px}.png'
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), svgpath, '-o', out], check=True)
    return Image.open(out).convert('RGBA')
def compor(svgpath, lado, cor, esc):
    fundo = Image.new('RGBA', (lado, lado), cor)
    g = round(lado * esc); im = render(svgpath, g)
    fundo.alpha_composite(im, ((lado - g) // 2, (lado - g) // 2))
    return fundo.convert('RGB')
for site, (chave, cor, esc, escm) in CFG.items():
    raiz = f'/home/claude/{site}'
    svg, _, _ = simbolo(chave, 'claro')
    i = svg.index('>'); svg = svg[:i].replace(' width="120" height="120"', '') + svg[i:]   # só na tag <svg>; o quadrado do fundo precisa do tamanho
    open(f'{raiz}/favicon.svg', 'w', encoding='utf-8').write(svg + '\n')
    p = f'{raiz}/favicon.svg'
    render(p, 32).save(f'{raiz}/favicon-32.png')
    ico = [render(p, s) for s in (16, 32, 48)]
    ico[2].save(f'{raiz}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=ico[:2])
    compor(p, 180, cor, esc).save(f'{raiz}/apple-touch-icon.png')
    compor(p, 192, cor, esc).save(f'{raiz}/icon-192.png')
    compor(p, 512, cor, esc).save(f'{raiz}/icon-512.png')
    compor(p, 512, cor, escm).save(f'{raiz}/icon-maskable-512.png')
    print('ícones:', site)
