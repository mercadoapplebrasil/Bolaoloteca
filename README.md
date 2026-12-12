# Bolão Loteca

Site do bolão da Loteca: https://bolaoloteca.com.br

## Atualizar

Tudo fica no `dados.json`: `concurso`, `premio`, `especial`, `fechamento` (com `-03:00`), `prazos`, `bolao` (`formato`, `cotas`, `restam`, `valor` e, se houver, `app`) e os 14 `jogos` (`casa`, `fora`, `quando`, `b` = palpite do bolão, como "1", "1X" ou "1X2").

Depois dos jogos, preencha em cada jogo `r` ("1", "X" ou "2") e `placar` ("2 x 1"): a conferência do bolão aparece sozinha. As cotas só mudam com o print oficial da Caixa.

O `index.html` é editado direto no repositório. O concurso, o cartão do bolão e os 14 jogos são desenhados pelo navegador a partir do `dados.json`, relido a cada abertura: se só o `dados.json` mudar, o site continua certo. Cada jogo precisa também de `ini` (data e hora de início, com `-03:00`): sem ele não há placar ao vivo, contagem nem notificação.
