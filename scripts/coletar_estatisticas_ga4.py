import os,json,datetime
from pathlib import Path
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest,DateRange,Metric,Dimension
from google.oauth2.service_account import Credentials
property_id=os.environ['GA4_PROPERTY_ID'].strip()
if not property_id.isdigit(): raise ValueError('ID numérico da propriedade necessário')
creds=Credentials.from_service_account_info(json.loads(os.environ['GA4_CREDENTIALS']),scopes=['https://www.googleapis.com/auth/analytics.readonly'])
client=BetaAnalyticsDataClient(credentials=creds)
def report(start,end,metrics,dimensions=()):
    return client.run_report(RunReportRequest(property='properties/'+property_id,date_ranges=[DateRange(start_date=start,end_date=end)],metrics=[Metric(name=m) for m in metrics],dimensions=[Dimension(name=d) for d in dimensions],limit=10000))
today=datetime.date.today()-datetime.timedelta(days=1)
month=datetime.date(2026,12,1)
rows=[]
while month<=today:
    next_month=(month.replace(day=28)+datetime.timedelta(days=4)).replace(day=1)
    end=min(today,next_month-datetime.timedelta(days=1))
    start_s,end_s=month.isoformat(),end.isoformat()
    r=report(start_s,end_s,['screenPageViews','activeUsers'])
    values=[int(v.value) for v in r.rows[0].metric_values] if r.rows else [0,0]
    events=report(start_s,end_s,['eventCount'],['eventName'])
    counts={r.dimension_values[0].value:int(r.metric_values[0].value) for r in events.rows}
    rows.append(dict(mes=start_s[:7],visualizacoes=values[0],visitantes_ativos=values[1],aberturas_convenios=counts.get('visualizacao_convenio',0),acessos_servicos=counts.get('acesso_servico',0)))
    rows[-1]['beneficios']={k:counts.get('beneficio_'+k.replace('-','_'),0) for k in ['volus-elo','totalpass','famo','constal-saude','constal-habitacao','banco-alfa','juridico','salao-servidor']}
    rows[-1]['servicos']={k:counts.get('servico_'+k,0) for k in ['whatsapp','area_associado','filiacao','holerite_prefeitura','holerite_portoprev','holerite_saae','convenios']}
    rows[-1]['cliques_portal']={k[7:]:v for k,v in counts.items() if k.startswith('portal_')}
    month=next_month
Path('dados/estatisticas-portal.json').write_text(json.dumps(dict(atualizado_ate=today.isoformat(),meses=rows),ensure_ascii=False,indent=2)+'\n')
