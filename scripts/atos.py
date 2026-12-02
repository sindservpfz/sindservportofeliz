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
    path=Path('atos-oficiais.json'); old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}; cache=old.get('edicoes',{}); errors=[]; links={}
    # URLs de edições oficiais verificadas manualmente podem ser cadastradas neste arquivo.
    seeds=Path('scripts/atos-fontes.json')
    if seeds.exists():
        links.update(json.loads(seeds.read_text(encoding='utf-8')))
    try:
        r=session.get(URL,timeout=45); r.raise_for_status()
    except requests.RequestException as e:
        errors.append('Consulta automática indisponível: '+str(e))
        r=None
    for a in (BeautifulSoup(r.text,'html.parser').select('a[href]') if r is not None else []):
        u=urljoin(r.url,a['href']); label=a.get_text(' ',strip=True)
        if urlparse(u).scheme=='https' and urlparse(u).path.lower().endswith('.pdf') and 'diario oficial' in norm(label): links[u]=label
    if not links: errors.append('Nenhuma edição disponível para consulta nesta execução.')
    added=0
    for u,label in [(u,label) for u,label in links.items() if u not in cache][:20]:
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
            added+=1
        except Exception as e: errors.append(label+': '+str(e))
    # SAPL: normas legislativas, sem depender do download dos PDFs.
    sapl='https://sapl.portofeliz.sp.leg.br'
    try:
        for page in range(1,101):
            response=session.get(sapl+'/api/norma/normajuridica/',params={'page':page},timeout=30)
            response.raise_for_status()
            data=response.json()
            for item in data['results']:
                title=item.get('__str__') or 'Norma '+str(item['id'])
                detail=item.get('link_detail_backend') or '/norma/'+str(item['id'])
                link=urljoin(sapl,detail)
                if urlparse(link).hostname!='sapl.portofeliz.sp.leg.br': continue
                t=title+' — '+(item.get('ementa') or '')
                cats=['Leis e decretos'] if re.search(r'\b(lei|decreto)\b',norm(title)) else []
                cats=list(dict.fromkeys(cats+[k for k,v in patterns.items() if re.search(v,norm(t))]))
                if not cats: continue
                entry={'titulo':'Câmara Municipal — '+title,'paginas':[{'pagina':1,'categorias':cats,'texto':t}],'sem_texto':0}
                if cache.get(link)!=entry:
                    cache[link]=entry
                    added+=1
            if not data.get('results'): break
            if not (data.get('next') or data.get('pagination',{}).get('next_page')): break
        else:
            errors.append('SAPL: limite de 100 páginas atingido; acervo histórico pode estar incompleto.')
        print('Consulta SAPL concluída.')
    except Exception as e:
        errors.append('Consulta SAPL indisponível: '+str(e))
    now=datetime.now(timezone.utc).isoformat()
    if not cache: errors.append('Nenhuma edição pôde ser lida até o momento.')
    for warning in errors: print('::warning::'+warning)
    path.write_text(json.dumps({'atualizado':now if added or not errors else old.get('atualizado'),'ultima_tentativa':now,'edicoes':cache,'avisos':errors},ensure_ascii=False),encoding='utf-8')
if __name__=='__main__': main()
