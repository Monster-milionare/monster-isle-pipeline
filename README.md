# Monster Isle: postagem automática

Todo dia às 18h31 (Brasília) o GitHub posta o vídeo do dia no **YouTube (Shorts)** e no **Instagram (Reels)**.
O **TikTok** não libera postagem automática para conta pequena: ele é programado semana a semana no TikTok Studio.

- `calendario.json`: o vídeo, o título e a legenda de cada dia. Só sai o que tiver `"aprovado": true`.
- `videos/`: os vídeos em pedaços de 3,6 MB (`.part00`, `.part01`...) e o `.sha256` de cada um.
- `state/publicados.json`: o que já saiu (id do YouTube e do Instagram de cada dia).
- Regras do briefing: só posta vídeo aprovado, o jogo já saiu (16+), sem prometer o que o jogo não tem,
  YouTube SEMPRE marcado como "não é conteúdo para crianças".

## Ligar (uma vez)

1. **YouTube:** rode `autorizar_youtube.py` no seu computador (instruções no topo do arquivo) e salve o
   resultado no secret `YOUTUBE_TOKEN_JSON`.
2. **Instagram:** a conta @monsterislee precisa ser Profissional (Criador ou Empresa) e ligada a uma Página do
   Facebook. Gere o token do mesmo jeito do Plano B e salve os secrets `IG_ACCESS_TOKEN` e `IG_USER_ID`.

Sem um dos secrets, aquela rede é pulada e a outra continua.
