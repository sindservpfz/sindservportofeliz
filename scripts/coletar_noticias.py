import feedparser
import calendar, json, re, unicodedata, urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, urljoin
from html.parser import HTMLParser
from zoneinfo import ZoneInfo
from datetime import datetime, timezone, timedelta

FONTES = [
 ("FESPUMEB — Bahia", "https://www.fespumeb.org.br/rss.php", ("fespumeb.org.br","www.fespumeb.org.br")),
 ("CONFETAM — portal nacional", "https://confetam.org.br/feed/", ("confetam.org.br","www.confetam.org.br")),

 ("FESMIG — Minas Gerais", "https://fesmig.org.br/feed/", ("fesmig.org.br","www.fesmig.org.br")),
 ("FESERP-MS", "https://www.feserpms.org.br/feed/", ("feserpms.org.br","www.feserpms.org.br")),
 ("FESISMERS — Rio Grande do Sul", "https://www.fesismers.com/blog-feed.xml", ("fesismers.com","www.fesismers.com")),
 ("CSPB", "https://cspb.org.br/rss.php", ("cspb.org.br","www.cspb.org.br")),

 ("FETAM Ceará", "https://fetamce.org.br/feed/", ("fetamce.org.br","www.fetamce.org.br")),
 ("FETRAM Santa Catarina", "https://fetram-sc.org.br/feed/", ("fetram-sc.org.br","www.fetram-sc.org.br")),
 ("FETRAMESC", "https://fetramesc.com.br/feed/", ("fetramesc.com.br","www.fetramesc.com.br")),
 ("FESSPMEMT — Mato Grosso", "https://fesspmemt.com.br/feed/", ("fesspmemt.com.br","www.fesspmemt.com.br")),

 ("SISEMP — Palmas", "https://www.sisemp.org.br/feed/", ("sisemp.org.br","www.sisemp.org.br")),

 ("SINDSPREF — Maceió", "https://sindspref.com.br/feed/", ("sindspref.com.br","www.sindspref.com.br")),
 ("SINDSERM — Teresina", "https://sindsermteresina.com.br/feed/", ("sindsermteresina.com.br","www.sindsermteresina.com.br")),
 ("Sindsaúde Goiás", "https://sindsaude.com.br/feed/", ("sindsaude.com.br","www.sindsaude.com.br")),

 ("SIMPA — Porto Alegre", "https://simpa.org.br/feed/", ("simpa.org.br","www.simpa.org.br")),
 ("SINTRASEM — Florianópolis", "https://sintrasem.org.br/feed/", ("sintrasem.org.br","www.sintrasem.org.br")),
 ("SINDSMUVI — Vitória", "https://sindsmuvi.com.br/feed/", ("sindsmuvi.com.br","www.sindsmuvi.com.br")),
 ("SISEP-RIO — Rio de Janeiro", "https://siseprio.org.br/feed/", ("siseprio.org.br","www.siseprio.org.br")),

 ("SINDSEP — São Paulo", "https://www.sindsep-sp.org.br/feed/", ("sindsep-sp.org.br","www.sindsep-sp.org.br")),
 ("SINDIBEL — Belo Horizonte", "https://sindibel.com.br/feed/", ("sindibel.com.br","www.sindibel.com.br")),
 ("SISMUC — Curitiba", "https://sismuc.org.br/feed/", ("sismuc.org.br","www.sismuc.org.br")),
 ("SINDSEPS — Salvador", "https://sindseps.com.br/feed/", ("sindseps.com.br","www.sindseps.com.br")),
 ("SINDIFORT — Fortaleza", "https://www.sindifort.org.br/blog-feed.xml", ("sindifort.org.br","www.sindifort.org.br")),

 ("SINSERI — Itaquaquecetuba", "https://sinseri.com.br/feed/", ("sinseri.com.br","www.sinseri.com.br")),

 ("SISPUMB — Botucatu", "https://sispumb.com.br/feed/", ("sispumb.com.br","www.sispumb.com.br")),
 ("SINDMUNI — Rio Claro", "https://www.sindmuni.com.br/blog-feed.xml", ("sindmuni.com.br","www.sindmuni.com.br")),

 ("SINDSERV — Iperó", "https://sindservipero.com.br/feed/", ("sindservipero.com.br","www.sindservipero.com.br")),
 ("SSPMAS — Araçoiaba e região", "https://sspmas.com.br/feed/", ("sspmas.com.br","www.sspmas.com.br")),

 ("STSPMP — Paulínia", "https://stspmp.com/feed/", ("stspmp.com","www.stspmp.com")),
 ("SINSERM — Bauru", "https://sinserm.com.br/feed/", ("sinserm.com.br","www.sinserm.com.br")),
 ("Municipais de Piracicaba", "https://www.smunicipais.org.br/feed/", ("smunicipais.org.br","www.smunicipais.org.br")),

 ("SINDSEPA — Araras", "https://sindsepararas.org.br/site/feed/", ("sindsepararas.org.br","www.sindsepararas.org.br")),

 ("SINDSPAM — São Carlos", "https://sindspam.com.br/feed/", ("sindspam.com.br","www.sindspam.com.br")),
 ("SINDSERV — São José dos Campos", "https://www.sindserv.org.br/feed/", ("sindserv.org.br","www.sindserv.org.br")),
 ("SINDSERV — Santo André", "https://sindservsantoandre.org/feed/", ("sindservsantoandre.org","www.sindservsantoandre.org")),

 ("SINTRAPP — Presidente Prudente", "https://sintrapp.com.br/feed/", ("sintrapp.com.br","www.sintrapp.com.br")),
 ("SINDEMA — Diadema", "https://www.sindema.org.br/feed/", ("sindema.org.br","www.sindema.org.br")),
 ("SINDSERV — São Bernardo do Campo", "https://sindservsbc.org.br/feed/", ("sindservsbc.org.br","www.sindservsbc.org.br")),
 ("SISMAR — Araraquara", "https://www.sismar.org/blog-feed.xml", ("sismar.org","www.sismar.org")),
 ("FETAM-SP", "https://www.fetamsaopaulo.com.br/blog-feed.xml", ("fetamsaopaulo.com.br","www.fetamsaopaulo.com.br")),

 ("Blog do Servidor — Correio Braziliense", "https://blogs.correiobraziliense.com.br/servidor/feed/", ("blogs.correiobraziliense.com.br",)),
 ("CNTE", "https://cnte.org.br/feed/", ("cnte.org.br","www.cnte.org.br","cnte.cut.org.br")),

 ("STSPMB — Servidores de Boituva", "https://stspmb.org/feed/", ("stspmb.org","www.stspmb.org")),

 ("SISMI — Servidores de Itu", "https://sismi.com.br/feed/", ("sismi.com.br","www.sismi.com.br")),
 ("DIAP", "https://diap.org.br/index.php/noticias/noticias?format=feed&type=rss", ("diap.org.br","www.diap.org.br")),

 ("FUPESP", "https://fupesp.org.br/feed/", ("fupesp.org.br","www.fupesp.org.br")),
 ("CONFETAM", "https://confetam.cut.org.br/feed/", ("confetam.cut.org.br",)),

 ("FESSPMESP", "https://fesspsp.com.br/feed/", ("fesspsp.com.br","www.fesspsp.com.br")),
 ("Sindicato dos Servidores de Sorocaba", "https://sspms.com.br/site2025/feed/", ("sspms.com.br","www.sspms.com.br")),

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
    return bool(re.search(r"servidor(?:a|es|as)?(?:\b)|funcionalismo|aposentad|aposentadoria|pensionista|previdencia|reforma administrativa|piso salarial|educacao infantil|portoprev|servico publico|regime proprio|rpps|comprev|gescon|cadprev|magisterio|guarda(?:s)? municip|reajuste salarial|reposicao salarial|plano de carreira|concurso publico|enquadramento funcional|auxiliar(?:es)? de educacao|agentes? comunitarios? de saude|agentes? de combate a endemias|piso da enfermagem|licenca.premio|insalubridade|vale.alimentacao|negociacao coletiva|prova de vida|conselhos? de gestao|conselhos? fiscal|holerite|reajuste de beneficios", normal(s)))
PAGINAS = {
    "Prefeitura de Porto Feliz": "https://portofeliz.sp.gov.br/noticias",
    "PortoPrev": "https://portoprev.portofeliz.sp.gov.br/noticias",
}

class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.textos = []
        self.ignorar = 0
        self.em_h1 = False
        self.h1 = []
    def handle_starttag(self, tag, attrs):
        if tag == "h1": self.em_h1 = True
        if tag in ("script", "style"): self.ignorar += 1
        if tag == "a":
            href = dict(attrs).get("href")
            if href: self.links.append(href)
    def handle_endtag(self, tag):
        if tag == "h1": self.em_h1 = False
        if tag in ("script", "style"): self.ignorar = max(0, self.ignorar-1)
    def handle_data(self, data):
        if not self.ignorar and data.strip():
            self.textos.append(data.strip())
            if self.em_h1: self.h1.append(data.strip())

def ler_pagina(url, hosts):
    req=urllib.request.Request(url,headers={"User-Agent":"SindServ-Porto-Feliz/1.0"})
    with urllib.request.urlopen(req,timeout=15) as resp:
        if urlsplit(resp.geturl()).hostname not in hosts:
            raise ValueError("Redirecionamento fora do portal oficial")
        raw=resp.read(2000000).decode(resp.headers.get_content_charset() or "utf-8",errors="replace")
    p=Pagina()
    p.feed(raw)
    return p

def coleta_municipal(fonte, hosts, limite):
    base=PAGINAS[fonte]
    pagina=ler_pagina(base,hosts)
    links=[]
    for href in pagina.links:
        u=urlsplit(urljoin(base,href))
        if u.scheme=="https" and u.hostname in hosts and re.fullmatch(r"/noticias/[^/]+/[^/]+/?",u.path):
            link=urlunsplit(("https",u.hostname,u.path.rstrip("/"),"",""))
            if link not in links: links.append(link)
    if not links: raise ValueError("Nenhum link de materia identificado")
    resultados=[]
    lidas=0
    for link in links[:12]:
        try:
            p=ler_pagina(link,hosts)
            texto=" ".join(p.textos)
            m=re.search(r"\b(\d{2}/\d{2}/\d{4})\s+às\s+(\d{1,2})h(\d{2})",texto)
            if not m: continue
            data=datetime.strptime(m[1]+" "+m[2]+":"+m[3],"%d/%m/%Y %H:%M").replace(tzinfo=ZoneInfo("America/Sao_Paulo")).astimezone(timezone.utc)
            lidas+=1
            if not limite<=data<=datetime.now(timezone.utc): continue
            # Use only the article heading, not navigation or footer text.
            titulo=" ".join(p.h1).strip()
            if not titulo: continue
            if not relevante(titulo): continue
            resultados.append({"titulo":titulo,"url":link,"fonte":fonte,"data":data.isoformat()})
        except Exception as erro:
            print(f"::warning::{fonte}: materia nao lida: {erro}")
    if not lidas: raise ValueError("Nenhuma materia com data verificavel")
    return resultados,lidas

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
            print(f"::warning::{fonte}: RSS: {erro}")
            if fonte in PAGINAS:
                try:
                    novos,lidas=coleta_municipal(fonte,hosts,limite)
                    for n in novos: itens[n["url"]]=n
                    sucesso+=1
                    recebidas+=lidas
                    selecionadas+=len(novos)
                    print(f"{fonte}: HTML: {lidas} materias datadas, {len(novos)} relevantes")
                    continue
                except Exception as erro_html:
                    print(f"::warning::{fonte}: HTML: {erro_html}")
            falhas+=1
    print(f"Diagnostico: {sucesso}/{len(FONTES)} fontes validas; {falhas} falhas; {recebidas} entradas; {selecionadas} selecionadas")
    if not sucesso: raise SystemExit("Nenhuma fonte respondeu com RSS válido; arquivo preservado.")
    noticias=sorted((n for n in itens.values() if n["data"]>=limite.isoformat() and relevante(n["titulo"]+" "+n.get("resumo",""))),key=lambda n:n["data"],reverse=True)[:100]
    ARQUIVO.write_text(json.dumps({"noticias":noticias},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
