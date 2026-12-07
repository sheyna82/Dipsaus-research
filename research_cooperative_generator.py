"""Public-only historical replay; no live scheduling or alerts."""
import json, urllib.request, urllib.parse, math
from datetime import datetime, timezone, timedelta
import os
import exchange_calendars as xc
from pathlib import Path
from zoneinfo import ZoneInfo
from research_candidate_exchange import validate, merge
DAY=os.environ.get('COOPERATIVE_DAY','live')
MAX_CLOSED_BAR_AGE_MINUTES={'XAMS':18,'XETR':18,'XNAS':3,'XNYS':3}
CAL={'XNAS':'XNYS','XNYS':'XNYS','XAMS':'XAMS','XETR':'XETR'}
def window(venue,now,day=DAY):
    zone=ZoneInfo(GROUPS[venue][1]); cal=xc.get_calendar(CAL[venue]); date=now.astimezone(zone).date().isoformat() if day=='live' else day
    if not cal.is_session(date): return None
    op=cal.session_open(date).to_pydatetime(); cl=cal.session_close(date).to_pydatetime()
    if day=='live' and not op<=now<cl: return None
    expiry=min(cl,now+timedelta(minutes=15)) if day=='live' else cal.session_open(cal.next_session(date)).to_pydatetime()
    return date,op,cl,expiry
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
    now=datetime.now(timezone.utc); w=window(venue,now)
    if w is None: return None,dict(symbol=symbol,venue=venue,status='MARKET_CLOSED')
    day,op,cl,expiry=w
    zone=ZoneInfo(tz); d=get(symbol+suffix); m=d['meta']
    if m.get('symbol')!=symbol+suffix or m.get('currency')!=currency or m.get('exchangeName') not in exchanges: raise ValueError('identity')
    q=d['indicators']['quote'][0]; sessions={}
    for i,t in enumerate(d['timestamp']):
        dt=datetime.fromtimestamp(t,zone)
        h,l,c,v=[q[k][i] for k in ('high','low','close','volume')]
        if all(type(x) in (float,int) and math.isfinite(x) for x in (h,l,c,v)) and min(h,l,c)>0 and v>=0:
            sessions.setdefault(dt.date().isoformat(),[]).append((t,h,l,c,v))
    prior=[k for k in sessions if k<day]
    today=sorted(sessions.get(day,[]))
    rows=[x for x in today if op.timestamp()<=x[0] and x[0]+60<=min(now,cl).timestamp()] if DAY=='live' else today
    freshness={}
    if DAY=='live':
        limit=MAX_CLOSED_BAR_AGE_MINUTES[venue]
        last=today[-1][0] if today else None
        last_closed=rows[-1][0] if rows else None
        reasons=[]
        if not prior or day not in sessions: reasons.append('missing sessions')
        if len(rows)<5: reasons.append('insufficient closed bars')
        if last_closed is not None and now.timestamp()-last_closed-60>limit*60: reasons.append('stale closed bar')
        freshness=dict(interval='1m',minimum_bars=5,max_closed_bar_age_minutes=limit,delayed_research_data=venue in ('XAMS','XETR'),today_bars=len(today),today_raw_bars=sum(datetime.fromtimestamp(t,zone).date().isoformat()==day for t in d['timestamp']),closed_bars=len(rows),last_bar_timestamp=datetime.fromtimestamp(last,timezone.utc).isoformat() if last is not None else None,last_bar_age_minutes=round((now.timestamp()-last)/60,3) if last is not None else None,last_closed_bar_timestamp=datetime.fromtimestamp(last_closed+60,timezone.utc).isoformat() if last_closed is not None else None,last_closed_bar_age_minutes=round((now.timestamp()-last_closed-60)/60,3) if last_closed is not None else None)
        if reasons: return None,dict(symbol=symbol,venue=venue,status='WAIT_FRESH_BARS',reason='; '.join(reasons),**freshness)
    if not prior or day not in sessions: raise ValueError('missing sessions')
    prev=sessions[max(prior)][-1][3]
    if DAY!='live' and len(rows)<180: raise ValueError('incomplete session')
    low=min(x[2] for x in rows); close=rows[-1][3]
    drop=low/prev-1; rebound=close/low-1
    audit=dict(symbol=symbol,venue=venue,drop=drop,rebound=rebound,previous_close=prev,close=close,bars=len(rows),**freshness)
    # Broad discovery only, not a confirmed entry.
    if drop>-.01 or rebound<.008:
        audit.update(status='REJECTED',reason='; '.join(r for condition,r in ((drop>-.01,'drop below minimum'),(rebound<.008,'rebound below minimum')) if condition))
        return None,audit
    audit.update(status='SELECTED',reason='recovery thresholds passed')
    observed=datetime.fromtimestamp(rows[-1][0]+60,timezone.utc) if DAY=='live' else cl
    row=validate(dict(instrument=dict(symbol=symbol,venue=venue),currency=currency,source=['research'],observed_at=observed.isoformat(),price=close,reason=f'{"Live" if DAY=="live" else "Historical"} Yahoo 1m { "delayed research data; " if DAY=="live" and venue in ("XAMS","XETR") else ""}recovery: low {drop:.2%} vs prior close, rebound {rebound:.2%}; unconfirmed',levels=dict(support=None,resistance=None),expires_at=expiry.isoformat()))
    return row,audit
def main():
    rows=[]; audit=[]; errors=[]
    for venue,config in GROUPS.items():
        for symbol in config[-1].split():
            try:
                row,a=scan(symbol,venue,config);audit.append(a)
                if row: rows.append(row)
            except Exception as e: errors.append(dict(symbol=symbol,venue=venue,error=type(e).__name__,message=str(e)))
    rows=merge(rows,datetime.now(timezone.utc) if DAY=='live' else datetime.fromisoformat(DAY+'T23:59:59+00:00'))
    p=Path('research/cooperative');p.mkdir(parents=True,exist_ok=True)
    (p/'candidates.json').write_text(json.dumps(rows,indent=2,allow_nan=False))
    (p/'generation-audit.json').write_text(json.dumps(dict(day=DAY,mode='LIVE_RESEARCH' if DAY=='live' else 'HISTORICAL_ONLY',scanned=audit,errors=errors,selected=len(rows)),indent=2))
    print('SCANNED',len(audit),'SELECTED',len(rows),'ERRORS',errors)
    assert not errors and len(audit)==sum(len(c[-1].split()) for c in GROUPS.values())
if __name__=='__main__':
    assert window('XAMS',datetime.fromisoformat('2026-12-07T08:10:00+00:00'),'live') is not None
    assert window('XNAS',datetime.fromisoformat('2026-12-07T08:10:00+00:00'),'live') is None
    assert window('XETR',datetime.fromisoformat('2026-12-06T08:10:00+00:00'),'live') is None
    assert window('XNAS',datetime.now(timezone.utc),'2026-12-24')[2].hour==18
    main()
