#!/usr/bin/env python3
"""Frase de missão ("para que serve o site") dos sites de informação.

14/12/2026: o Vila pediu a frase LÁ EMBAIXO (fim do <main>) na Folhinha, no Gol do Peixe e no BetTrack:
no topo ela aparecia toda vez que ele entrava e tomava espaço. Se o bloco já existe na página, este script só troca o texto e não muda o lugar.

Pedido do Vila em 10/12/2026: quem abre o site tem que entender de cara a função dele.
Cada bloco fica entre <!--missao--> e <!--/missao-->; rodar de novo troca o texto sem duplicar.

Folhinha e BetTrack: o bloco vai para tools/missao.html e o passo 15 do aplicar-padrao.py
coloca na página (assim a rotina mantém). Os outros sites recebem direto no index.html.

Uso: python3 scripts/missao.py            (aplica)
     python3 scripts/missao.py --checar   (só diz o que falta)
"""
import os, re, subprocess, sys

BASE = '/home/claude'

SITES = {
    'folhinhadobrasil': dict(
        via_padrao=True,
        html='<style>.missao{padding-top:8px;padding-bottom:28px}.missao p{margin:0;max-width:62ch;padding:12px 16px;border-left:5px solid var(--field);'
             'background:var(--tint);border-radius:0 12px 12px 0;color:var(--ink);font-size:17px;line-height:1.45}'
             '.missao b{color:var(--green)}</style>\n'
             '<div class="wrap missao"><p><b>O calendário do Brasil.</b> As datas que importam no governo, no Congresso e na economia, '
             'contadas dia a dia e sempre com fonte oficial.</p></div>\n'),
    'betrack': dict(
        via_padrao=True,
        html='<style>.missao{margin:28px 0 8px;max-width:64ch;padding:12px 16px;border-left:5px solid var(--sig);'
             'background:color-mix(in srgb,var(--sig) 9%,transparent);border-radius:0 12px 12px 0;font-size:16px;line-height:1.45}'
             '.missao b{color:var(--ink)}</style>\n'
             '<div class="wrap"><p class="missao"><b>A proibição das bets, acompanhada de perto.</b> Há quantos dias o Brasil está sem bets legais, '
             'os próximos prazos e cada marco da história, com a fonte. Site informativo, sem links de apostas.</p></div>\n'),
    'timenovermelho': dict(
        antes='<h1 id="manchete">Quem está proibido de contratar no futebol brasileiro</h1>',
        depois='</h1>',
        html='<style>.missao{margin:12px 0 0;max-width:52ch;font-size:clamp(16px,1.4vw,18px);line-height:1.45;color:#d8cdcf}'
             '.missao b{color:#fff}</style>'
             '<p class="missao"><b>Para o torcedor saber se o time pode reforçar o elenco.</b> Aqui estão os clubes brasileiros impedidos '
             'de registrar jogadores e quanto cada um deve, com os dados oficiais da FIFA e da Anresf, atualizados sozinhos.</p>'),
    'bolaoloteca': dict(
        depois='<p class="hs" id="hSub">14 jogos · acerte 13 ou 14 para ganhar</p>',
        html='\n    <style>.missao{margin:12px 0 0;max-width:46ch;font-size:16px;line-height:1.45;color:var(--mut)}'
             '.missao b{color:var(--tx)}</style>'
             '<p class="missao"><b>O bolão da Loteca da Lotérica da Avenida.</b> Os 14 jogos da semana, os palpites do bolão e as cotas '
             'para você participar. Para maiores de 18 anos.</p>'),
    'goldopeixe': dict(
        antes_fim='<footer',
        html='<style>.missao{margin:24px 0 8px;padding:12px 16px;border-left:5px solid #f5c400;background:var(--card);'
             'border-radius:0 12px 12px 0;font-size:16px;line-height:1.45;color:var(--ink)}'
             '.missao b{font-weight:800}</style>\n'
             '<p class="missao"><b>Site de torcedor do Santos.</b> Notícias, jogos e números do Peixe num lugar só, '
             'sempre com a fonte de cada informação.</p>\n'),
}

MARCA = re.compile(r'<!--missao-->.*?<!--/missao-->', re.S)


def bloco(cfg):
    return '<!--missao-->' + cfg['html'] + '<!--/missao-->'


def aplica(site, cfg, checar):
    d = os.path.join(BASE, site)
    if cfg.get('via_padrao'):
        p = os.path.join(d, 'tools', 'missao.html')
        novo = bloco(cfg)
        velho = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if checar:
            return 'ok' if velho == novo else 'falta tools/missao.html'
        open(p, 'w', encoding='utf-8').write(novo)
        # se a página já tem um bloco antigo, troca o texto; senão o aplicar-padrao coloca
        idx = os.path.join(d, 'index.html')
        h = open(idx, encoding='utf-8').read()
        if MARCA.search(h):
            open(idx, 'w', encoding='utf-8').write(MARCA.sub(lambda m: novo, h, 1))
        r = subprocess.run(['python3', 'tools/aplicar-padrao.py'], cwd=d, capture_output=True, text=True)
        return (r.stdout + r.stderr).strip()
    idx = os.path.join(d, 'index.html')
    h = open(idx, encoding='utf-8').read()
    novo = bloco(cfg)
    if MARCA.search(h):
        h2 = MARCA.sub(lambda m: novo, h, 1)
    else:
        if 'antes_fim' in cfg:  # 14/12/2026: frase lá embaixo, antes do fim do <main>
            i = h.rindex(cfg['antes_fim']); h2 = h[:i] + novo + '\n' + h[i:]
            if not checar:
                open(idx, 'w', encoding='utf-8').write(h2)
            return 'ok' if h2 == h else ('falta' if checar else 'aplicado')
        anc = cfg['depois'] if 'antes' not in cfg else cfg['antes']
        if h.count(anc) != 1:
            return 'âncora achada %d vezes' % h.count(anc)
        if 'antes' in cfg:  # embrulha o h1 junto com a frase, para ficar na mesma coluna do grid
            h2 = h.replace(anc, '<div class="hero-tit">' + anc + novo + '</div>', 1)
        else:
            h2 = h.replace(anc, anc + novo, 1)
    if checar:
        return 'ok' if h2 == h else 'falta'
    if h2 != h:
        open(idx, 'w', encoding='utf-8').write(h2)
        return 'aplicado'
    return 'já estava'


if __name__ == '__main__':
    checar = '--checar' in sys.argv
    so = [a for a in sys.argv[1:] if not a.startswith('--')]
    for s, c in SITES.items():
        if so and s not in so:
            continue
        print(s + ':', aplica(s, c, checar))
