# Bolão Loteca (bolaoloteca.com.br)

Site do bolão da Loteca, e a casa dos geradores comuns (`fonte/`). Site estático no GitHub Pages, branch `main`, pasta raiz. Detalhes: `README.md` e `ROADMAP.md`.

## Aqui
- Antes de mexer num concurso, leia o `PADRAO.md` e siga a ordem dele.
- Os dados ficam no `dados.json` E embutidos no `index.html` (`<script id="dados">`): atualizar os dois.
- Conferir na Caixa o número do concurso, e não só as datas. O fechamento muda a cada concurso: 15 minutos antes do limite da Caixa.
- Cota só muda com o print oficial da Caixa. Nenhuma associação política no site.
- `loteca.ics` é gerado no lotoavenida, não aqui.
- `fonte/avisos-Codigo.gs.txt` é cópia do servidor de notificações de todos os sites: mudar aqui não publica nada.

## Regras de todos os sites
- Textos em português do Brasil. Na tela, escreva "notificação", nunca "aviso".
- `git pull --rebase` antes de editar e antes do push: há robôs e tarefas publicando nos repositórios. Nada de comando destrutivo no git.
- Só entra informação com fonte. Nada de segredo, senha ou dado de cliente aqui: o repositório é público.
- Mudou visual ou código: abrir em 375 e 414 px, no claro e no escuro, sem rolagem lateral, sem erro de JavaScript e sem imagem quebrada. Depois do push, conferir se o GitHub Pages publicou.
- Não apagar `CNAME`, `google5dd4744fd3b29297.html` (Search Console) nem os ícones da raiz.
- Padrão completo: `PADRAO.md` aqui e `.github/PADRAO-SITES.md` no repositório lotoavenida. O `extras.js` de todos os sites sai de `fonte/`.
