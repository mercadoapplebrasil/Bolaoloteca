# Padrão do site Bolão Loteca — rotina de cada concurso

Quem mexer no site (qualquer sessão) segue esta ordem. Sempre `git pull --rebase` antes de editar e antes do push.
Os dados ficam em `dados.json` E embutidos no `index.html` (`<script id="dados">`): atualizar os dois.

## 1. Bolão registrado
- `concurso`, `premio`, `fechamento` (15 min antes do limite de apostas da Caixa para este concurso; ver Regras fixas), `prazos`, `bolao` (formato, cotas, restam, valor).
- 14 jogos com `casa`, `fora`, `quando`, `ini` (horário de Brasília) e `b` (palpite do bolão).
- `analise` e `zebras` da turma da Dona Zebra.
- O valor da cota vale o do bilhete: a Caixa corta (não arredonda) a cota e a tarifa no centavo e cobra o resíduo na última cota. Na 1288 a conta dava R$ 37,03 e o bilhete saiu R$ 37,01 (R$ 27,42 + R$ 9,59).
- Antes do registro na Caixa: `bolao.registrado: false` e sem `restam` — o cartão mostra a nota de registro e o botão "On-line em breve". Quando o Vila avisar que registrou: `python3 fonte/bolao_registro.py <restam> "<valor da cota na Caixa>"` (tira o registrado, grava restam e valor e publica o aviso.json "à venda"), depois commit e push.
- OBRIGATÓRIO antes dos jogos: conferir se os 14 confrontos casam com os nomes da fonte do placar ao vivo (ESPN), um por um. Nome que não casa fica sem placar no site e sem notificação (aconteceu com "Celta de Vigo" em 05/12).

## 2. Até o fechamento
- "Confere": ler a página da lotérica na Caixa e acertar `restam`.

## 3. Fechou (na hora do `fechamento`) — automático
- Contador vira "Bolão encerrado", botão de reserva some.
- Grade dos 14 jogos sobe para o topo, em ordem de horário (jogos de sábado primeiro; o número oficial do jogo não muda).

## 4. Placarzinho (não esquecer)
- Durante os jogos o placar ao vivo vem sozinho (ESPN, a cada 60 s e no botão Atualizar).
- Ao fim de CADA bloco de jogos (sábado à noite; domingo de manhã, tarde e noite): gravar em cada jogo encerrado
  `r` ("1", "X" ou "2", só os 90 minutos), `placar` (ex.: "2 x 1") e `gols` (lista de [time, texto], time 1 = casa e 2 = visitante, ex.: [[1,"Gavi 42'"],[2,"W. Swedberg 89'"]]) para o site continuar mostrando quem marcou. Assim o placar fica fixo mesmo sem a ESPN.
- O resumo dos 14 quadradinhos (verde acertou, vermelho errou) e a linha de acertos aparecem sozinhos com esses dados.
- Avisar o Vila com o placarzinho: quantos acertos até agora e o que falta.
- Desde a 1288 o site segue mostrando o placar final da fonte por 72 h depois do início do jogo (antes eram 5 h), então nada some se o placarzinho atrasar; mesmo assim ele é obrigatório (gols e regra dos 90 minutos).
- Mata-mata (ex.: Intercontinental): `r` e `placar` são os dos 90 minutos; a fonte mostra o placar com prorrogação.

## 5. Fim dos 14 jogos
- Conferir os 14 `r` e `placar` com fonte oficial.
- Incluir o concurso no topo de `historico` (`concurso`, `formato`, `chance`, `linha` de 14 dígitos: 1 acertou, 0 errou) — painel "Nosso placar", SEM valor de prêmio.
- Planilha "Bolões · Banco de Dados", aba "Loteca Jogos": colunas O (resultado) e P (placar).
- Só declarar prêmio e fechar o concurso depois do rateio oficial da Caixa.

## 6. Espera do próximo concurso (22/12/2026, pedido do Vila)
- Depois do passo 5, gravar `proximo` no dados.json (e no JSON embutido): `{"concurso": 1291, "premio": "R$ 600 mil", "previsao": "AAAA-MM-DD" ou "", "confirmado": false}`. Com os 14 `r` preenchidos e `proximo` presente, o site entra sozinho no modo espera:
  topo com o próximo concurso, prêmio estimado e contagem de dias; cartão "Próximo bolão" com "Me avise do próximo bolão"; o concurso que acabou vira "Loteca N: como foi" (resumo à vista, 14 jogos recolhidos) acima do "Nosso placar"; a turma fala que está de folga.
- No modo espera, `analise` vira 3 frases curtas do Professor Coruja (como foi o último, qual é o próximo, quando abre) e `zebras` fica `[]`.
- `previsao` é o dia em que as apostas fecham (sábado), `hora` o limite da Caixa naquele concurso (ex.: "15h"; conferir sempre) e `apuracao` o dia da apuração (segunda). A contagem do topo vai até o fechamento das apostas.
- Loteca de janeiro/2027: o 1292 encerra no sábado 09/01 às 15h (tela da Caixa, 28/12/2026). O cronograma da Caixa de 23/12/2026 (substitui o de 15/12; sujeito a alteração) põe a apuração do 1292 na quinta 07/01, antes desse encerramento: os dois não batem, então a apuração dele fica "a divulgar". No mesmo cronograma: 1293 na seg 11/01, 1294 na seg 18/01 e 1295 na seg 25/01, também a reconferir. Reconferir prazo e apuração na tela da Caixa quando saírem os 14 jogos. Prazo sem confirmação: gravar `previsao: ""`, sem deduzir. Conferir sempre número e data juntos.
- `confirmado: true` só com a data na página da Caixa ou na programação oficial; sem isso a tela diz "previsão". Sem data nenhuma, `previsao: ""` (a contagem some).
- Para sair da espera basta lançar o concurso novo (passo 1): o `proximo` sai do dados.json junto.

## Regras fixas de conteúdo
- Prêmio só com 13 ou 14; não destacar o número 13.
- Painel de acertos nunca mostra valor de prêmio.
- Compra on-line da Loteca: até 15 minutos antes do limite de apostas da Caixa. O limite muda a cada concurso, conforme o primeiro jogo da lista: conferir na Caixa toda vez, nunca repetir o do concurso anterior (regra do Vila, 28/12/2026). No `dados.json` do lotoavenida, `quando` da Loteca é o limite da Caixa; aqui, `fechamento` já é com os 15 minutos descontados.

## Roadmap (marcar o que for feito)
- [x] 29/12 Seção "Loteca no seu calendário": assina `lotoavenida.com.br/loteca.ics`. O robô diário do lotoavenida lê o `dados.json` daqui, então o prazo entra lá sozinho. Regras em lotoavenida/calendario/LEIA.md.
- [x] 05/12 Botão "Me avise do próximo bolão" no bolão encerrado.
- [x] 05/12 Botão "Compartilhar o placar" no resumo dos 14 jogos.
- [x] 05/12 Placar fixo por bloco de jogos com lembrete agendado (sáb 19h05; dom 13h15, 16h40 e 19h10).
- [ ] Próximo concurso: valor da cota igual ao da Caixa (centavos do arredondamento).
- [ ] Medição de acessos (precisa do Vila criar/aprovar a conta) — base para retomar palpite da galera e ranking.
- [ ] Uma fonte só para os dados (hoje: dados.json + JSON embutido no index.html). Fazer fora de dia de jogo.
- [x] 05/12 Avisos por notificação, sistema próprio (sem serviço de terceiros): `sw.js` + `aviso.json` no site; inscritos e envio no projeto Apps Script "Avisos Bolão Loteca" da conta Google do Vila (fonte em fonte/avisos-Codigo.gs.txt; a chave privada é criada e fica só lá). Para enviar um aviso: mudar `id`, `titulo` e `texto` no aviso.json e publicar; sai em até 5 min. Contagem de inscritos: abrir o link /exec (URL_AVISOS no index.html). No iPhone só recebe quem adicionou o site à Tela de Início. Automáticos (o script confere a cada minuto): bola rolando no início de cada jogo do bolão; gol nos jogos do bolão da Loteca, com o placar e se o palpite está batendo; fim de cada jogo (acertamos ou erramos); resumo do dia junto com o fim do último jogo do dia; e início dos sorteios dos bolões da Avenida (campo `quando` do dados.json de lá). O mesmo script atende o lotoavenida.com.br (inscritos separados, aviso.json próprio de cada site).

- No site o cartão fica no topo e usa a palavra "notificações" (não "avisos"). Gerador: scripts/bl_notifica.py (em fonte/).
- No modo app (Tela de Início) aparece um botão discreto de atualizar no topo, ao lado do menu, e a página recarrega sozinha quando o cliente volta ao app depois de 3 minutos fora. Gerador: fonte/bl_atualizar.py.
- Lotérica da Avenida, resultado do sorteio: o script envia sozinho as dezenas e se acumulou, mas só quando duas fontes batem (espelho público dos resultados + notícia do g1 do concurso; a API oficial da Caixa bloqueia o script). O PRÊMIO DOS BOLÕES nunca sai no automático: conferir pela skill conferencia-premio-bolao (página oficial, rateio, aposta por aposta) e só então publicar no aviso.json do lotoavenida.
- Fonte do placar no script: site.web.api.espn.com (o endereço site.api.espn.com, que o site usa no navegador, devolve 403 para o Apps Script). Toda fonte nova tem de ser testada DE DENTRO do script antes de dizer que está funcionando.

## Lista de sonhos (sem data; só quando o Vila mandar)
- App na App Store (Bolão Loteca e Lotérica da Avenida). Avaliado em 05/12/2026: conta de desenvolvedor US$ 99/ano, Mac com Xcode e revisão rígida da Apple para loteria; caminho mais realista é um app só de acompanhamento (placar, resultados, notificações), sem venda. Vale reavaliar quando os inscritos crescerem.

## Básico de UX que todo jogo ao vivo tem de mostrar
- Ordem da lista: ao vivo primeiro, depois os próximos por horário, encerrados no fim.
- Gols por time (autor e minuto, pênalti e contra marcados) e expulsões por time.
- Placar, selo AO VIVO, MINUTO do jogo, tempo (1º/2º/intervalo), campeonato e horário de início. Jogo a jogar: dia, hora e "começa em". Jogo encerrado: placar final e se acertamos.
- Modo claro e escuro: segue o aparelho, e o botão sol/lua no topo troca e guarda a escolha. Bolão Loteca: escuro é o original, claro em fonte/tema_loteca_extra.css. Lotérica da Avenida: claro é o original; o escuro é gerado por fonte/tema_avenida.py (rodar de novo sempre que mudar o CSS de lá). Toda tela nova tem de ser conferida nos dois modos.
- Rotina diária às 22h47 (tarefa agendada "Cotas da véspera — Lotérica da Avenida"): se houver sorteio no dia seguinte, faz o confere na Caixa, acerta `restam` no lotoavenida e publica a notificação das cotas que faltam às 23h. Precisa do computador do Vila ligado com o app do Claude aberto.

## Revisão de UX antes de cada rodada (fazer sem o Vila pedir)
- Abrir o site com dados simulados nos quatro estados (a jogar, ao vivo, intervalo, encerrado), nos dois modos (claro e escuro) e no modo app, e comparar com um placar de referência (ge, ESPN, SofaScore): o que eles mostram e o nosso não mostra? Corrigir antes de a bola rolar.
- Pendências conhecidas: jogo adiado/cancelado ainda não tem selo próprio; escudos dos times não são usados (marca dos clubes).

## Como fazer o "confere" na página da Caixa (ATENÇÃO, mudou em 05/12/2026)
- A página https://www.loteriasonline.caixa.gov.br/silce-web/#/bolao-caixa/001926 mostra só 4 bolões por vez, e um conjunto diferente a cada carregamento. Ler uma vez só dá lista incompleta.
- Jeito certo: clicar em "todas as modalidades" umas 30 vezes (esperando ~1,5 s cada), lendo os cartões a cada vez (separar o texto por "Colocar no Carrinho") e juntando os bolões distintos (modalidade + concurso + formato + valor da cota). Parar quando várias leituras seguidas não trouxerem bolão novo.
- Bolão do nosso site que não aparece em nenhuma das ~30 leituras está sem cota on-line: gravar `restam` 0 (o site mostra "Esgotado") e AVISAR o Vila, porque também pode ter sido retirado da venda.
- No dados.json do lotoavenida, trocar só o número de `restam` de cada bolão (edição pontual no texto); não regravar o arquivo inteiro, para não brigar com a outra sessão.
- O valor da cota na Caixa já inclui a tarifa e pode diferir em centavos do valor do site; na notificação usar o valor da Caixa.

## Notificações em outro site (ex.: goldopeixe.com.br)
O script "Avisos Bolão Loteca" já aceita o site `santos` (goldopeixe.com.br). Para ligar num site novo, a sessão que cuida dele faz:
1. `sw.js` na raiz: copiar o do Bolaoloteca trocando `site=loteca` por `site=santos`, o título padrão e o ícone.
2. Cartão "Ative as notificações" no topo: gerar com fonte/bl_notifica.py (funções bloco() e script(), site "santos", cores do site). Precisa de manifest com display standalone.
3. `aviso.json` na raiz: {"id","titulo","texto","url"}. A primeira leitura do script só anota o id; a partir daí, cada id NOVO publicado dispara a notificação em até 3 minutos. Quando atualizar as notícias, publicar junto um aviso.json com id novo e o resumo.
4. Conferir inscritos em URL_AVISOS (campo `santos`).

## Google Search Console (05/12/2026)
- Conta lucasgvilela@gmail.com. Propriedades por prefixo de URL, verificadas pelo arquivo `google5dd4744fd3b29297.html` na raiz de cada site (NÃO apagar esse arquivo) e com sitemap.xml enviado: bolaoloteca.com.br, lotoavenida.com.br, goldopeixe.com.br, mercadoapplebrasil.com.br, jcledmidia.com.br, carnitabbq.com.br.
- carnitabbq.com.br também verificado e com sitemap (05/12). O repositório dele é **mercadoapplebrasil/Carnitabbq1, ramo main**; o antigo "carnitabbq" (gh-pages) não existe mais, não usar.
- Site novo: colocar o mesmo arquivo na raiz, adicionar a propriedade "Prefixo do URL" e enviar o sitemap.
- 09/12/2026 (22h30): timenovermelho.com.br, betrack.com.br, folhinhadobrasil.com.br e roosterfighterbrasil.com.br adicionados como "Prefixo do URL", verificados sozinhos pelo arquivo HTML e com o sitemap enviado.

## Botão atualizar (padrão de TODOS os sites, 05/12/2026)
- Todo site tem um botão discreto de atualizar no topo, visível só quando aberto como app (Tela de Início), e recarrega sozinho ao voltar depois de 3 min em segundo plano.
- bolaoloteca e lotoavenida: já no cabeçalho. goldopeixe, carnitabbq, mercadoapplebrasil e jcledmidia: gerado por `fonte/rld.py` (bloco entre `<!--rld-->` e `<!--/rld-->`; no Mercado Apple o script fica em `rld.js` por causa da CSP).
- **Mercado Apple tem build:** nunca editar o `index.html` direto. Mudar `tools/index.src.html`, rodar `python3 tools/build.py` e `python3 tools/check.py` antes do push; o GitHub repete a conferência e avisa "Run failed" se o build não estiver em dia.
- Site novo: incluir no `CFG` do `rld.py`, rodar e testar em 320, 375, 390 e 430 px no modo app (sem estourar a largura).

## Lições da Loteca 1287 (6 pontos, 06/12/2026) — valem na montagem da 1288
Os 14 palpites e as justificativas foram do Claude. Dois erros de critério dele: manteve "12" no Brentford x City quando o Vila perguntou pelo empate (deu 1 x 1) e sugeriu o Arsenal seco (deu 1 x 1).
1. Duplo em jogo equilibrado leva o empate (1X ou X2). "12" só quando o empate for mesmo o menos provável dos três. Na 1287 os três "12" (jogos 2, 6 e 8) deram empate.
2. Favorito visitante em clássico não vai seco (Real Madrid e Arsenal empataram). Se faltar verba, o duplo sai de um favorito de casa mais firme.
3. Toda troca em relação ao que o método deu fica anotada com o motivo e quem sugeriu. Na 1287 a troca dos jogos 1 e 10 (X2 no Palmeiras, seco no Arsenal) foi sugestão do Claude, combinada com o Vila; custou 1 ponto.
4. Ajuste manual das probabilidades só com fato novo (escalação, desfalque). Sem isso, vale o mercado.
5. Cotas pela venda real: a carteira absorveu 8 de 12. Montar com 10 cotas ou começar a vender antes.
6. Uma rodada não muda a régua. Revisão do método depois de uns 10 concursos medidos (1285, 1286 e 1287 já estão na planilha).
7. Quando o Vila questionar um palpite, refazer a conta com a alternativa dele e mostrar os dois números lado a lado (chance de 14 e custo), em vez de só defender o palpite.

## Revisão do método depois da 1287 (06/12/2026) — conta em `fonte/revisao_metodo_1287.py`
Medido nos 42 jogos de 1285, 1286 e 1287 (amostra pequena, serve de sinal, não de prova):
- Empate: mercado previa 23%, saiu 29% (12 de 42). Nos jogos de favorito entre 45% e 60% (20 jogos): previa 25%, saiu 40%.
- Favorito acima de 60% (12 jogos): previa 70% de vitória, saiu 83%. Seco nesses segue certo.
- Regra nova do duplo ("quase empate"): se a 2ª e a 3ª opção do jogo estão a até 5 pontos uma da outra e o empate é uma delas, o duplo leva o empate. Custa pouco na chance de 14 no papel (1287: de 1 em 145 para 1 em 172) e nos três concursos nunca fez menos pontos que o método puro: 9/13/10 contra 9/13/7 (o bilhete registrado fez 8/13/6).
- "Duplo sempre com empate" é pior: custa mais chance e fez menos na 1285.
- Rever com 10 concursos: se o empate nos jogos de 45% a 60% continuar acima de 30%, subir o limite de 5 para 8 pontos.

## Modo claro padrão (todos os sites, desde 08/12/2026)
- Todo site abre no claro. O escuro só aparece para quem escolheu no botão (fica salvo no aparelho).
- Não usar a preferência do sistema (prefers-color-scheme) para decidir o padrão.
- Sites que eram só escuros (Mercado Apple e JC LED) ganharam o claro e um botão "Modo escuro" no rodapé; no Mercado Apple o script do tema é o tema.js, por causa da CSP.
- Time no Vermelho: o padrão está no gerador (scripts/gerar-paginas.mjs, TEMA_INI); mexer lá, não só nas páginas.

## ANTES DE MONTAR A PRÓXIMA LOTECA (ler primeiro; o Vila pediu em 09/12/2026)
1. Seco só com favorito acima de 50%. Abaixo disso o jogo leva cobertura; se faltar, ela sai do duplo "12" mais folgado.
2. Mostrar dois jogos lado a lado antes de fechar, com chance de 14 e custo: o do método puro e um com mais empates cobertos. O Vila escolhe.
3. Olhar desfalques e escalação dos secos mais fracos antes de fechar (o United da 1288 tinha seis fora e ficou seco).
4. Formato e número de cotas fechados na véspera, não na madrugada do registro.
5. Nota da 1288: 4 de 10 (palpites 3, operação 8). 1287 e 1288 fecharam com 6 acertos e empates bem acima do esperado.
6. CONTRAMÃO (o Vila aprovou em 13/12/2026, vale a partir da 1290): mostrar TRÊS jogos lado a lado antes de fechar — método puro, mais empates cobertos e "contramão" — cada um com chance de 14, custo e o quanto foge da massa. Contramão = seco só em favorito forte; nos duplos de jogo equilibrado, cobrir o favorito + o resultado que o povo menos marca; evitar seco em time de massa supermarcado. Termômetro do povo: sites de palpite (a Caixa não divulga a distribuição). O Vila escolhe.
7. Nota da 1289: 5 de 10 (palpites 4, operação 8). 8 acertos, bilhete 1 em 74; 5 empates (esperado ~3); três secos de 63% a 80% empataram; o método puro (duplos 12 nos jogos 6, 11 e 12) teria feito 10.

## Lições da Loteca 1288 (fechada em 09/12/2026)
Terça 08/12: 3 acertos em 7 (esperado 4,35; ficar em 3 ou menos tinha 24% de chance). O bilhete era o ótimo do método (1 em 320).
1. Três dos quatro erros foram empate em jogo seco (Roma, Aston Villa x PSG, United); eram esperados 1,4 empates nos 7 jogos e vieram 3. O quarto foi zebra de 5% (Slavia no Bayern).
2. Os dois secos abaixo de 50% que erraram (United 49%, PSG 52% fora... e United com 6 desfalques já conhecidos) terminaram empatados. O método trata todo seco igual.
3. Proposta para a 1289 (a confirmar com o Vila): nenhum seco abaixo de 50%; se faltar cobertura, ela sai do duplo "12" mais folgado. Mostrar quanto isso custa em chance de 14.
4. Para a 1289, montar dois jogos lado a lado (chance de 14 e custo): método puro e um com mais empates cobertos.
5. A regra do quase empate (1287) não entrou em nenhum jogo da 1288: nos cinco duplos o visitante estava bem à frente do empate.
6. Valor da cota: o da Caixa corta centavos (R$ 37,01, não R$ 37,03).
Quarta 09/12: 3 acertos em 7. Final: 6 de 14, sem prêmio (igual à 1287).
7. Empates: 6 nos 14 jogos (esperado cerca de 3,3). Dos 8 erros, 6 foram empate; os outros 2 foram zebra de visitante (Slavia no Bayern, Porto no Liverpool).
8. Os duplos "12" acertaram 3 de 5 (Viking, Arsenal, Dortmund); os dois que erraram (Betis, LASK) deram empate. O triplo acertou.
9. Secos: acertaram Barcelona (49%) e Napoli (56%); erraram Roma (66%), PSG (52%), Bayern (86%), United (49%), Liverpool (65%), Atlético (49%). Ou seja, 2 acertos em 8 secos.
10. Duas rodadas seguidas com 6 acertos e empates bem acima do esperado. Com 28 jogos ainda é pouco para dizer que o mercado erra o empate, mas reforça as propostas 3 e 4: seco só acima de 50% e comparar um jogo com mais empates cobertos.

## Hora de Brasília (10/12/2026)
- Sites de informação (Folhinha, BetTrack, Time no Vermelho e Gol do Peixe) mostram no topo "Agora: 03h26 em Brasília", sempre no fuso de Brasília e atualizada sozinha. Gerador: fonte/hora_br.py (bloco <!--hora-->); Folhinha e BetTrack guardam em tools/hora.html e o aplicar-padrao.py devolve.

## Data, saudação e hora: sempre de Brasília (10/12/2026)
- Regra: "hoje", contagens de dias, virada do dia, aberto/fechado e saudação seguem o calendário e o relógio de Brasília, não o fuso do aparelho (função agoraBR na Folhinha e no BetTrack; a Lotérica já fazia).
- Saudação (só a Folhinha tem): "Bom dia" da meia-noite às 12h, "Boa tarde" até as 18h, "Boa noite" até a meia-noite. O aplicar-padrao.py da Folhinha devolve as duas regras se o espelho vier sem elas.

## Cartão de site padrão (10/12/2026)
- Regra: onde um site indica outro, o cartão é sempre o mesmo: símbolo do site num quadrado branco, nome, uma linha do que é, domínio e seta, com fundo na cor do site. Gerador: fonte/cartoes_sites.py (bloco <!--sc-->). Hoje: "Acompanhe também" na Folhinha, no BetTrack e no Time no Vermelho; Folhinha e BetTrack guardam o bloco em tools/cartoes.html e o aplicar-padrao.py o devolve.
- Bolão Loteca (10/12): os cartões de "Mais bolões" (Comprar na Caixa, com ícone de bilhete, e Lotérica da Avenida) e a seção "Acompanhe também" no fim (Time no Vermelho e BetTrack) seguem o padrão. Mais de um bloco na mesma página: marcadores <!--sc:links--> e <!--sc:depois-mais-->. Indicação paga (Torcedor Premiado) fica no cartão próprio, com o aviso de comissão.
- Na vitrine do JC LED cada cartão leva o ícone do site ao lado do nome (pf/ic/<site>.png, 96 px).
- Todo rodapé (menos o do Mercado Apple) diz "Site feito pela JC Mídia", com link para o JC LED.

## Menu ☰ em todos os sites (10/12/2026)
- Regra: todo site tem o botão ☰ à direita do topo, que abre a gaveta igual à da Lotérica: ícone e nome do site, as partes da página, "Notificações", os links de fora (WhatsApp, Instagram) e uma linha de informação no pé.
- Gerador: fonte/menu_lateral.py (bloco <!--mnl-->, logo antes do <!--ntfcfg-->). Bolão Loteca, Lotérica e Gol do Peixe já tinham menu; os outros 7 ganharam este. O sino saiu do topo: "Notificações" fica dentro do menu (ntfcfg.py, entrada "menu").
- Time no Vermelho: as páginas de cada clube, Sobre, Privacidade e 404 também têm o menu (site "tnv-clube"; o gerar-paginas.mjs lê scripts/menu-clube.html). Lá, "Notificações" leva para /#notificacoes, que abre o painel na página inicial.
- Folhinha e BetTrack guardam o bloco em tools/menu.html e o aplicar-padrao.py o devolve. Mercado Apple: o script fica em /menu.js (CSP) e, no celular, o Instagram sai do topo (está no menu).

- Mercado X (10/12): menu e notificações como o Mercado Apple (menu.js e notificacoes.js, por causa do CSP); site "mercadox" no servidor (prefixo mx_).
- Painéis /adm (10/12): também têm o ☰ e "Notificações". Lotérica: gaveta com as abas do painel (lidas na hora), "Notificações" e link para o site (menu_lateral.py, "avenida-adm"). Mercado Apple: ☰ ao lado do Sair abre a lista "Todas as seções", que ganhou "Notificações" (casca.html; o CSP do painel libera script.google.com e o sw.js). Nos dois, as notificações são as do site do mesmo endereço (avenida e mercado).
- Lembrete dos painéis (10/12): canal próprio "avenida-adm" e "mercado-adm" (prefixos va_ e mm_, tipo "painel"), ligado em Menu › Notificações de cada painel. Às 8h de Brasília o servidor manda "Bom dia! Tarefas de hoje" (tarefas_): no da Lotérica, os sorteios com bolão do dia e as cotas que faltam (só dado público do dados.json); no da loja, o lembrete de abrir o painel. Conta, cliente e valor nunca vão na notificação.
- Mesmo endereço, dois canais: o sw.js da Lotérica e o da loja mandam o próprio endereço de entrega (?site=avenida,avenida-adm&ep=…) e o servidor devolve o aviso mais novo só entre os canais em que aquele aparelho está inscrito (doCanal_). Assim cliente nunca vê o lembrete do painel.
- Privacidade: todo site com notificação explica na página de Privacidade o que é enviado (seção "Notificações (opcional)"), também nos geradores (paginas_apoio.py, paginas.py de Folhinha, BetTrack e Mercado X, gerar-paginas.mjs do Time no Vermelho).

## Notificações em todos os sites (desde 10/12/2026)
- Regra: TODO site tem notificação e a entrada "Notificações" (no menu, onde há menu; senão, um sino no topo). Site novo nasce com isso: `python3 fonte/ntfcfg.py --sw <pasta> <site>` (sw.js e aviso.json) e `python3 fonte/ntfcfg.py <index.html> <site>` (painel), com o site cadastrado em SITES no ntfcfg.py e no Apps Script.
- Servidor: Apps Script "Avisos Bolão Loteca", versão 6 (10/12): SITES com loteca, avenida, santos, folhinha, bettrack, tnv, mercado, rooster, carnitas e jcled; busca todos os aviso.json em paralelo a cada 3 minutos. Site só entra em SITES depois que o domínio estiver no ar (Mercado X e Hexa 2026 entram quando abrirem). /exec mostra os inscritos de cada site.
- Automáticas: Folhinha e BetTrack (ação "Notificar novidades": nova linha em "O que mudou" vira aviso, 8h às 22h; tools/aviso-log.mjs) e Time no Vermelho (passo do atualizar-fifa: clube que entra, sai ou ganha punição; scripts/aviso-fifa.mjs).
- Manuais: Mercado Apple, Rooster, Carnitas e JC LED. Para mandar: aviso.json com id NOVO, titulo, texto, url e tipo "novidade", e publicar.
- Mercado Apple: a página só aceita script de arquivo (CSP), então o painel fica em /notificacoes.js, e o connect-src libera script.google.com e script.googleusercontent.com.
- Folhinha e BetTrack: o bloco fica também em tools/notificacoes.html e o aplicar-padrao.py o devolve se a página vier sem ele (espelho do artefato).

## Notificações no menu (desde 10/12/2026)
- Regra: todo site com notificação tem o item "Notificações" no menu. Ele abre um painel que sobe de baixo no celular (no computador, no meio da tela) e serve para todo mundo, ativado ou não:
  - desligadas: lista do que a pessoa recebe e botão Ativar notificações;
  - ligadas: um botão liga/desliga por tipo e "Desligar neste aparelho";
  - iPhone fora da Tela de Início: os 3 passos para adicionar;
  - bloqueadas: o caminho nos Ajustes do iPhone (ou no cadeado do navegador) e "Já liberei, conferir de novo".
- Quem desliga pelo painel fica marcado no aparelho (ntf-sai-<site>) e o cartão do topo não religa sozinho.
- O endereço com #notificacoes abre o painel direto (vale até no Gol do Peixe, que tira o # do endereço ao abrir).
- Páginas: Bolão Loteca, Lotérica da Avenida (início e /boloes/) e Gol do Peixe. Bloco <!--ntfcfg-->, posto pelo fonte/ntfcfg.py (arquivo e site); rodar de novo substitui o bloco.
- Substituiu o antigo "Configurar notificações" antes do rodapé (09/12), que só aparecia para quem já tinha ativado.
- Tipos: loteca = inicio, gol, fim, aviso · avenida = sorteio, resultado, aviso · santos = noticia, jogo.
- A escolha fica no Apps Script (propriedade "o_" + chave do inscrito = tipos desligados) e o envio pula quem desligou todos os tipos daquele aviso. Versão 5 da implantação.
- aviso.json aceita "tipo"; sem tipo vale "aviso" (no Santos, "noticia").
- Avisos seguidos (28/12, v10 do script): o servidor guarda os últimos 8 avisos de cada site (propriedade "fila_" + site) e, quando o sw.js manda `&ep=`, devolve em `lista` os das últimas 12 h que aquele aparelho aceita. O sw.js do Bolão Loteca mostra todos os que ainda não apareceram. Se o servidor falhar 3 vezes, sai o texto genérico, nunca o aviso.json antigo. Os outros sites seguem com o sw.js anterior, que continua funcionando.

## Padrão dos sites (09/12/2026): todo site tem, todo site novo nasce com
- Cabeçalho: title e description próprios, canonical, og completo (type, site_name, locale pt_BR, title, description, url, imagem 1200×630 com alt), twitter (summary_large_image) e JSON-LD.
- Ícones: favicon.ico, favicon.svg, favicon-32.png, apple-touch-icon.png (180), icon-192/512, icon-maskable-512 e manifest.webmanifest completo (id, scope, lang, description, categories, cores).
- Tema: claro por padrão, escuro só por escolha (salvo no aparelho), sem prefers-color-scheme. O botão mostra o modo de destino (lua no claro, sol no escuro), com aria-pressed e aria-label que mudam. A cor da barra do navegador (theme-color) acompanha o tema: é a cor do topo da página.
- Acessibilidade: link "Ir para o conteúdo" que leva ao `<main id="conteudo">`; todo o conteúdo dentro de header, main, nav ou footer (inclusive o que o script move de lugar e o botão flutuante de rolar); foco visível; contraste 4,5:1; prefers-reduced-motion. Conferir com o axe nos dois temas, em 390 e 1440 px, sem violação.
- Páginas: /privacidade/ dizendo o que o site faz de verdade (o que fica no navegador, notificações, serviços de terceiros), com link no rodapé; 404.html no visual do site, noindex e com caminho de volta. Na 404 tudo usa caminho absoluto (/...), porque ela abre em qualquer pasta.
- SEO: robots.txt, sitemap.xml com todas as páginas indexáveis e google5dd4744fd3b29297.html na raiz.
- Repositório: ROADMAP.md (Feito, Próximos, Depois, Checklist) atualizado a cada mudança.
- Ferramentas em fonte/sites/ (ver LEIA.md lá): padrao_site.py, manifestos.py, icones.py, paginas_apoio.py (Privacidade e 404 dos seis sites simples), qa_sites.py (axe nos dois temas) e auditoria_sites.py.
- Sites com fonte própria: o Time no Vermelho sai todo do gerador (scripts/gerar-paginas.mjs); o Mercado Apple tem build (tools/index.src.html, build.py, check.py); a Folhinha do Brasil e o BetTrack são espelho de páginas no Claude, então mudar nos dois lados. Nos dois, tools/aplicar-padrao.py devolve o padrão se a página for regravada (na Folhinha o espelhar.py já chama sozinho).
- Rooster Fighter Brasil (no ar desde 09/12, 22h16): o index.html chega por upload da conversa que monta o site. Os arquivos do padrão já estão no repositório; o ROADMAP.md dele lista o que a próxima versão do index.html precisa trazer.
- Seções que abrem e fecham (09/12/2026): `secoes.js` na raiz de cada site (cópia em fonte/sites), chamado com `<script src="/secoes.js" defer data-chave="..." data-secoes="#a,#b:fechada">`. O título da seção vira o botão (com seta), a escolha fica salva no aparelho e link para âncora abre a seção. Abertas por padrão: o principal; fechadas: o que é de consulta (história, como comprar, cenários, todos os marcos). Nunca fechar a ajuda do BetTrack nem o conteúdo principal (grade da Loteca, bolões, cardápio, orçamento). Na Folhinha e no BetTrack o script vai embutido pelo tools/aplicar-padrao.py. O Gol do Peixe já usa <details> próprios.
- O loterias24horas.com.br segue em pausa e fica fora do padrão até voltar.

## Identidade visual e rodapé (09/12/2026)
- Cada site tem kit de marca no Drive, em DESENVOLVEDOR › SITES › <site>: guia em PDF (logo, símbolo, cores, fontes e como usar) e a pasta Logo com SVG e PNG. As ferramentas ficam em fonte/marca (LEIA.md).
- Folhinha, BetTrack, Time no Vermelho e Rooster ganharam símbolo novo (09/12); os outros seis tiveram a marca que já existia documentada, sem redesenho.
- Rodapé padrão: curto, letra 12,5 a 14px, no máximo três linhas no celular, mantendo o que é obrigatório (18+ e "não é site da Caixa" nos de loteria, CNPJ e endereço no Mercado Apple, aviso de independência nos de acompanhamento) e o link de Privacidade.


## Extras em todos os sites (10/12/2026)
- `/extras.js` na raiz de cada site, gerado por `scripts/extras.py` (cópia em `fonte/`). Faz três coisas:
  - sons curtos da Lotérica (abre/fecha menu, plim nos botões e no menu); não mexe em quem já tem os seus
  - item "Compartilhar o site" no menu ☰, logo depois de Notificações (no web app não tem a barra do Safari)
  - página sempre nova: compara a data da página guardada com a do GitHub e busca de novo uma vez
- Mudou o extras.js: subir `V` no extras.py e rodar de novo.
- Frase de missão no topo dos sites de informação (`scripts/missao.py`): Folhinha, BetTrack, TNV, Bolão Loteca, Gol do Peixe.
