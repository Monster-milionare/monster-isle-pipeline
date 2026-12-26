"""Envio de Shorts para o canal do Monster Isle (YouTube Data API v3).
O token.json vem do secret YOUTUBE_TOKEN_JSON (gerado 1x com autorizar_youtube.py)."""
from pathlib import Path

import google.auth.transport.requests
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

RAIZ = Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def _cred():
    creds = Credentials.from_authorized_user_file(str(RAIZ / "token.json"))
    if not creds.valid and creds.refresh_token:
        creds.refresh(google.auth.transport.requests.Request())
    return creds


def enviar(video: Path, titulo: str, descricao: str, para_criancas: bool = False) -> str:
    yt = build("youtube", "v3", credentials=_cred())
    body = {
        "snippet": {"title": titulo[:100], "description": descricao[:4900],
                    "tags": ["roblox", "monster isle", "roblox games", "monsters"],
                    "categoryId": "20"},          # Games
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": para_criancas},
    }
    media = MediaFileUpload(str(video), chunksize=-1, resumable=True)
    return yt.videos().insert(part="snippet,status", body=body, media_body=media).execute()["id"]
