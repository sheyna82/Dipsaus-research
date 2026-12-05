"""Public-only candidate exchange; no private input or execution."""
import json, math, re
from datetime import datetime, timezone, timedelta
FIELDS={'instrument','currency','source','observed_at','price','reason','levels','expires_at'}
def stamp(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    if t.tzinfo is None: raise ValueError('timezone required')
    return t
def clean(x):
    if isinstance(x,str): return x.strip()
    if isinstance(x,list): return [clean(v) for v in x]
    if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
    return x

def validate(x):
    x=clean(x)
    if set(x)!=FIELDS: raise ValueError('unexpected fields')
    if set(x['instrument'])!={'symbol','venue'}: raise ValueError('instrument')
    if not re.fullmatch(r'[A-Z0-9.\-]{1,15}',x['instrument']['symbol']) or x['instrument']['venue'] not in {'XNAS','XNYS','XETR','XAMS'}: raise ValueError('identity')
    if x['currency'] not in {'USD','EUR'}: raise ValueError('currency')
    if not isinstance(x['source'],list) or not x['source'] or any(s not in {'original','research','public_observation','synthetic'} for s in x['source']): raise ValueError('source')
    if not isinstance(x['reason'],str) or not 1<=len(x['reason'])<=300: raise ValueError('reason')
    if set(x['levels'])!={'support','resistance'}: raise ValueError('levels')
    for v in [x['price'],*x['levels'].values()]:
        if v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v<=0): raise ValueError('price')
    if x['price'] is None: raise ValueError('missing price')
    if not stamp(x['observed_at'])<stamp(x['expires_at']): raise ValueError('expiry')
    return x
def merge(rows,now):
    out={}
    for x in rows:
        x=validate(x)
        if stamp(x['expires_at'])<=now or stamp(x['observed_at'])>now: continue
        k=(x['instrument']['venue'],x['instrument']['symbol'])
        old=out.get(k)
        if old and old['currency']!=x['currency']: raise ValueError('currency conflict')
        newest=max([old,x] if old else [x],key=lambda y:stamp(y['observed_at']))
        out[k]={**newest,'source':sorted(set(x['source']+(old['source'] if old else [])))}
    return list(out.values())
def selftest():
    now=datetime(2026,12,5,tzinfo=timezone.utc)
    x=dict(instrument=dict(symbol='TEST',venue='XNAS'),currency='USD',source=['synthetic'],observed_at=(now-timedelta(hours=1)).isoformat(),price=50,reason='Synthetic recovery',levels=dict(support=49,resistance=53),expires_at=(now+timedelta(hours=1)).isoformat())
    assert len(merge([x,x],now))==1
    assert merge([x],now+timedelta(hours=2))==[]
    assert merge([x],now-timedelta(hours=2))==[]
    for bad in [{**x,'private_field':'test'},{**x,'price':float('nan')},{**x,'instrument':{'symbol':'TEST','venue':'UNKNOWN'}}]:
        try: validate(bad)
        except ValueError: pass
        else: raise AssertionError('invalid accepted')
    assert set(merge([x,{**x,'source':['research']}],now)[0]['source'])=={'synthetic','research'}
    padded={**x,'currency':' USD ','instrument':{'symbol':' TEST ','venue':' XNAS '},'source':[' synthetic '],'reason':' Synthetic recovery '}
    assert validate(padded)==x
    assert len(merge([padded,x],now))==1
    print('CANDIDATE_EXCHANGE_PASS')
if __name__=='__main__': selftest()
