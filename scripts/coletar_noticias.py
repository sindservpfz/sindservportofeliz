import html, json, re, unicodedata, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

FONTES = {"Senado Federal": "https://www12.senado.leg.br/noticias/feed/todasnoticias"}
ARQUIVO = Path("noticias-externas.json")
def normal(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii","ignore").decode()
def relevante(s):
    return bool(re.search(r"servidor(?:es)? public|funcionalismo|aposentad|aposentadoria|pensionista|previdencia|reforma administrativa|piso salarial|educacao infantil|portoprev", normal(s)))
def main():
    dados=json.loads(ARQUIVO.read_text()) if ARQUIVO.exists() else {"noticias":[]}
    itens={n["url"]:n for n in dados["noticias"]}
    sucesso=0
    for fonte,url in FONTES.items():
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"SindServ-Porto-Feliz/1.0"})
            with urllib.request.urlopen(req,timeout=30) as resp:
                raw=resp.read(4000000)
            import feedparser
            feed=feedparser.parse(raw)
            if not feed.entries or not feed.version:
                raise ValueError("Resposta sem feed reconhecido: "+str(feed.get("bozo_exception","")))
            entradas=feed.entries
            print(f"{fonte}: {len(entradas)} entradas; formato {feed.version}")
            sucesso+=1
            for item in entradas:
                titulo=(item.get("title") or "").strip()
                link=(item.get("link") or "").strip()
                if not titulo or not relevante(titulo) or urlsplit(link).hostname not in ("www12.senado.leg.br","www.senado.leg.br"): continue
                if not link.startswith("https://"): continue
                try: data=parsedate_to_datetime(item.get("published") or item.get("updated")).astimezone(timezone.utc).isoformat()
                except (ValueError,TypeError): continue
                itens[link]={"titulo":titulo,"url":link,"fonte":fonte,"data":data}
        except Exception as erro: print(f"{fonte}: {erro}")
    if not sucesso: raise SystemExit("Nenhuma fonte respondeu com RSS válido; arquivo preservado.")
    noticias=sorted(itens.values(),key=lambda n:n["data"],reverse=True)[:40]
    ARQUIVO.write_text(json.dumps({"noticias":noticias},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
