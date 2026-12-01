import json,re,unicodedata,io
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urljoin,urlparse
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
URL='https://www.portofeliz.sp.gov.br/servicos/diario-oficial'
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
patterns={'Leis e decretos':r'\b(lei|decreto)\s+(?:n[º°o.]?\s*)?\d','Portarias':r'\bportarias?\b','Reajustes salariais':r'reajuste|revisao geral|vencimentos|remuneracao','Nomeações e exonerações':r'nomea|exonera','Concursos públicos':r'concurso publico|processo seletivo','Aposentadorias e pensões':r'aposentadoria|pensao|pensoes'}
def main():
    session=requests.Session(); session.headers['User-Agent']='SindServ Porto Feliz - consulta de publicacoes oficiais'
    r=session.get(URL,timeout=45); r.raise_for_status(); links={}
    for a in BeautifulSoup(r.text,'html.parser').select('a[href]'):
        u=urljoin(r.url,a['href']); label=a.get_text(' ',strip=True)
        if urlparse(u).scheme=='https' and urlparse(u).path.lower().endswith('.pdf') and 'diario oficial' in norm(label): links[u]=label
    if not links: raise RuntimeError('Nenhuma edição PDF encontrada; verificar estrutura da fonte')
    path=Path('atos-oficiais.json'); old=json.loads(path.read_text()) if path.exists() else {}; cache=old.get('edicoes',{}); errors=[]
    for u,label in list(links.items())[:20]:
        if u in cache: continue
        try:
            p=session.get(u,timeout=60); p.raise_for_status(); reader=PdfReader(io.BytesIO(p.content)); rows=[]; unread=0
            for i,page in enumerate(reader.pages,1):
                t=' '.join((page.extract_text() or '').split()); n=norm(t)
                if len(t)<50: unread+=1; continue
                cats=[k for k,v in patterns.items() if re.search(v,n)]
                if cats: rows.append({'pagina':i,'categorias':cats,'texto':t})
            if unread: errors.append(label+': '+str(unread)+' página(s) sem texto extraível')
            if unread==len(reader.pages): continue
            cache[u]={'titulo':label,'paginas':rows,'sem_texto':unread}
        except Exception as e: errors.append(label+': '+str(e))
    if not cache: raise RuntimeError('Nenhuma edição pôde ser lida')
    path.write_text(json.dumps({'atualizado':datetime.now(timezone.utc).isoformat(),'edicoes':cache,'avisos':errors},ensure_ascii=False),encoding='utf-8')
if __name__=='__main__': main()
