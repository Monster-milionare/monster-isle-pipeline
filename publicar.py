#!/usr/bin/env python3
"""Monster Isle: posta o video do dia no YouTube (Shorts) e no Instagram (Reels).

- calendario.json diz o video de cada dia (so posta o que tiver "aprovado": true).
- Os videos ficam em videos/<arquivo>.partNN (pedacos de 3,6 MB) e sao juntados aqui.
- 1 post por dia. Se um dia ficou para tras, posta o mais antigo pendente (um por dia).
- YouTube precisa do secret YOUTUBE_TOKEN_JSON; Instagram de IG_ACCESS_TOKEN e IG_USER_ID.
  Sem o secret, aquela rede e pulada (a outra segue).
- TikTok nao tem API para conta pequena: e programado a mao no TikTok Studio.

Uso:  python publicar.py            -> posta o do dia (se ainda nao postou hoje)
      python publicar.py --dia 3    -> forca o dia 3 (completa as redes que faltarem)
      python publicar.py --teste    -> so mostra o que faria
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent
CAL = RAIZ / "calendario.json"
PUB = RAIZ / "state" / "publicados.json"
VIDEOS = RAIZ / "videos"
BRT = ZoneInfo("America/Sao_Paulo")


def _ler(p, padrao):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return padrao


def _gravar(pub):
    PUB.parent.mkdir(exist_ok=True)
    PUB.write_text(json.dumps(pub, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def montar_video(arquivo: str) -> Path:
    partes = sorted(VIDEOS.glob(arquivo + ".part*"))
    if not partes:
        raise RuntimeError(f"nenhum pedaco de {arquivo} em videos/")
    saida = Path("/tmp") / arquivo
    with open(saida, "wb") as f:
        for p in partes:
            f.write(p.read_bytes())
    sha = VIDEOS / (arquivo + ".sha256")
    if sha.exists():
        esperado = sha.read_text().split()[0]
        real = hashlib.sha256(saida.read_bytes()).hexdigest()
        if real != esperado:
            raise RuntimeError(f"{arquivo}: video montado diferente do original (falta pedaco?)")
    print(f"[monster] video montado: {saida.name} ({saida.stat().st_size // 1024} KB, {len(partes)} pedacos)")
    return saida


def descricao(cal, post) -> str:
    return f"{post['legenda']}\n\n{cal.get('hashtags', '')}".strip()


def tem_youtube():
    return bool(os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()) or (RAIZ / "token.json").exists()


def tem_instagram():
    return bool(os.environ.get("IG_ACCESS_TOKEN", "").strip() and os.environ.get("IG_USER_ID", "").strip())


def escolher(cal, pub, hoje, forcar=None):
    posts = [p for p in cal["posts"] if p.get("aprovado") and not p.get("manual") and p.get("arquivo")]
    if forcar is not None:
        return next((p for p in posts if p["dia"] == forcar), None), "forcado"
    redes = [r for r, ok in (("youtube", tem_youtube()), ("instagram", tem_instagram())) if ok]
    if not redes:
        return None, "nenhuma rede configurada (faltam os secrets)"
    # completa a rede que faltou num post ja comecado (ex.: Instagram falhou ontem)
    for p in posts:
        reg = pub.get(str(p["dia"]), {})
        if reg and any(not reg.get(r) for r in redes) and p["data"] <= hoje:
            return p, "completar rede que faltou"
    postou_hoje = any(v.get("data_post") == hoje for v in pub.values())
    if postou_hoje:
        return None, "ja postou hoje"
    for p in posts:
        if p["data"] <= hoje and not pub.get(str(p["dia"])):
            return p, "do dia" if p["data"] == hoje else f"atrasado (era {p['data']})"
    return None, "nada pendente ate hoje"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dia", type=int)
    ap.add_argument("--teste", action="store_true")
    a = ap.parse_args()

    cal, pub = _ler(CAL, {"posts": []}), _ler(PUB, {})
    hoje = datetime.now(BRT).date().isoformat()
    post, motivo = escolher(cal, pub, hoje, a.dia)
    print(f"[monster] hoje {hoje}: {motivo}" + (f" -> dia {post['dia']} ({post['arquivo']})" if post else ""))
    if not post or a.teste:
        return 0

    video = montar_video(post["arquivo"])
    reg = pub.setdefault(str(post["dia"]), {})
    reg.setdefault("data_post", hoje)
    erros = 0

    if not reg.get("youtube"):
        if tem_youtube():
            try:
                if os.environ.get("YOUTUBE_TOKEN_JSON") and not (RAIZ / "token.json").exists():
                    (RAIZ / "token.json").write_text(os.environ["YOUTUBE_TOKEN_JSON"], encoding="utf-8")
                import youtube
                vid = youtube.enviar(video, post["titulo_youtube"], descricao(cal, post),
                                     para_criancas=post.get("para_criancas", False))
                reg["youtube"] = vid
                reg["youtube_em"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                print(f"[monster] YouTube OK: https://youtube.com/shorts/{vid}")
            except Exception as exc:
                erros += 1
                print(f"[monster] YouTube ERRO: {str(exc)[:300]}")
        else:
            print("[monster] YouTube pulado: falta o secret YOUTUBE_TOKEN_JSON")

    if not reg.get("instagram"):
        if tem_instagram():
            import instagram
            ig = instagram.postar(video, descricao(cal, post))
            if ig:
                reg["instagram"] = ig
                reg["instagram_em"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                print(f"[monster] Instagram OK: {ig}")
            else:
                erros += 1
        else:
            print("[monster] Instagram pulado: faltam os secrets IG_ACCESS_TOKEN e IG_USER_ID")

    if not reg.get("youtube") and not reg.get("instagram"):
        pub.pop(str(post["dia"]), None)      # nada saiu: nao marca o dia como postado
    _gravar(pub)
    try:
        (RAIZ / "token.json").unlink()
    except Exception:
        pass
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
