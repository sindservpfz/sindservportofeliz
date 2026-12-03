(async function(){
 const home=document.getElementById('resumo-acao'), detail=document.getElementById('atendimentos-dinamicos');
 if(!home&&!detail)return;
 const keys=['presencial','whatsapp','juridico'], labels=['Presenciais','WhatsApp','Jurídicos iniciais'], colors=['#2163b0','#16834e','#d83b40'];
 const sum=rows=>keys.map(k=>rows.reduce((n,r)=>n+r[k],0));
 const total=a=>a.reduce((n,v)=>n+v,0);
 const fmt=n=>n.toLocaleString('pt-BR');
 function el(tag,txt,cls){const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e}
 function bars(rows){const values=sum(rows), wrap=el('div',undefined,'acao-grafico');keys.forEach((k,i)=>{const item=el('div',undefined,'acao-item'), line=el('div');line.append(el('span',labels[i]),el('strong',fmt(values[i])));const track=el('div',undefined,'acao-trilho'), bar=el('span');bar.style.width=(total(values)?100*values[i]/total(values):0)+'%';bar.style.background=colors[i];track.append(bar);item.append(line,track);wrap.append(item)});return wrap}
 try{
 const res=await fetch('dados/atendimentos.json',{cache:'no-store'});if(!res.ok)throw Error('HTTP');const d=await res.json();
 const valid=r=>/^\d{4}-(0[1-9]|1[0-2])$/.test(r.mes)&&keys.every(k=>Number.isSafeInteger(r[k])&&r[k]>=0);
 const hist=d.historico_ilustrativo.filter(r=>valid(r)&&r.mes<'2026-12'), real=d.registros_reais.filter(r=>valid(r)&&r.mes>='2026-12').sort((a,b)=>a.mes.localeCompare(b.mes));
 if(home){const body=home.querySelector('.unified-body'), link=body.querySelector('a');body.replaceChildren(el('p','Janeiro a novembro de 2026 — dados ilustrativos','acao-periodo'),el('h3',fmt(total(sum(hist)))+' atendimentos ilustrativos','acao-total'),bars(hist),el('p','Registros reais desde dezembro de 2026','acao-periodo'),el('h3',real.length?fmt(total(sum(real)))+' atendimentos registrados':'Aguardando primeiro registro','acao-total'));if(real.length)body.append(bars(real));body.append(el('p','Dados ilustrativos não são somados aos registros reais.','acao-nota'),link)}
 if(detail){detail.replaceChildren();for(const [title,rows] of [['Janeiro a novembro de 2026 — histórico ilustrativo',hist],['Registros reais desde dezembro de 2026',real]]){const panel=el('section',undefined,'panel');panel.append(el('h2',title));if(!rows.length){panel.append(el('p','Aguardando primeiro registro.'));detail.append(panel);continue}panel.append(el('h3',fmt(total(sum(rows)))+' atendimentos'),bars(rows));const scroll=el('div',undefined,'scroll'),table=el('table'),head=el('thead'),tr=el('tr');['Mês',...labels,'Total'].forEach(v=>tr.append(el('th',v)));head.append(tr);table.append(head);const tbody=el('tbody');rows.forEach(r=>{const tr=el('tr');tr.append(el('th',r.mes.split('-').reverse().join('/')));const vals=keys.map(k=>r[k]);[...vals,total(vals)].forEach(v=>tr.append(el('td',fmt(v))));tbody.append(tr)});table.append(tbody);scroll.append(table);panel.append(scroll);detail.append(panel)}}
 }catch(e){if(detail)detail.textContent='Dados temporariamente indisponíveis.';if(home){const p=home.querySelector('.acao-nota');if(p)p.textContent='Não foi possível atualizar os dados neste momento.'}}
})();