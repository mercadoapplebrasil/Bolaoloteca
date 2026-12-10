# Identidade visual dos sites (09/12/2026)

Ferramentas que geram o kit de marca de cada site: logo horizontal (claro e escuro), logo empilhado,
símbolo, foto de perfil e o guia em PDF. O kit pronto fica no Google Drive, em
DESENVOLVEDOR › SITES › <site> (o guia na raiz da pasta, os arquivos em Logo/).

- `marcas.py`: cores, fontes, conceito e símbolo de cada marca. É aqui que se muda uma marca.
- `texto.py`: transforma o nome em contornos (o SVG não depende de fonte instalada).
- `compor.py`: monta os logos a partir do símbolo e do nome.
- `exportar.py`: gera os SVG, PNG e o PDF em /home/claude/marca/out/<site>/.
- `icones_novos.py`: refaz favicon e ícones dos sites com símbolo novo (Folhinha, BetTrack, Time no Vermelho, Rooster).
- `previa.py`: folha de prévia para conferir os logos antes de exportar.

Antes de rodar: `pip install --break-system-packages uharfbuzz brotli fonttools playwright` e, em /tmp/fs2,
`npm install` dos pacotes @fontsource das fontes usadas (barlow-condensed, barlow, baloo-2, nunito,
big-shoulders-display, ibm-plex-sans, anton, inter, oswald, outfit, archivo, unbounded, space-grotesk).
Os scripts esperam ficar em /home/claude/marca/tools e os sites clonados em /home/claude.

Regras das marcas: nada de escudo de clube, de logo oficial de série ou da Caixa junto das marcas; o Carnitas
e o Mercado Apple usam o selo oficial em imagem, sem redesenho.
