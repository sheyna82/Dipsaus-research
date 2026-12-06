"""Public-only historical replay; no live scheduling or alerts."""
import json, urllib.request, urllib.parse, math
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from research_candidate_exchange import validate, merge
DAY='2026-12-04'
GROUPS={
 'XNAS':('USD','America/New_York','',('NMS','NGM','NCM'),'NVDA MSFT AMZN AMD AAPL META AVGO'),
 'XNYS':('USD','America/New_York','',('NYQ',),'IBM JPM CAT DIS XOM CRM'),
 'XAMS':('EUR','Europe/Amsterdam','.AS',('AMS',),'ASML ASM ADYEN INGA PHIA'),
 'XETR':('EUR','Europe/Berlin','.DE',('GER',),'SAP SIE ALV DTE BAS IFX')}
def get(ticker):
    url='https://query1.finance.yahoo.com/v8/finance/chart/'+urllib.parse.quote(ticker)+'?range=5d&interval=1m&includePrePost=false'
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=20) as f: return json.load(f)['chart']['result'][0]
def scan(symbol,venue,config):
    currency,tz,suffix,exchanges,_=config
    zone=ZoneInfo(tz); d=get(symbol+suffix); m=d['meta']
    if m.get('symbol')!=symbol+suffix or m.get('currency')!=currency or m.get('exchangeName') not in exchanges: raise ValueError('identity')
    q=d['indicators']['quote'][0]; sessions={}
    for i,t in enumerate(d['timestamp']):
        dt=datetime.fromtimestamp(t,zone)
        h,l,c,v=[q[k][i] for k in ('high','low','close','volume')]
        if all(type(x) in (float,int) and math.isfinite(x) for x in (h,l,c,v)) and min(h,l,c)>0 and v>=0:
            sessions.setdefault(dt.date().isoformat(),[]).append((t,h,l,c,v))
    prior=[k for k in sessions if k<DAY]
    if not prior or DAY not in sessions: raise ValueError('missing sessions')
    prev=sessions[max(prior)][-1][3]; rows=sessions[DAY]
    if len(rows)<180: raise ValueError('incomplete session')
    low=min(x[2] for x in rows); close=rows[-1][3]
    drop=low/prev-1; rebound=close/low-1
    audit=dict(symbol=symbol,venue=venue,drop=drop,rebound=rebound,previous_close=prev,close=close,bars=len(rows))
    # Broad discovery only, not a confirmed entry.
    if drop>-.01 or rebound<.008: return None,audit
    observed=datetime.fromisoformat(DAY+'T'+('16:00:00' if currency=='USD' else '17:30:00')).replace(tzinfo=zone).astimezone(timezone.utc)
    expiry=datetime.fromisoformat('2026-12-07T'+('09:30:00' if currency=='USD' else '09:00:00')).replace(tzinfo=zone).astimezone(timezone.utc)
    row=validate(dict(instrument=dict(symbol=symbol,venue=venue),currency=currency,source=['research'],observed_at=observed.isoformat(),price=close,reason=f'Historical Yahoo 1m recovery: low {drop:.2%} vs prior close, rebound {rebound:.2%}; unconfirmed',levels=dict(support=None,resistance=None),expires_at=expiry.isoformat()))
    return row,audit
def main():
    rows=[]; audit=[]; errors=[]
    for venue,config in GROUPS.items():
        for symbol in config[-1].split():
            try:
                row,a=scan(symbol,venue,config);audit.append(a)
                if row: rows.append(row)
            except Exception as e: errors.append(dict(symbol=symbol,venue=venue,error=type(e).__name__))
    rows=merge(rows,datetime.fromisoformat('2026-12-05T00:00:00+00:00'))
    p=Path('research/cooperative');p.mkdir(parents=True,exist_ok=True)
    (p/'candidates.json').write_text(json.dumps(rows,indent=2,allow_nan=False))
    (p/'generation-audit.json').write_text(json.dumps(dict(day=DAY,mode='HISTORICAL_ONLY',scanned=audit,errors=errors,selected=len(rows)),indent=2))
    print('SCANNED',len(audit),'SELECTED',len(rows),'ERRORS',errors)
    assert not errors and len(audit)==sum(len(c[-1].split()) for c in GROUPS.values())
if __name__=='__main__': main()
