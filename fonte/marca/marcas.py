"""Identidade visual dos sites: símbolos, logos (contornos) e dados do guia.

Cada marca define:
  simbolo(tema) -> (svg interno, largura, altura) no grid próprio
  linhas        -> linhas do nome, cada uma com pedaços (texto, fonte, tamanho, cor clara, cor escura)
"""
import math, os, re
from texto import contorno, fonte

GP_FONTS = '/home/claude/goldopeixe/fonts'
BOWLBY = f'{GP_FONTS}/bowlby-one-latin-400-normal.woff2'


# ---------------------------------------------------------------- símbolos novos
def sim_folhinha(tema='claro'):
    # folhinha de parede: argolas, faixa verde, sol nascendo atrás do morro
    s = '''
<defs><clipPath id="fo-pag"><path d="M15 50 H105 V92 A15 15 0 0 1 90 107 H30 A15 15 0 0 1 15 92 Z"/></clipPath></defs>
<rect x="12" y="20" width="96" height="90" rx="18" fill="#FFFFFF" stroke="#00602C" stroke-width="6"/>
<g clip-path="url(#fo-pag)">
  <rect x="10" y="46" width="100" height="70" fill="#FFF6CF"/>
  <circle cx="60" cy="86" r="18" fill="#FFD23F"/>
  <path d="M8 94 C 28 80, 46 82, 60 90 S 94 100, 112 84 V114 H8 Z" fill="#2FB35F"/>
  <path d="M8 104 C 34 96, 70 100, 112 96 V114 H8 Z" fill="#00843D"/>
</g>
<path d="M12 49 V38 A18 18 0 0 1 30 20 H90 A18 18 0 0 1 108 38 V49 Z" fill="#00843D" stroke="#00602C" stroke-width="6" stroke-linejoin="round"/>
<rect x="34" y="7" width="12" height="27" rx="6" fill="#12261A"/>
<rect x="74" y="7" width="12" height="27" rx="6" fill="#12261A"/>
<rect x="37" y="10" width="4" height="15" rx="2" fill="#FFFFFF" opacity=".35"/>
<rect x="77" y="10" width="4" height="15" rx="2" fill="#FFFFFF" opacity=".35"/>'''
    return s, 120, 120


def sim_bettrack(tema='claro'):
    # placar de virar (contagem de dias) cortado pela linha laranja do "track"
    s = '''
<rect width="120" height="120" rx="26" fill="#16223F"/>
<rect x="17" y="22" width="40" height="76" rx="9" fill="#F5F6F9"/>
<rect x="63" y="22" width="40" height="76" rx="9" fill="#F5F6F9"/>
<path d="M17 60 H57 V89 A9 9 0 0 1 48 98 H26 A9 9 0 0 1 17 89 Z" fill="#D9DEE9"/>
<path d="M63 60 H103 V89 A9 9 0 0 1 94 98 H72 A9 9 0 0 1 63 89 Z" fill="#D9DEE9"/>
<rect x="11" y="57" width="98" height="6" rx="3" fill="#FF7A33"/>
<circle cx="12" cy="60" r="6" fill="#FF7A33"/>
<circle cx="108" cy="60" r="6" fill="#FF7A33"/>
<circle cx="60" cy="60" r="3.2" fill="#16223F"/>'''
    return s, 120, 120


def _bola(cor_traco, cor_pent, larg=5.2):
    cx, cy, R = 60, 57, 15
    pts = [(cx + R * math.cos(math.radians(-90 + 72 * k)), cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    pent = 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + ' Z'
    raios = ''
    for x, y in pts:
        ang = math.atan2(y - cy, x - cx)
        x2, y2 = 60 + 52 * math.cos(ang), 60 + 52 * math.sin(ang)
        raios += f'M{x:.2f} {y:.2f} L{x2:.2f} {y2:.2f} '
    return (f'<path d="{raios}" stroke="{cor_traco}" stroke-width="{larg}" stroke-linecap="round" fill="none"/>'
            f'<path d="{pent}" fill="{cor_pent}" stroke="{cor_pent}" stroke-width="2" stroke-linejoin="round"/>')


def sim_tnv(tema='claro'):
    # bola afundando no vermelho: o nível vermelho é a dívida subindo
    onda = 'M0 68 C 14 61, 26 61, 40 68 S 66 75, 80 68 S 106 61, 120 68 V122 H0 Z'
    s = f'''
<defs><clipPath id="tnv-b"><circle cx="60" cy="60" r="50"/></clipPath>
<clipPath id="tnv-n"><path d="{onda}"/></clipPath></defs>
<circle cx="60" cy="60" r="50" fill="#FFFFFF"/>
<g clip-path="url(#tnv-b)">{_bola('#1B1517', '#1B1517')}</g>
<g clip-path="url(#tnv-b)"><g clip-path="url(#tnv-n)"><rect width="120" height="122" fill="#C8102E"/>{_bola('#8E0F22', '#8E0F22')}</g></g>
<circle cx="60" cy="60" r="50" fill="none" stroke="#1B1517" stroke-width="6.5"/>'''
    return s, 120, 120


def _garra(cx, top, base, larg):
    r = larg / 2
    return (f'M{cx - r:.2f} {top + r:.2f} A{r:.2f} {r:.2f} 0 0 1 {cx + r:.2f} {top + r:.2f} '
            f'L{cx + 1.1:.2f} {base:.2f} Q{cx:.2f} {base + 2.2:.2f} {cx - 1.1:.2f} {base:.2f} Z')


def sim_rooster(tema='claro'):
    # três marcas de garra; a do meio em gema (o toque brasileiro)
    s = f'''
<rect width="120" height="120" rx="26" fill="#D7261E"/>
<g transform="rotate(22 60 60)">
  <path d="{_garra(37, 18, 96, 13)}" fill="#15120F"/>
  <path d="{_garra(60, 10, 106, 14)}" fill="#F4B400"/>
  <path d="{_garra(83, 20, 94, 13)}" fill="#15120F"/>
</g>'''
    return s, 120, 120


# ---------------------------------------------------------------- símbolos que já existem
def sim_bolao(tema='escuro'):
    bola, pent = ('#F6F2EC', '#121212') if tema == 'escuro' else ('#121212', '#F6F2EC')
    s = (f'<circle cx="20" cy="20" r="18" fill="{bola}"/>'
         f'<path d="M20 8l6 4.5-2.3 7h-7.4L14 12.5z M8.5 24l2.5-7 6 4.6-2.3 7.2h-7.2z M31.5 24l-2.5-7-6 4.6 2.3 7.2h7.2z M14 32l6 4 6-4-2.3-6h-7.4z" fill="{pent}"/>')
    return s, 40, 40


def sim_loto(tema='claro'):
    s = open('/home/claude/lotoavenida/logo.svg', encoding='utf-8').read()
    s = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', s.strip())
    return s, 100, 100


def sim_gp(tema='claro'):
    g = open('/home/claude/goldopeixe/index.html', encoding='utf-8').read()
    m = re.search(r'<svg([^>]*)aria-label="Logo Gol do Peixe[^"]*"([^>]*)>([\s\S]*?)</svg>', g)
    attrs = m.group(1) + m.group(2)
    vb = re.search(r'viewBox="([^"]+)"', attrs).group(1).split()
    w, h = float(vb[2]), float(vb[3])
    inner = m.group(3)
    if float(vb[0]) or float(vb[1]):
        inner = f'<g transform="translate({-float(vb[0])} {-float(vb[1])})">{inner}</g>'
    return inner, w, h


def sim_jc(tema='escuro'):
    frag = open('/home/claude/marca/jcmark.svgfrag', encoding='utf-8').read().replace(' id="jcmark"', '')
    if tema == 'claro':
        fundo = '<rect x="4" y="4" width="504" height="504" rx="112" fill="#04060B"/>'
    else:
        fundo = '<rect x="4" y="4" width="504" height="504" rx="112" fill="#04060B" stroke="#1C2434" stroke-width="8"/>'
    return fundo + frag, 512, 512


# ---------------------------------------------------------------- marcas
F = fonte
MARCAS = {
 'folhinha': dict(
    nome='Folhinha do Brasil', dominio='folhinhadobrasil.com.br', pasta='Folhinha do Brasil',
    simbolo=sim_folhinha, fundo_escuro='#00602C', fundo_perfil='#7CC8FF',
    linhas=[[('Folhinha ', F('baloo-2', 800), 100, '#12261A', '#FFFFFF'),
             ('do Brasil', F('baloo-2', 800), 100, '#00843D', '#FFD23F')]],
    gap=0.30, alt_texto=0.62,
    conceito='A folhinha de parede, aquela que a gente arranca a página todo dia. Na página, o sol nasce atrás do morro: '
             'é o "dia a dia" que o site conta. Verde, amarelo e azul do Brasil, sem cor de partido.',
    paleta=[('Verde Folhinha', '#00843D', 'cor principal, faixa do topo, botões'),
            ('Verde Mata', '#00602C', 'contornos e fundo escuro'),
            ('Tinta', '#12261A', 'textos'),
            ('Sol', '#FFD23F', 'destaques e o sol do símbolo'),
            ('Morro', '#2FB35F', 'gráficos e o morro do símbolo'),
            ('Céu', '#7CC8FF', 'fundos de ilustração'),
            ('Azul Link', '#1D4ED8', 'links'),
            ('Papel', '#FFFFFF', 'fundo')],
    fontes=[('Baloo 2', 'ExtraBold 800', 'nome, títulos e números grandes', F('baloo-2', 800)),
            ('Nunito', 'Regular a Bold', 'textos do site', F('nunito', 700))],
    uso=['O símbolo sozinho serve de ícone, foto de perfil e favicon.',
         'Fundo claro: nome em tinta e verde. Fundo verde ou escuro: nome em branco e amarelo.',
         'Não usar no logo cores ou símbolos de partido: o site é independente.']),
 'bettrack': dict(
    nome='BetTrack', dominio='betrack.com.br', pasta='BetTrack',
    simbolo=sim_bettrack, fundo_escuro='#16223F', fundo_perfil='#16223F',
    linhas=[[('BET', F('big-shoulders-display', 800), 100, '#131A2B', '#F5F6F9', 1.5),
             ('TRACK', F('big-shoulders-display', 800), 100, '#D94F08', '#FF7A33', 1.5)]],
    gap=0.26, alt_texto=0.58,
    conceito='O placar de virar que conta há quantos dias o Brasil está sem bets legais, cortado pela linha laranja '
             'do "track": a linha do tempo com os marcos. Azul de placar, laranja de sinal. Nada de ficha, dado ou carta.',
    paleta=[('Azul Placar', '#16223F', 'cor principal, placar e fundo escuro'),
            ('Azul Noite', '#0C1428', 'peças do placar'),
            ('Laranja Sinal', '#D94F08', '"TRACK" e destaques em fundo claro'),
            ('Laranja Vivo', '#FF7A33', 'a mesma cor sobre o azul'),
            ('Amarelo Hoje', '#FFCF24', 'o marco de hoje'),
            ('Tinta', '#131A2B', 'textos'),
            ('Gelo', '#F3F4F7', 'fundo da página')],
    fontes=[('Big Shoulders Display', 'ExtraBold 800', 'nome, placar e títulos', F('big-shoulders-display', 800)),
            ('IBM Plex Sans', 'Regular a Bold', 'textos do site', F('ibm-plex-sans', 600))],
    uso=['O nome se escreve BetTrack; no logo vai em caixa alta, com TRACK em laranja.',
         'Nunca usar imagem de aposta (ficha, dado, carta, odd): o site não tem ligação com casas de aposta.',
         'Sobre o azul, usar o Laranja Vivo; sobre fundo claro, o Laranja Sinal.']),
 'tnv': dict(
    nome='Time no Vermelho', dominio='timenovermelho.com.br', pasta='Time no Vermelho',
    simbolo=sim_tnv, fundo_escuro='#141012', fundo_perfil='#141012',
    linhas=[[('Time no ', F('barlow-condensed', 800), 100, '#1B1517', '#FFFFFF'),
             ('Vermelho', F('barlow-condensed', 800), 100, '#C8102E', '#FF5A6E')]],
    gap=0.26, alt_texto=0.62,
    conceito='Uma bola afundando no vermelho: o nível sobe como a dívida dos clubes. Sem escudo de nenhum time, '
             'para servir a todas as torcidas.',
    paleta=[('Vermelho', '#C8102E', 'cor principal, "Vermelho" do nome, alertas'),
            ('Vinho', '#8E0F22', 'sombras e gráficos'),
            ('Grafite', '#1B1517', 'textos e contorno da bola'),
            ('Painel', '#141012', 'fundo escuro e rodapé'),
            ('Âmbar', '#8F5400', 'atenção (dívida em negociação)'),
            ('Névoa', '#F6F3F3', 'fundos de cartão'),
            ('Branco', '#FFFFFF', 'fundo')],
    fontes=[('Barlow Condensed', 'ExtraBold 800', 'nome e títulos', F('barlow-condensed', 800)),
            ('Barlow', 'Regular a Bold', 'textos do site', F('barlow', 600))],
    uso=['Nunca colocar escudo de clube junto do logo.',
         'Em fundo escuro, "Vermelho" vai no vermelho claro (#FF5A6E) para ler bem.',
         'O símbolo sozinho funciona como ícone e foto de perfil.']),
 'rooster': dict(
    nome='Rooster Fighter Brasil', dominio='roosterfighterbrasil.com.br', pasta='Rooster Fighter Brasil',
    simbolo=sim_rooster, fundo_escuro='#15120F', fundo_perfil='#D7261E',
    linhas=[[('ROOSTER FIGHTER', F('anton', 400), 100, '#15120F', '#F5EBD6', 1)],
            [('BRASIL', F('anton', 400), 52, '#D7261E', '#F4B400', 9)]],
    gap=0.26, alt_texto=0.78, entre_linhas=0.16,
    conceito='Marcas de garra, como num quadro de mangá, sobre o vermelho do site; a garra do meio em gema, o toque '
             'brasileiro. É um logo próprio de site de fã: não usa o logo nem o personagem oficial da série.',
    paleta=[('Vermelho Galo', '#D7261E', 'cor principal'),
            ('Vermelho Escuro', '#9E1712', 'sombras e faixas'),
            ('Tinta', '#15120F', 'textos e garras'),
            ('Gema', '#F4B400', 'destaques e a garra do meio'),
            ('Papel', '#F5EBD6', 'fundo do site'),
            ('Cartão', '#FFFAF0', 'cartões')],
    fontes=[('Anton', 'Regular', 'nome e títulos', F('anton', 400)),
            ('Inter', 'Regular a ExtraBold', 'textos do site', F('inter', 700))],
    uso=['Site de fã: não usar o logo oficial, o personagem nem imagens da série junto da marca.',
         'Em fundo escuro, o nome vai em papel e BRASIL em gema.',
         'O símbolo sozinho é o ícone e a foto de perfil do Instagram.']),
 'bolao': dict(
    nome='Bolão Loteca', dominio='bolaoloteca.com.br', pasta='Bolão Loteca',
    simbolo=sim_bolao, fundo_escuro='#121212', fundo_perfil='#121212', principal='escuro',
    linhas=[[('BOLÃO ', F('oswald', 700), 100, '#D5261F', '#D5261F', 1.5),
             ('LOTECA', F('oswald', 700), 100, '#121212', '#F6F2EC', 1.5)]],
    gap=0.26, alt_texto=0.70, skew=-14,
    conceito='Marca que já está no site: bola de futebol e o nome em itálico, vermelho e branco sobre o preto. '
             'A Dona Zebra é a mascote e aparece no site, não no logo.',
    paleta=[('Vermelho Loteca', '#D5261F', 'cor principal, "BOLÃO"'),
            ('Vinho', '#A3000F', 'sombras'),
            ('Preto', '#121212', 'fundo principal'),
            ('Grafite', '#262626', 'cartões'),
            ('Rosa', '#F2B8B5', 'links no escuro'),
            ('Creme', '#F6F2EC', 'textos e a bola')],
    fontes=[('Oswald', 'Bold 700, em itálico', 'nome e títulos', F('oswald', 700)),
            ('Inter', 'Regular a Bold', 'textos do site', F('inter', 700))],
    uso=['A versão principal é a de fundo escuro, como no site.',
         'Em fundo claro, a bola fica preta e LOTECA em preto.',
         'Sempre junto: proibido para menores de 18 anos.']),
 'loto': dict(
    nome='Lotérica da Avenida', dominio='lotoavenida.com.br', pasta='Lotérica da Avenida',
    simbolo=sim_loto, fundo_escuro='#14213D', fundo_perfil='#163A8F',
    linhas=[[('Lotérica da Avenida', F('outfit', 800), 100, '#163A8F', '#FFFFFF')]],
    gap=0.28, alt_texto=0.58,
    conceito='Marca que já está no site: o trevo de quatro folhas em azul e laranja, dentro do círculo branco, '
             'e o nome em Outfit. Azul de confiança, laranja de sorte.',
    paleta=[('Azul Avenida', '#163A8F', 'cor principal'),
            ('Azul Noite', '#14213D', 'rodapé e fundo escuro'),
            ('Laranja Trevo', '#EC7A3C', 'destaques'),
            ('Amarelo Prêmio', '#F5C842', 'prêmios e selos'),
            ('Verde', '#0E7A3E', 'confirmações'),
            ('Gelo', '#E8ECF5', 'fundos'),
            ('Tinta', '#121212', 'textos')],
    fontes=[('Outfit', 'SemiBold e ExtraBold', 'nome e títulos', F('outfit', 800)),
            ('Inter', 'Regular a Bold', 'textos do site', F('inter', 700))],
    uso=['O site é da lotérica e não da Caixa: não usar o logo da Caixa junto da marca.',
         'Sempre junto: proibido para menores de 18 anos.']),
 'gp': dict(
    nome='Gol do Peixe', dominio='goldopeixe.com.br', pasta='Gol do Peixe',
    simbolo=sim_gp, fundo_escuro='#0B0C0B', fundo_perfil='#0B0C0B',
    linhas=[[('GOL ', BOWLBY, 100, '#111312', '#F5F6F4'), ('DO ', BOWLBY, 100, '#D9A400', '#F5C400'),
             ('PEIXE', BOWLBY, 100, '#111312', '#F5F6F4')]],
    gap=0.26, alt_texto=0.52,
    conceito='Marca que já está no site, aprovada em 05/12: o camisa 10 chuta, o peixe-bola entra no ângulo e o goleiro '
             'cai para o outro lado. Preto, branco e o amarelo dos detalhes da camisa. Sem escudo nem marca do clube.',
    paleta=[('Preto', '#0B0C0B', 'cor principal e fundo escuro'),
            ('Amarelo Peixe', '#F5C400', 'destaques e "DO"'),
            ('Ouro Texto', '#946F00', 'amarelo para texto em fundo claro'),
            ('Gelo', '#F5F6F4', 'fundo claro'),
            ('Grafite', '#111312', 'textos'),
            ('Verde Vitória', '#1C7C3C', 'resultado: vitória')],
    fontes=[('Bowlby One', 'Regular', 'nome do site', BOWLBY),
            ('Big Shoulders Display', 'Bold e Black', 'títulos e placares', F('big-shoulders-display', 800)),
            ('Archivo', 'Regular a Bold', 'textos do site', F('archivo', 800))],
    uso=['Nunca usar o escudo, a Baleia ou marcas oficiais do Santos junto do logo.',
         'O peixe-bola sozinho pode aparecer espalhado pelo site; o logo oficial é a cena completa.']),
 'jc': dict(
    nome='JC LED', dominio='jcledmidia.com.br', pasta='JC LED',
    simbolo=sim_jc, fundo_escuro='#070A11', fundo_perfil='#070A11', principal='escuro',
    linhas=[[('JC LED', F('unbounded', 800), 100, '#0B1220', '#F5F8FF')],
            [('PAINEL DA AVENIDA', F('space-grotesk', 500), 34, '#566175', '#A6AFBF', 5)]],
    gap=0.26, alt_texto=0.74, entre_linhas=0.22,
    conceito='Marca aprovada em 13/11: as letras JC desenhadas com pontos de LED, como no painel, e os três pontos '
             'vermelho, verde e azul do LED embaixo.',
    paleta=[('Noite', '#070A11', 'fundo principal'),
            ('Painel', '#0F1522', 'cartões'),
            ('Branco LED', '#F5F8FF', 'textos e pontos'),
            ('Vermelho LED', '#FF3B5C', 'ponto vermelho'),
            ('Verde LED', '#2BE38A', 'ponto verde'),
            ('Azul LED', '#3D8BFF', 'ponto azul e brilho')],
    fontes=[('Unbounded', 'ExtraBold 800', 'nome e títulos', F('unbounded', 800)),
            ('Space Grotesk', 'Regular a Bold', 'textos do site', F('space-grotesk', 500))],
    uso=['A versão principal é a de fundo escuro, como o painel aceso.',
         'Os três pontos RGB ficam sempre na ordem vermelho, verde, azul.']),
}


# ---------------------------------------------------------------- marcas com logo em imagem (sem vetor)
import base64 as _b64
def _img(path, w, h):
    dados = _b64.b64encode(open(path, 'rb').read()).decode()
    return f'<image href="data:image/png;base64,{dados}" width="{w}" height="{h}"/>'

def sim_carnitas(tema='claro'):
    return _img('/home/claude/carnitabbq1/img/logo.png', 512, 512), 512, 512

def sim_mercado(tema='claro'):
    return _img('/home/claude/site-mercadoapple/img/w/icon-512.png', 512, 512), 512, 512

MARCAS['carnitas'] = dict(
    nome='Carnitas BBQ', dominio='carnitabbq.com.br', pasta='Carnitas BBQ', raster=True,
    simbolo=sim_carnitas, fundo_escuro='#1D1513', fundo_perfil='#EFE9DE',
    linhas=[[('CARNITAS BBQ', F('anton', 400), 100, '#6B1616', '#EFE9DE', 1)],
            [('CARNES DEFUMADAS', F('barlow-condensed', 700), 34, '#6A5D56', '#D9CFC0', 6)]],
    gap=0.22, alt_texto=0.56, entre_linhas=0.18,
    conceito='Logo oficial enviado pelo Artur: o selo redondo com o rosto, o boné e o nome CARNITAS BBQ. '
             'No site ele aparece grande e translúcido ao fundo da abertura e no topo, ao lado do nome.',
    paleta=[('Papel', '#EFE9DE', 'fundo do site'),
            ('Papel 2', '#E4DCCD', 'faixas e cartões'),
            ('Tinta', '#6B1616', 'nome e títulos'),
            ('Carvão', '#1D1513', 'textos e fundo escuro'),
            ('Brasa', '#D2521C', 'destaques'),
            ('Cinza', '#6A5D56', 'textos de apoio'),
            ('WhatsApp', '#12853F', 'botão de pedido')],
    fontes=[('Anton', 'Regular', 'nome e títulos', F('anton', 400)),
            ('Barlow Condensed', 'SemiBold e Bold', 'rótulos em caixa alta', F('barlow-condensed', 700)),
            ('Barlow', 'Regular a Bold', 'textos do site', F('barlow', 600))],
    uso=['O logo é do Artur: usar o arquivo oficial, sem redesenhar.',
         'O SVG da versão horizontal leva o selo como imagem dentro (o original é PNG).'])

MARCAS['mercado'] = dict(
    nome='Mercado Apple Brasil', dominio='mercadoapplebrasil.com.br', pasta='Mercado Apple Brasil', raster=True,
    simbolo=sim_mercado, fundo_escuro='#000000', fundo_perfil='#FFFFFF', principal='escuro', sem_logo=True,
    linhas=[], gap=0, alt_texto=0,
    conceito='Logo da loja: o selo redondo com o menino mascote, a maçã e o iPhone. O site é preto como os stories '
             'da loja, com o modo claro em branco. Nas datas especiais o selo ganha versão do tema (Natal, Black November); '
             'os originais ficam na pasta "Logos e mascote" do Drive.',
    paleta=[('Preto', '#000000', 'fundo do site'),
            ('Superfície', '#161618', 'cartões no escuro'),
            ('Texto', '#F5F5F7', 'textos no escuro'),
            ('Apoio', '#A1A1A8', 'textos de apoio'),
            ('Azul', '#3D9BFF', 'links e botões no escuro'),
            ('Azul Claro', '#0071E3', 'links no modo claro'),
            ('WhatsApp', '#25D366', 'botão de pedido'),
            ('Natal', '#C4161C', 'campanha de Natal'),
            ('Ouro', '#F2C14E', 'detalhes de campanha')],
    fontes=[('SF Pro', 'fonte do sistema da Apple', 'tudo no site (no Android e Windows entra Roboto ou Segoe UI)', None)],
    uso=['Usar o selo oficial, sem redesenhar.',
         'Apple, iPhone, iPad, Mac, Apple Watch e AirPods são marcas da Apple Inc.: o site diz que a loja é independente.'])
