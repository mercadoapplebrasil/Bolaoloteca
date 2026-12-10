# Roadmap · Bolão Loteca · bolaoloteca.com.br

Bolão da Loteca da semana: palpites, placar ao vivo e notificações.

Atualizado em 09/12/2026. Rotina, padrões e notificações: ver PADRAO.md neste repositório.

## Feito
- [x] Placar ao vivo com minuto, gols e expulsões por time
- [x] Notificações próprias (início, gol, fim de jogo, resumo do dia)
- [x] Item "Notificações" no menu, com painel para ligar, escolher os tipos e desligar (10/12)
- [x] Modo claro (padrão) e escuro; botão de atualizar no modo app
- [x] Painel de acertos por concurso (sem valor de prêmio)
- [x] SEO: título, descrição, sitemap, robots, dados estruturados
- [x] Search Console verificado e sitemap enviado (05/12)
- [x] Padrão dos sites (09/12): ícones completos, manifest, link de pular para o conteúdo, cor da barra do navegador por tema, página de Privacidade (link no rodapé) e 404 no visual do site
- [x] Acessibilidade conferida (axe) nos dois modos de cor, em celular e computador: sem violação (09/12)
- [x] Kit de identidade visual (09/12): logo, símbolo, cores e fontes documentados em PDF no Drive › DESENVOLVEDOR › SITES › Bolão Loteca
- [x] Rodapé menor (09/12)
- [x] **Versão 1.0 (10/12/2026): lançamento público.** O número da versão fica no rodapé; mudança grande daqui pra frente vira 1.1, 1.2…

## Próximos (em ordem)
- [ ] Selo próprio para jogo adiado ou cancelado
- [ ] Valor da cota igual ao da Caixa (centavos)
- [ ] Uma fonte só para os dados (dados.json + JSON embutido)
- [ ] Medição de acessos sem cookies (decisão do Vila)

## Depois
- [ ] Palpite da galera, ranking e Minha área (quando houver acesso). Antes de abrir, atualizar a Privacidade com os dados pedidos e para quê
- [ ] Guardar quanto a galera marca em cada jogo para usar no método
- [ ] App na App Store (lista de sonhos)

## Checklist de toda mudança
- git pull --rebase antes de editar e antes de publicar (mais de uma sessão mexe nos sites).
- Conferir em tela de celular, nos dois modos de cor, e sem erro no console.
- Página nova: link no rodapé quando fizer sentido e entrada no sitemap.xml. Se ela coletar ou mandar algo para fora, atualizar a Privacidade (fonte/sites/paginas_apoio.py no repositório Bolaoloteca).
- Atualizar o lastmod do sitemap.xml quando mudar conteúdo.
- Marcar aqui o que foi feito.
