import json,sys,datetime as dt,calendar
BRT=dt.timezone(dt.timedelta(hours=-3))
def loc(s): return dt.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(BRT).date()
def easter(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;mo=(h+l-7*m+114)//31;da=((h+l-7*m+114)%31)+1;return dt.date(y,mo,da)
def hol(y):
    e=easter(y);fx=[(1,1),(3,19),(3,25),(4,13),(4,21),(5,1),(8,15),(9,7),(10,12),(11,2),(11,15),(11,20),(12,25)]
    return {dt.date(y,m,d) for m,d in fx}|{e-dt.timedelta(48),e-dt.timedelta(47),e-dt.timedelta(2),e+dt.timedelta(60)}
def du(a,b):
    H=hol(a.year)|hol(b.year); return sum(1 for i in range((b-a).days+1) if (x:=a+dt.timedelta(i)).weekday()<5 and x not in H)
today=dt.datetime.now(BRT).date()
a1=today.replace(day=1); pm_end=a1-dt.timedelta(1); p1=pm_end.replace(day=1)
pend=p1.replace(day=min(today.day,pm_end.day)); mend=today.replace(day=calendar.monthrange(today.year,today.month)[1])
D={};W={}
for f in sys.argv[1].split(','):
    for d in json.load(open(f))['data']: D[d['id']]=d
for f in sys.argv[2].split(','):
    for d in json.load(open(f))['data']: W[d['id']]=d
assert min(loc(d['createdAt']) for d in D.values())<p1, 'paginas insuficientes'
SIM={'WcxWlzifX','mwi7JCo_R','EeMnAaOGS','m7CQyOICC','pVNx0qsfs','NHWNsHgsA'};REU={'EeMnAaOGS','m7CQyOICC','pVNx0qsfs','NHWNsHgsA'}
def pdate(sd):
    if not sd or not isinstance(sd,str): return None
    for f in (lambda s: dt.date.fromisoformat(s[:10]), lambda s: dt.datetime.strptime(s[:10],'%d/%m/%Y').date()):
        try: return f(sd)
        except ValueError: pass
    return None
def met(a,b):
    ds=[d for d in D.values() if a<=loc(d['createdAt'])<=b]
    v=sum(1 for d in ds if (d.get('value') or 0)>0)
    c=0
    for d in W.values():
        day=pdate((d.get('customFields') or {}).get('data_da_assinatura')) or loc(d['wonLostDate'])
        if a<=day<=b: c+=1
    return dict(leads=len(ds),sem=len(ds)-v,com=v,sim=sum(d['stageId'] in SIM for d in ds),reu=sum(d['stageId'] in REU or 52276 in (d.get('tagIds') or []) for d in ds),con=c)
A=met(a1,today);P=met(p1,pend);dA=du(a1,today);dP=du(p1,pend)
fmt=lambda x:'s/ dia útil' if x is None else f"{x:.1f}".replace('.',',')
def var(x,y): return 's/ base' if (x is None or y is None or y==0) else ('+' if x/y-1>=0 else '')+f"{(x/y-1)*100:.1f}".replace('.',',')+'%'
M=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro']
ma,mp=M[today.month-1].capitalize(),M[p1.month-1].capitalize()
L=lambda n,k:f"{n}: {A[k]} x {P[k]} ({var(A[k],P[k])})"
dv=lambda x,d: x/d if d else None
la,lp=dv(A['leads'],dA),dv(P['leads'],dP); ca,cp=dv(A['con'],dA),dv(P['con'],dP)
print(f"""*Relatório Comercial 9Energia*
*Funil Tráfego Pago*
{today:%d/%m/%Y}, 20h

*Calendário*
{ma}: dia {today.day} de {mend.day} | {dA} de {du(a1,mend)} dias úteis
{mp} (1 a {pend.day}): {dP} dias úteis

*Indicadores*  {ma} x {mp} (var.)
{L('Leads','leads')}
{L('Não conectaram (sem valor)','sem')}
{L('Informaram o valor','com')}
{L('Simulações','sim')}
{L('Reuniões marcadas','reu')}
{L('Contratos assinados','con')}

*Média por dia útil*
Leads: {fmt(la)} x {fmt(lp)} ({var(la,lp)})
Contratos: {fmt(ca)} x {fmt(cp)} ({var(ca,cp)})

Obs: simulações e reuniões contam a etapa atual do card; leads movidos para Perdidos ou Repescagem saem da conta.""")
