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
                def corrigir_entidade(m):
                    nome=m.group(1).decode("ascii")
                    if nome in ("amp","lt","gt","quot","apos"): return m.group(0)
                    valor=html.unescape("&"+nome+";")
                    if valor=="&"+nome+";": return b"&amp;"+m.group(1)+b";"
                    return "".join("&#%d;" % ord(c) for c in valor).encode("ascii")
                raw=re.sub(rb"&([A-Za-z][A-Za-z0-9]+);", corrigir_entidade, raw)
                raiz=ET.fromstring(raw)
            entradas=raiz.findall(".//item")
            if not entradas: raise ValueError("Feed sem itens RSS")
            sucesso+=1
            for item in entradas:
                titulo=(item.findtext("title") or "").strip()
                link=(item.findtext("link") or "").strip()
                if not titulo or not relevante(titulo) or urlsplit(link).hostname not in ("www12.senado.leg.br","www.senado.leg.br"): continue
                if not link.startswith("https://"): continue
                try: data=parsedate_to_datetime(item.findtext("pubDate")).astimezone(timezone.utc).isoformat()
                except (ValueError,TypeError): continue
                itens[link]={"titulo":titulo,"url":link,"fonte":fonte,"data":data}
        except Exception as erro: print(f"{fonte}: {erro}")
    if not sucesso: raise SystemExit("Nenhuma fonte respondeu com RSS válido; arquivo preservado.")
    noticias=sorted(itens.values(),key=lambda n:n["data"],reverse=True)[:40]
    ARQUIVO.write_text(json.dumps({"noticias":noticias},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
