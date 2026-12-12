#!/usr/bin/env python3
"""Gera privacidade/index.html e 404.html dos sites do Vila (09/12/2026), no visual de cada site.
Uso: SITES_ROOT=<pasta com os repositórios lado a lado> paginas_apoio.py [site ...]   (sem argumentos, gera todos)
Texto de cada site abaixo: só afirma o que o código do site faz (conferido em 09/12/2026)."""
import os, re, sys, json

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
DATA = 'dezembro de 2026'

def rotulo_marca(c):
    """Nome acessível do link da marca: começa pelo texto que aparece (controle por voz acha o link)."""
    visivel = re.sub(r'<[^>]+>', '', c['marca'])
    return visivel + ', página inicial' + ('' if visivel == c['nome'] else ' do ' + c['nome'])


NOTIF = lambda tipos, quem: (
    '<h2>Notificações (opcional)</h2>'
    f'<p>Só começam se você tocar em ativar. Elas avisam sobre {tipos}. Para entregar, o seu navegador manda ao serviço do site (um script do Google Apps Script) o endereço de entrega do aparelho. Não guardamos nome, telefone, e-mail nem localização.</p>'
    f'<p>Para parar, desative no menu de notificações {quem} ou nas configurações do navegador. O endereço é apagado.</p>')

SITES = {
 'bolaoloteca': dict(
    dir='bolaoloteca', url='https://bolaoloteca.com.br/', nome='Bolão Loteca', marca='Bolão <b>Loteca</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='tema', tc=('#121212', '#121212'),
    light=dict(bg='#F4EFE7', card='#FFFFFF', ink='#1B1B1B', mute='#5E574E', line='#DDD5C8', ac='#A3000F', hb='#121212', hi='#F6F2EC', fb='#121212', fi='#F6F2EC', btn='#D5261F', btni='#FFFFFF'),
    dark=dict(bg='#121212', card='#1C1C1C', ink='#F6F2EC', mute='#B8B2A8', line='#333333', ac='#F2B8B5', hb='#121212', hi='#F6F2EC', fb='#121212', fi='#F6F2EC', btn='#D5261F', btni='#FFFFFF'),
    fonts='self', disp='Oswald', body='Inter', dispcase=True,
    desc='O que o Bolão Loteca guarda no seu navegador, como funcionam as notificações e quais serviços de terceiros o site usa.',
    lead='O Bolão Loteca não pede cadastro nem senha, não usa cookies de rastreamento e não tem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só preferências, guardadas no seu aparelho: o tema (claro ou escuro), quais seções você deixou abertas ou fechadas, a data em que você dispensou o convite para ativar as notificações e, se você ativar, os tipos de aviso que escolheu. Só a escolha dos avisos sai do aparelho, para o serviço de notificações descrito abaixo. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      NOTIF('o início dos jogos, os gols, o fim de jogo e o resumo do dia', 'do site'),
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Placar ao vivo:</b> durante os jogos, a página consulta a ESPN direto do seu navegador. A ESPN recebe seu endereço IP e os dados técnicos do pedido.</li>'
      '<li><b>Dados dos bolões:</b> vêm do site da Lotérica da Avenida (lotoavenida.com.br).</li>'
      '<li><b>Notificações:</b> o Google Apps Script e o serviço de notificação do seu navegador (Google, Apple ou Mozilla, conforme o aparelho).</li>'
      '<li><b>Links:</b> o site da Caixa, o Torcedor Premiado e o WhatsApp só abrem quando você toca neles e seguem as regras próprias.</li>'
      '<li><b>Fontes de letra:</b> ficam no próprio site, então nenhuma empresa recebe seu IP por causa delas.</li></ul>',
      '<h2>Palpites e login</h2><p>O site tem um formulário de palpites e uma área de login prontos, mas desativados no momento: hoje eles não aparecem nem enviam nada. Antes de abrirem, esta página será atualizada para explicar quais dados serão pedidos e para quê.</p>',
      '<h2>Seus dados</h2><p>Fora o endereço de entrega das notificações, o site não guarda dados seus. Para tirar dúvidas ou pedir que apaguem algo, fale com a Lotérica da Avenida pelo WhatsApp do site.</p><p>Bolões e loterias são só para maiores de 18 anos. Jogue com responsabilidade.</p>',
    ]),
 'lotoavenida': dict(
    dir='lotoavenida', url='https://lotoavenida.com.br/', nome='Lotérica da Avenida', marca='Lotérica da <b>Avenida</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='tema', tc=('#163A8F', '#163A8F'),
    light=dict(bg='#FBF6EC', card='#FFFFFF', ink='#14213D', mute='#4A5468', line='#E6DDCB', ac='#163A8F', hb='#163A8F', hi='#FFFFFF', fb='#163A8F', fi='#FFFFFF', btn='#163A8F', btni='#FFFFFF'),
    dark=dict(bg='#0E1528', card='#17203A', ink='#E8ECF5', mute='#B4BED2', line='#2B3757', ac='#A9C0FF', hb='#163A8F', hi='#FFFFFF', fb='#163A8F', fi='#FFFFFF', btn='#A9C0FF', btni='#0E1528'),
    fonts='self', disp='Outfit', body='Inter', dispcase=False,
    desc='O que o site da Lotérica da Avenida guarda no seu navegador, como funcionam as notificações e quais serviços de terceiros ele usa.',
    lead='O site da Lotérica da Avenida não pede cadastro nem senha, não usa cookies de rastreamento e não tem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só preferências, guardadas no seu aparelho: o tema (claro ou escuro), quais seções você deixou abertas ou fechadas, a data em que você dispensou o convite para ativar as notificações e, se você ativar, os tipos de aviso que escolheu. Só a escolha dos avisos sai do aparelho, para o serviço de notificações descrito abaixo. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      NOTIF('a hora dos sorteios, o resultado e as cotas que faltam nos bolões', 'do site'),
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Resultados e prêmios estimados:</b> a página consulta os serviços da Caixa Econômica Federal (e, se eles falharem, uma API pública de resultados) direto do seu navegador. Eles recebem seu endereço IP e os dados técnicos do pedido.</li>'
      '<li><b>Mapa:</b> o mapa de como chegar é do Google Maps. Quando ele carrega, o Google recebe seu endereço IP e pode usar cookies próprios.</li>'
      '<li><b>Notificações:</b> o Google Apps Script e o serviço de notificação do seu navegador (Google, Apple ou Mozilla, conforme o aparelho).</li>'
      '<li><b>Links:</b> WhatsApp, Instagram e o site da Caixa só abrem quando você toca neles e seguem as regras próprias.</li>'
      '<li><b>Fontes de letra:</b> ficam no próprio site, então nenhuma empresa recebe seu IP por causa delas.</li></ul>',
      '<h2>Seus dados</h2><p>Fora o endereço de entrega das notificações, o site não guarda dados seus. Para tirar dúvidas ou pedir que apaguem algo, fale com a Lotérica da Avenida pelo WhatsApp do site.</p><p>Bolões e loterias são só para maiores de 18 anos. Jogue com responsabilidade.</p>',
    ]),
 'goldopeixe': dict(
    dir='goldopeixe', url='https://goldopeixe.com.br/', nome='Gol do Peixe', marca='Gol do <b>Peixe</b>',
    attr='data-theme', claro='light', escuro='dark', key='peixe-tema', tc=('#0b0c0b', '#0b0c0b'),
    light=dict(bg='#f3f4f2', card='#ffffff', ink='#111312', mute='#5d6462', line='#dcdfdc', ac='#7a5a00', hb='#0b0c0b', hi='#f5f6f4', fb='#0b0c0b', fi='#f5f6f4', btn='#111312', btni='#f5f6f4'),
    dark=dict(bg='#0c0e0d', card='#171a19', ink='#f1f3f1', mute='#9aa3a0', line='#2a2f2d', ac='#f5c400', hb='#0b0c0b', hi='#f1f3f1', fb='#0b0c0b', fi='#f1f3f1', btn='#f5c400', btni='#111312'),
    fonts='self', disp='Big Shoulders Display', body='Archivo', dispcase=True,
    desc='O que o Gol do Peixe guarda no seu navegador, como funcionam as notificações e quais serviços de terceiros o site usa.',
    lead='O Gol do Peixe é um site independente de torcedor, sem ligação com o Santos FC. Ele não pede cadastro, não usa cookies de rastreamento e não tem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Algumas preferências, guardadas só no seu aparelho: o tema (claro ou escuro), a data em que você dispensou o convite para ativar as notificações e qual foi a última atualização de notícias que você viu, para destacar o que é novo. Elas não são enviadas para ninguém. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      NOTIF('as atualizações de notícias do Santos', 'do site'),
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Outros sites do mesmo autor:</b> a página busca dados no Bolão Loteca e no Time no Vermelho (bolaoloteca.com.br e timenovermelho.com.br), também hospedados no GitHub Pages.</li>'
      '<li><b>Notificações:</b> o Google Apps Script e o serviço de notificação do seu navegador (Google, Apple ou Mozilla, conforme o aparelho).</li>'
      '<li><b>Notícias e links:</b> cada notícia leva ao site de origem, que tem regras próprias. O WhatsApp só abre quando você toca nele.</li>'
      '<li><b>Fontes de letra:</b> ficam no próprio site, então nenhuma empresa recebe seu IP por causa delas.</li></ul>',
      '<h2>Seus dados</h2><p>Fora o endereço de entrega das notificações, o site não guarda dados seus. O que existe fica no seu navegador, e você controla.</p>',
    ]),
 'carnitabbq1': dict(
    dir='carnitabbq1', url='https://carnitabbq.com.br/', nome='Carnitas BBQ', marca='Carnitas <b>BBQ</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='carnitas-tema', tc=('#6b1616', '#6b1616'),
    light=dict(bg='#efe9de', card='#e4dccd', ink='#1d1513', mute='#54463f', line='#cfc4b2', ac='#6b1616', hb='#6b1616', hi='#efe9de', fb='#6b1616', fi='#efe9de', btn='#6b1616', btni='#efe9de'),
    dark=dict(bg='#17110f', card='#221a17', ink='#efe9de', mute='#b8aa9e', line='#3a2e29', ac='#e58b78', hb='#6b1616', hi='#efe9de', fb='#6b1616', fi='#efe9de', btn='#e58b78', btni='#17110f'),
    fonts='google:Anton&family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@500;600;700', disp='Anton', body='Barlow', dispcase=True, h1w='400',
    desc='O que o site do Carnitas BBQ guarda no seu navegador e quais serviços de terceiros ele usa.',
    lead='O site do Carnitas BBQ não pede cadastro, não tem formulário e não usa cookies de rastreamento nem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só preferências, guardadas no seu aparelho: o tema (claro ou escuro), quais seções você deixou abertas ou fechadas e, se você ativar as notificações, a sua escolha de avisos. O tema e as seções não são enviados para ninguém. O pedido que você está montando fica guardado só até você fechar a aba, para não se perder se você sair e voltar. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      '<h2>Pedido pelo WhatsApp</h2><p>O botão de pedir abre o WhatsApp com uma mensagem pronta. Nada é enviado antes de você mandar a mensagem por lá. Quem recebe seu número e a mensagem é o Carnitas BBQ, e o que acontece depois segue as regras do WhatsApp.</p>',
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Fontes de letra:</b> vêm do Google Fonts, então o Google recebe seu endereço IP quando a fonte é carregada.</li>'
      '<li><b>Links:</b> WhatsApp e Instagram só abrem quando você toca neles e seguem as regras próprias.</li></ul>',
      '<h2>Seus dados</h2><p>O site não guarda dados seus. Para tirar dúvidas ou pedir que apaguem uma conversa, fale com o Carnitas BBQ pelo WhatsApp do cardápio.</p>',
    ]),
 'site-mercadoapple': dict(
    dir='site-mercadoapple', url='https://mercadoapplebrasil.com.br/', nome='Mercado Apple Brasil', marca='Mercado Apple <b>Brasil</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='tema', tc=('#ffffff', '#000000'), externo=True,
    light=dict(bg='#ffffff', card='#f5f5f7', ink='#1d1d1f', mute='#6e6e73', line='#d2d2d7', ac='#0066cc', hb='#ffffff', hi='#1d1d1f', fb='#f5f5f7', fi='#1d1d1f', btn='#0071e3', btni='#ffffff'),
    dark=dict(bg='#000000', card='#161618', ink='#f5f5f7', mute='#a1a1a8', line='#2c2c30', ac='#3d9bff', hb='#000000', hi='#f5f5f7', fb='#161618', fi='#f5f5f7', btn='#3d9bff', btni='#000000'),
    fonts='system', disp='system', body='system', dispcase=False,
    desc='O que o site do Mercado Apple Brasil guarda no seu navegador e quais serviços de terceiros ele usa.',
    lead='O site do Mercado Apple Brasil não pede cadastro, não envia formulários e não usa cookies de rastreamento nem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só o que serve para o site funcionar, guardado no seu aparelho: o tema (claro ou escuro), se os sons e a música do site estão ligados, quais seções você deixou abertas ou fechadas, o pedido que você está montando (os produtos, a forma de pagamento, o nome que você digitar e os dados do iPhone da troca), para nada se perder se você sair e voltar, e, se você ativar as notificações, a sua escolha de avisos. O pedido não é enviado para ninguém. Para apagar o pedido, toque em Limpar pedido; para apagar tudo, limpe os dados do site nas configurações do navegador.</p>',
      '<h2>Montador de orçamento</h2><p>O site não envia nem guarda o seu pedido em nenhum servidor. A mensagem só sai quando você toca em enviar pelo WhatsApp: ela vai para a loja pelo WhatsApp, e o que acontece depois segue as regras dele.</p>',
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Links:</b> WhatsApp, Instagram, Google Maps, Waze e o site da Mercado X Brasil só abrem quando você toca neles e seguem as regras próprias.</li>'
      '<li><b>Fontes de letra:</b> são as do seu aparelho, então nenhuma empresa recebe seu IP por causa delas.</li></ul>',
      '<h2>Seus dados</h2><p>O site não guarda dados seus. Para tirar dúvidas ou pedir que apaguem uma conversa, fale com a loja pelo WhatsApp.</p>',
    ]),
 'jcledmidia': dict(
    dir='jcledmidia', url='https://jcledmidia.com.br/', nome='JC LED', marca='JC <b>LED</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='tema', tc=('#FFFFFF', '#070A11'),
    light=dict(bg='#FFFFFF', card='#F6F8FB', ink='#0B1220', mute='#566175', line='#E1E6EE', ac='#1F66D1', hb='#FFFFFF', hi='#0B1220', fb='#F3F5F9', fi='#0B1220', btn='#1F66D1', btni='#FFFFFF'),
    dark=dict(bg='#070A11', card='#0F1522', ink='#F5F8FF', mute='#A6AFBF', line='#1E2738', ac='#3D8BFF', hb='#070A11', hi='#F5F8FF', fb='#0B101B', fi='#F5F8FF', btn='#3D8BFF', btni='#070A11'),
    fonts='google:Space+Grotesk:wght@400;500;700&family=Unbounded:wght@700;800', disp='Unbounded', body='Space Grotesk', dispcase=False,
    desc='O que o site do painel JC LED guarda no seu navegador e quais serviços de terceiros ele usa.',
    lead='O site do painel JC LED não pede cadastro, não tem formulário e não usa cookies de rastreamento nem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só preferências, guardadas no seu aparelho: o tema (claro ou escuro), quais seções você deixou abertas ou fechadas e, se você ativar as notificações, a sua escolha de avisos. O tema e as seções não são enviados para ninguém. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      '<h2>Som</h2><p>O som só toca depois que você toca no botão. Ele é um arquivo do próprio site.</p>',
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Fontes de letra:</b> vêm do Google Fonts, então o Google recebe seu endereço IP quando a fonte é carregada.</li>'
      '<li><b>Links:</b> Instagram, Google Maps e os sites da Lotérica da Avenida e de outros parceiros só abrem quando você toca neles e seguem as regras próprias.</li></ul>',
      '<h2>Seus dados</h2><p>O site não guarda dados seus. Se você escrever para o e-mail de contato do site, o e-mail fica com quem recebe, e você pode pedir que seja apagado.</p>',
    ]),
 'roosterfighterbrasil': dict(
    dir='roosterfighterbrasil', url='https://roosterfighterbrasil.com.br/', nome='Rooster Fighter Brasil', marca='Rooster <b>BR</b>',
    attr='data-tema', claro='claro', escuro='escuro', key='rooster-tema', tc=('#15120f', '#15120f'), sem_tema=True,
    light=dict(bg='#f5ebd6', card='#fffaf0', ink='#15120f', mute='#5e554a', line='#e3d5b9', ac='#9e1712', hb='#15120f', hi='#f5ebd6', fb='#15120f', fi='#f5ebd6', btn='#9e1712', btni='#ffffff'),
    dark=dict(bg='#f5ebd6', card='#fffaf0', ink='#15120f', mute='#5e554a', line='#e3d5b9', ac='#9e1712', hb='#15120f', hi='#f5ebd6', fb='#15120f', fi='#f5ebd6', btn='#9e1712', btni='#ffffff'),
    fonts='links:<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/anton@5/index.css">\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/inter@5/400.css">\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/inter@5/800.css">',
    disp='Anton', body='Inter', dispcase=True, h1w='400',
    icones='<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">\n<link rel="manifest" href="/manifest.webmanifest">',
    desc='O que o Rooster Fighter Brasil guarda no seu navegador, como funcionam os links de afiliado e quais serviços de terceiros o site usa.',
    lead='O Rooster Fighter Brasil é um site de fã, sem vínculo oficial com os autores ou com quem distribui a série. Ele não pede cadastro, não tem formulário e não usa cookies de rastreamento nem anúncios.',
    secs=[
      '<h2>O que fica no seu navegador</h2><p>Só a sua escolha de notificações, se você ativar. Fora isso, o site não guarda preferências nem dados no seu aparelho. Para apagar, limpe os dados do site nas configurações do navegador.</p>',
      '<h2>Links de afiliado</h2><p>Alguns links levam ao Mercado Livre e podem render comissão para o site, sem custo extra para você. Quando você toca num deles, o Mercado Livre pode registrar que você veio daqui, pelas regras dele.</p>',
      '<h2>Serviços de terceiros</h2><ul>'
      '<li><b>Hospedagem:</b> o site fica no GitHub Pages. Como em qualquer hospedagem, o GitHub recebe seu endereço IP e dados técnicos do acesso.</li><li><b>Contagem de visitas:</b> o site usa o Cloudflare Web Analytics para contar visitas, páginas abertas e de onde o acesso veio. Ele não usa cookies e não identifica quem você é; a Cloudflare recebe seu endereço IP e dados técnicos do acesso.</li>'
      '<li><b>Fontes de letra:</b> vêm do jsDelivr, então ele recebe seu endereço IP quando a fonte é carregada.</li>'
      '<li><b>Links:</b> Disney+, Mercado Livre e Instagram só abrem quando você toca neles e seguem as regras próprias.</li></ul>',
      '<h2>Seus dados</h2><p>Como o site não coleta dados pessoais, não há dados seus guardados aqui para consultar, corrigir ou apagar. Dúvidas: fale com o site pelo Instagram @roosterfighterbrasil.</p>',
    ]),
}

E404 = {
 'bolaoloteca': ('Página não encontrada', 'Esse endereço não existe no Bolão Loteca. Ele pode ter mudado ou ter sido digitado errado.', [('/', 'Ver o bolão da semana'), ('https://lotoavenida.com.br/', 'Lotérica da Avenida')]),
 'lotoavenida': ('Página não encontrada', 'Esse endereço não existe no site da Lotérica da Avenida. Ele pode ter mudado ou ter sido digitado errado.', [('/', 'Voltar para o início'), ('/boloes/', 'Ver os bolões abertos')]),
 'goldopeixe': ('Impedido!', 'Essa página não existe no Gol do Peixe. O endereço pode ter mudado ou ter sido digitado errado.', [('/', 'Voltar para o Gol do Peixe')]),
 'carnitabbq1': ('Essa página não existe', 'O cardápio e o pedido pelo WhatsApp estão na página inicial.', [('/', 'Ver o cardápio')]),
 'site-mercadoapple': ('Essa página não existe', 'O endereço pode ter mudado. Volte pro início ou chame a loja no WhatsApp.', [('/', 'Ir pro início'), ('https://wa.me/5519998899974?text=Ol%C3%A1!%20Vim%20pelo%20site%20e%20quero%20falar%20com%20a%20loja.', 'Chamar no WhatsApp')]),
 'jcledmidia': ('Essa página apagou', 'O endereço não existe no site da JC LED. Ele pode ter mudado ou ter sido digitado errado.', [('/', 'Voltar para o início')]),
 'roosterfighterbrasil': ('Página não encontrada', 'Esse endereço não existe no Rooster Fighter Brasil. Ele pode ter mudado ou ter sido digitado errado.', [('/', 'Voltar para o guia')]),
}


def icones(c):
    """Copia os links de ícone e manifest do index.html do site, com caminho absoluto (a 404 abre em qualquer pasta)."""
    h = open(os.path.join(ROOT, c['dir'], 'index.html'), encoding='utf-8').read()
    head = h[:h.find('</head>')]
    out = []
    for tag in re.findall(r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>', head):
        tag = re.sub(r'\s+id="[^"]*"', '', tag)
        tag = re.sub(r'href="(?!https?:|/|data:)([^"]*)"', r'href="/\1"', tag)
        if tag not in out:
            out.append(tag)
    og = re.search(r'<meta property="og:image" content="([^"]+)"', head)
    if c.get('icones'):
        return c['icones'], (og.group(1) if og else None)
    return '\n'.join(out), (og.group(1) if og else None)


TOK = ('bg', 'card', 'ink', 'mute', 'line', 'ac', 'hb', 'hi', 'fb', 'fi', 'btn', 'btni')
SOL = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'
LUA = '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>'


def fontes(c):
    f = c['fonts']
    if f == 'self':
        h = open(os.path.join(ROOT, c['dir'], 'index.html'), encoding='utf-8').read()
        faces = re.findall(r'@font-face\{[^}]*\}', h)
        css = ''.join(faces).replace('url(fonts/', 'url(/fonts/')
        return '', css
    if f.startswith('google:'):
        link = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=%s&display=swap">' % f[7:])
        return link, ''
    if f.startswith('links:'):
        return f[6:], ''
    return '', ''


def pagina(c, tipo='priv'):
    link_fontes, css_fontes = fontes(c)
    attr, cl, es = c['attr'], c['claro'], c['escuro']
    def tok(t): return ';'.join('--%s:%s' % (k, t[k]) for k in TOK)
    if c['body'] == 'system':
        fam_b = fam_d = '-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif'
    else:
        fam_b = '"%s",system-ui,-apple-system,"Segoe UI",Arial,sans-serif' % c['body']
        fam_d = '"%s","Arial Narrow",Impact,sans-serif' % c['disp']
    caps = 'text-transform:uppercase;' if c['dispcase'] else ''
    externo = c.get('externo')
    css = f'''{css_fontes}
:root{{color-scheme:light;{tok(c['light'])};--fb-body:{fam_b};--fd:{fam_d}}}
html[{attr}="{es}"]{{color-scheme:dark;{tok(c['dark'])}}}
*{{box-sizing:border-box;min-width:0}}
html{{padding-top:env(safe-area-inset-top,0px)}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--fb-body);overflow-x:clip;min-height:100vh;display:flex;flex-direction:column}}
a{{color:var(--ac)}}
a:focus-visible,button:focus-visible{{outline:3px solid var(--ac);outline-offset:2px}}
.wrap{{max-width:760px;margin:0 auto;width:100%;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}}
header{{background:var(--hb);color:var(--hi);border-bottom:1px solid color-mix(in srgb,var(--hi) 12%,transparent)}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-block:16px}}
.marca{{font-family:var(--fd);font-size:24px;line-height:1.1;{caps}text-decoration:none;color:var(--hi);letter-spacing:.01em}}
.marca b{{font-weight:inherit;color:var(--hi);opacity:.82}}
.tbtn{{width:44px;height:44px;border-radius:12px;border:1.5px solid color-mix(in srgb,var(--hi) 35%,transparent);background:transparent;color:var(--hi);display:grid;place-items:center;cursor:pointer;padding:0;font:inherit}}
.tbtn svg{{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}
.tbtn .sol{{display:none}}html[{attr}="{es}"] .tbtn .lua{{display:none}}html[{attr}="{es}"] .tbtn .sol{{display:block}}
.pular{{position:absolute;left:12px;top:-80px;z-index:99999;background:#fff;color:#111;padding:10px 16px;border-radius:10px;font:600 15px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;box-shadow:0 4px 18px rgba(0,0,0,.35)}}.pular:focus{{top:12px;outline:3px solid #1a73e8}}
main{{flex:1;padding-block:10px 40px}}
h1{{font-family:var(--fd);{caps}font-size:clamp(34px,8vw,52px);line-height:1.05;margin:18px 0 12px;font-weight:{c.get('h1w', '800')}}}
h2{{font-size:21px;line-height:1.25;margin:0 0 8px;font-weight:700}}
.lead{{font-size:18px;margin:0 0 6px}}
p,li{{max-width:68ch}}
ul{{padding-left:1.15em;margin:6px 0 0}}li{{margin:8px 0}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px 18px;margin-top:16px}}
.card p{{margin:0 0 10px}}.card p:last-child{{margin-bottom:0}}
.mute{{color:var(--mute);font-size:14px}}
footer{{background:var(--fb);color:var(--fi);padding-block:14px 18px}}
footer p{{margin:0 0 6px;font-size:13px;line-height:1.5;max-width:82ch}}
footer a{{color:var(--fi);font-weight:600}}
.ftema{{margin-top:10px;min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid color-mix(in srgb,var(--fi) 40%,transparent);background:transparent;color:var(--fi);font:600 15px var(--fb-body);cursor:pointer}}
.acoes{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}}.btn{{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:999px;background:var(--btn);color:var(--btni);font-weight:700;text-decoration:none}}.btn.s{{background:transparent;color:var(--ink);border:1.5px solid var(--line)}}
@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important;transition:none!important;animation:none!important}}}}
'''
    ini = ('<script>(function(){var d=document.documentElement,t;try{t=localStorage.getItem("%s")}catch(e){}'
           'if(t!=="%s"&&t!=="%s")t="%s";d.setAttribute("%s",t);var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.content=t==="%s"?"%s":"%s"})();</script>'
           % (c['key'], cl, es, cl, attr, es, c['tc'][1], c['tc'][0])) if not externo else '<script src="/tema.js"></script>'
    tog = ('<script>(function(){var b=document.getElementById("bt-tema"),r=document.documentElement,m=document.querySelector(\'meta[name="theme-color"]\');'
           'function rot(){var e=r.getAttribute("%s")==="%s";b.setAttribute("aria-label",e?"Mudar para o modo claro":"Mudar para o modo escuro");b.setAttribute("aria-pressed",e?"true":"false");if(m)m.content=e?"%s":"%s"}'
           'b.addEventListener("click",function(){var n=r.getAttribute("%s")==="%s"?"%s":"%s";r.setAttribute("%s",n);try{localStorage.setItem("%s",n)}catch(e){}rot()});rot()})();</script>'
           % (attr, es, c['tc'][1], c['tc'][0], attr, es, cl, es, attr, c['key'])) if not externo else ''
    botao_topo = '' if externo else ('<button type="button" class="tbtn" id="bt-tema" aria-label="Mudar para o modo escuro" aria-pressed="false" title="Modo claro ou escuro"><svg class="lua" viewBox="0 0 24 24" aria-hidden="true">%s</svg><svg class="sol" viewBox="0 0 24 24" aria-hidden="true">%s</svg></button>' % (LUA, SOL))
    botao_rodape = '<button type="button" class="ftema" id="temaBt" aria-label="Mudar para o modo escuro"><span>Modo escuro</span></button>' if externo else ''
    if c.get('sem_tema'):
        ini = tog = botao_topo = botao_rodape = ''
    csp = '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\'; style-src \'unsafe-inline\'; img-src \'self\' data:; connect-src \'self\'; object-src \'none\'; base-uri \'self\'; form-action \'none\'">\n' if externo else ''
    links_icones, og_img = icones(c)
    if tipo == '404':
        h1, txt, links = E404[c['dir']]
        titulo = 'Página não encontrada · %s' % c['nome']
        desc = 'Página não encontrada no site %s.' % c['nome']
        meta_idx = '<meta name="robots" content="noindex">'
        bts = ''.join('<a class="btn%s" href="%s">%s</a>' % ('' if i == 0 else ' s', u, l) for i, (u, l) in enumerate(links))
        conteudo = '<h1>%s</h1>\n<p class="lead">%s</p>\n<div class="acoes">%s</div>' % (h1, txt, bts)
    else:
        corpo = '\n'.join('<div class="card">%s</div>' % s for s in c['secs'])
        titulo = 'Privacidade | %s' % c['nome']
        desc = c['desc']
        canon = c['url'] + 'privacidade/'
        meta = ['<link rel="canonical" href="%s">' % canon, '<meta property="og:type" content="website">',
                '<meta property="og:site_name" content="%s">' % c['nome'], '<meta property="og:locale" content="pt_BR">',
                '<meta property="og:title" content="%s">' % titulo, '<meta property="og:description" content="%s">' % desc,
                '<meta property="og:url" content="%s">' % canon]
        ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': titulo, 'description': desc, 'url': canon, 'inLanguage': 'pt-BR', 'isPartOf': {'@type': 'WebSite', 'name': c['nome'], 'url': c['url']}}
        meta.append('<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
        if og_img:
            meta += ['<meta property="og:image" content="%s">' % og_img, '<meta name="twitter:card" content="summary_large_image">',
                     '<meta name="twitter:title" content="%s">' % titulo, '<meta name="twitter:description" content="%s">' % desc,
                     '<meta name="twitter:image" content="%s">' % og_img]
        meta_idx = '\n'.join(meta)
        conteudo = '<h1>Privacidade</h1>\n<p class="lead">%s</p>\n%s\n<p class="mute">Texto atualizado em %s.</p>' % (c['lead'], corpo, DATA)
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{csp}<title>{titulo}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="{c['tc'][0]}">
{meta_idx}
{links_icones}
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
{ini}
{link_fontes}
<style>{css}</style>
</head>
<body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header><div class="wrap top">
  <a class="marca" href="/" aria-label="{rotulo_marca(c)}">{c['marca']}</a>
  {botao_topo}
</div></header>
<main id="conteudo"><div class="wrap">
{conteudo}
</div></main>
<footer><div class="wrap">
  <p><a href="/">Página inicial</a> · <a href="/privacidade/">Privacidade</a></p>
  {botao_rodape}
</div></footer>
{tog}
</body>
</html>
'''


if __name__ == '__main__':
    alvo = sys.argv[1:] or list(SITES)
    for k in alvo:
        c = SITES[k]
        d = os.path.join(ROOT, c['dir'], 'privacidade')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(pagina(c, 'priv'))
        open(os.path.join(ROOT, c['dir'], '404.html'), 'w', encoding='utf-8').write(pagina(c, '404'))
        print('gerado:', k, 'privacidade/ e 404.html')
