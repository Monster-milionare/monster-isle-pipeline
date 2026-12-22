#!/usr/bin/env python3
"""Gera o token do canal Monster Isle (rodar 1x no computador do Andre).

1. Coloque nesta pasta o mesmo client_secret.json que voce usou nos outros canais
   (Google Cloud > a API do YouTube ja esta ligada la).
2. Rode:  pip install google-auth-oauthlib   e depois   python autorizar_youtube.py
3. O navegador abre: entre com a conta do Monster Isle, ESCOLHA O CANAL Monster Isle e aceite.
4. Copie TUDO o que aparecer no final e cole num secret novo do repositorio:
   GitHub > monster-isle-pipeline > Settings > Secrets and variables > Actions > New repository secret
   Nome: YOUTUBE_TOKEN_JSON
Nao mande esse texto para ninguem nem cole no chat: ele da acesso ao canal.
"""
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
Path("token.json").write_text(creds.to_json(), encoding="utf-8")
print("\n===== copie daqui ate o fim e cole no secret YOUTUBE_TOKEN_JSON =====\n")
print(creds.to_json())
