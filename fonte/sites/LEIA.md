# Ferramentas do padrão dos sites (09/12/2026)

Regras do padrão: PADRAO.md, seção "Padrão dos sites". Clonar os repositórios lado a lado numa pasta e rodar com `SITES_ROOT=<pasta>`.

- `padrao_site.py <site> [--dry]`: aplica no cabeçalho o bloco `<!--padrao-->` (ícones, meta de app, og/twitter) e o link de pular.
- `manifestos.py`: completa o manifest.webmanifest de cada site.
- `icones.py [site] [--force]`: gera os ícones que faltam (ico, 192, 512, Tela de Início, maskable).
- `paginas_apoio.py [site]`: gera privacidade/index.html e 404.html de bolaoloteca, lotoavenida, goldopeixe, carnitabbq1, site-mercadoapple, jcledmidia e roosterfighterbrasil. O texto da Privacidade fica no próprio script: se o site passar a usar outro serviço ou a coletar algo, mudar o texto lá e gerar de novo.
- `qa_sites.py [site] [--w 390,1440] [--shots]`: abre cada página nos dois temas e roda o axe. Precisa de Playwright, Chrome e axe-core (`AXE_JS=<caminho do axe.min.js>`).
- `auditoria_sites.py`: confere arquivos e metadados de todos os sites.

Time no Vermelho, Folhinha do Brasil e BetTrack têm as próprias ferramentas no repositório de cada um.
