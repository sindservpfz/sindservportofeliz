import feedparser
import calendar, json, re, unicodedata, urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime, timezone, timedelta

FONTES = [
 ("Senado Federal", "https://www12.senado.leg.br/noticias/feed/todasnoticias/RSS", ("www12.senado.leg.br","www.senado.leg.br")),
 ("Agência Câmara", "https://www.camara.leg.br/noticias/rss/dinamico/ADMINISTRACAO-PUBLICA", ("www.camara.leg.br","www2.camara.leg.br")),
 ("Agência Câmara", "https://www.camara.leg.br/noticias/rss/dinamico/TRABALHO-E-PREVIDENCIA", ("www.camara.leg.br","www2.camara.leg.br")),
 ("Câmara Municipal de Porto Feliz", "https://www.portofeliz.sp.leg.br/institucional/noticias/RSS", ("www.portofeliz.sp.leg.br","portofeliz.sp.leg.br")),
 ("Prefeitura de Porto Feliz", "https://ecrie20.com.br/portofeliz.sp.gov.br/feed.xml", ("portofeliz.sp.gov.br","www.portofeliz.sp.gov.br")),
 ("Planalto", "https://www.gov.br/planalto/pt-br/acompanhe-o-planalto/noticias/RSS", ("www.gov.br","gov.br")),
 ("PortoPrev", "https://ecrie20.com.br/portoprev.portofeliz.sp.gov.br/feed.xml", ("portoprev.portofeliz.sp.gov.br","www.portoprev.portofeliz.sp.gov.br")),
 ("Ministério da Previdência", "https://www.gov.br/previdencia/pt-br/noticias/RSS", ("www.gov.br","gov.br")),
 ("RPPS", "https://www.gov.br/previdencia/pt-br/assuntos/rpps/copy_of_mais-destaques/RSS", ("www.gov.br","gov.br")),
 ("Ministério da Gestão", "https://www.gov.br/gestao/pt-br/assuntos/noticias/RSS", ("www.gov.br","gov.br")),
 ("Ministério da Educação", "https://www.gov.br/mec/pt-br/assuntos/noticias/RSS", ("www.gov.br","gov.br")),
 ("Agência Câmara — Educação", "https://www.camara.leg.br/noticias/rss/dinamico/EDUCACAO", ("www.camara.leg.br","www2.camara.leg.br")),
 ("Ministério da Saúde", "https://www.gov.br/saude/pt-br/assuntos/noticias/RSS", ("www.gov.br","gov.br")),
 ("Agência Brasil", "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml", ("agenciabrasil.ebc.com.br",)),
 ("STJ", "https://res.stj.jus.br/hrestp-c-portalp/RSS.xml", ("www.stj.jus.br",)),
]
ARQUIVO = Path("noticias-externas.json")
def normal(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii","ignore").decode()
def relevante(s):
    return bool(re.search(r"servidor(?:a|es|as)?(?:\b)|funcionalismo|aposentad|aposentadoria|pensionista|previdencia|reforma administrativa|piso salarial|educacao infantil|portoprev|servico publico|regime proprio|rpps|comprev|gescon|cadprev|magisterio|guarda(?:s)? municip|reajuste salarial|reposicao salarial|plano de carreira|concurso publico|enquadramento funcional|auxiliar(?:es)? de educacao|agentes? comunitarios? de saude|agentes? de combate a endemias|piso da enfermagem|licenca.premio|insalubridade|vale.alimentacao|negociacao coletiva", normal(s)))
def main():
    dados=json.loads(ARQUIVO.read_text(encoding="utf-8")) if ARQUIVO.exists() else {"noticias":[]}
    itens={n["url"]:n for n in dados["noticias"]}
    sucesso=0
    falhas=0
    recebidas=0
    selecionadas=0
    limite=datetime.now(timezone.utc)-timedelta(days=60)
    for fonte,url,hosts in FONTES:
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"SindServ-Porto-Feliz/1.0"})
            with urllib.request.urlopen(req,timeout=30) as resp:
                raw=resp.read(4000000)
            feed=feedparser.parse(raw)
            if not feed.version or not feed.entries:
                raise ValueError("Resposta sem feed reconhecido: "+str(feed.get("bozo_exception","")))
            sucesso+=1
            recebidas+=len(feed.entries)
            aceitas=0
            for item in feed.entries:
                titulo=(item.get("title") or "").strip()
                resumo=re.sub(r"<[^>]*>"," ",item.get("summary") or "")
                link=(item.get("link") or "").strip()
                u=urlsplit(link)
                if not titulo or u.hostname not in hosts or u.scheme not in ("http","https"): continue
                if not relevante(titulo+" "+resumo): continue
                dt=item.get("published_parsed") or item.get("updated_parsed")
                if not dt: continue
                data=datetime.fromtimestamp(calendar.timegm(dt),timezone.utc)
                if data<limite: continue
                link=urlunsplit(("https",u.hostname,u.path,u.query,""))
                itens[link]={"titulo":titulo,"url":link,"fonte":fonte,"data":data.isoformat(),"resumo":resumo[:2000]}
                aceitas+=1
            selecionadas+=aceitas
            print(f"{fonte}: {len(feed.entries)} entradas recebidas, {aceitas} relevantes")
        except Exception as erro:
            falhas+=1
            print(f"::warning::{fonte}: {erro}")
    print(f"Diagnostico: {sucesso}/{len(FONTES)} fontes validas; {falhas} falhas; {recebidas} entradas; {selecionadas} selecionadas")
    if not sucesso: raise SystemExit("Nenhuma fonte respondeu com RSS válido; arquivo preservado.")
    noticias=sorted((n for n in itens.values() if n["data"]>=limite.isoformat() and relevante(n["titulo"]+" "+n.get("resumo",""))),key=lambda n:n["data"],reverse=True)[:100]
    ARQUIVO.write_text(json.dumps({"noticias":noticias},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
