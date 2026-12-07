"""Gera site/dados.json para o painel (precos, historico e noticias).

O navegador busca o preco ao vivo na CoinGecko; este arquivo e o reserva
(quando a API recusa) e traz as noticias, que o navegador nao consegue ler
direto do Google News. Nao contem nenhum dado da carteira.
"""

import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

SAIDA = Path(__file__).resolve().parent / "site" / "dados.json"

PALAVRAS_IMPACTO = [
    "queda", "cai", "despenca", "derrete", "alta", "dispara", "sobe", "recorde",
    "fed", "juros", "etf", "sec", "regula", "liquida", "hack", "quantic",
    "imposto", "proib", "baleia", "crash", "tarifa", "infla",
]


def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "btc-painel/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def coingecko(path, params):
    url = "https://api.coingecko.com/api/v3" + path + "?" + urllib.parse.urlencode(params)
    for tentativa in range(3):
        try:
            return json.loads(http_get(url))
        except Exception:
            if tentativa == 2:
                raise
            time.sleep(10 * (tentativa + 1))


def serie(moeda, dias):
    d = coingecko("/coins/bitcoin/market_chart", {"vs_currency": moeda, "days": dias})
    return [[int(ms), round(p, 2)] for ms, p in d["prices"]]


def noticias(qtd=8):
    q = urllib.parse.quote("bitcoin when:1d")
    url = f"https://news.google.com/rss/search?q={q}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    try:
        root = ET.fromstring(http_get(url))
    except Exception:
        return []
    itens = []
    for item in root.iter("item"):
        titulo = (item.findtext("title") or "").strip()
        fonte = (item.findtext("source") or "").strip()
        if fonte and titulo.endswith(" - " + fonte):
            titulo = titulo[: -len(" - " + fonte)]
        if not titulo:
            continue
        peso = sum(p in titulo.lower() for p in PALAVRAS_IMPACTO)
        itens.append({
            "peso": peso,
            "ordem": len(itens),
            "titulo": titulo,
            "fonte": fonte,
            "link": (item.findtext("link") or "").strip(),
            "data": (item.findtext("pubDate") or "").strip(),
        })
    itens.sort(key=lambda x: (-x["peso"], x["ordem"]))
    vistos, saida = set(), []
    for it in itens:
        chave = it["titulo"].lower()[:60]
        if chave in vistos:
            continue
        vistos.add(chave)
        saida.append({k: it[k] for k in ("titulo", "fonte", "link", "data", "peso")})
        if len(saida) == qtd:
            break
    return saida


def main():
    dados = {"atualizado": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        p = coingecko("/simple/price", {"ids": "bitcoin", "vs_currencies": "usd,brl"})["bitcoin"]
        dados["preco"] = {"usd": p["usd"], "brl": p["brl"]}
        time.sleep(3)
        dados["usd_1d"] = serie("usd", "1")
        dados["series_brl"] = {}
        for dias in ("1", "7", "30", "365"):
            time.sleep(3)
            dados["series_brl"][dias] = serie("brl", dias)
    except Exception as e:  # o painel ainda mostra o preco ao vivo pelo navegador
        print("Aviso: CoinGecko falhou:", e)
    dados["noticias"] = noticias()
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"OK: {len(dados['noticias'])} noticias, preco={dados.get('preco')}")


if __name__ == "__main__":
    main()
