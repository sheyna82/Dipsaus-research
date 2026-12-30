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



def public_candidate(candidate, price, metadata, session, close_at, captured_at, expires_at):
    """Adapt only a verified public, completed-session observation, never a paper fill."""
    symbol = candidate["symbol"]
    venue = {"NMS":"XNAS", "NGM":"XNAS", "NCM":"XNAS", "NYQ":"XNYS"}.get(metadata.get("exchangeName"))
    if (not venue or metadata.get("symbol") != symbol or metadata.get("currency") != "USD"
            or metadata.get("instrumentType") != "EQUITY"):
        raise ValueError("unverified listing identity")
    if candidate.get("signal_session") != session or not close_at <= captured_at < expires_at:
        raise ValueError("session or timestamp")
    if not math.isfinite(price) or price <= 0:
        raise ValueError("last completed session price")
    support, resistance = candidate.get("invalid"), candidate.get("target")
    if support is not None and not 0 < support < price:
        support = None
    if resistance is not None and not price < resistance:
        resistance = None
    return validate(dict(
        instrument=dict(symbol=symbol, venue=venue), currency="USD",
        source=["public_observation", "research"], observed_at=close_at.isoformat(),
        price=price, reason=(f"Public research WATCH; {candidate['sector']} / {candidate['route']}; "
                             f"completed session {session}; captured {captured_at.isoformat()}; "
                             "levels provisional, independent live broker check required.")[:300],
        levels=dict(support=support, resistance=resistance), expires_at=expires_at.isoformat(),
    ))


def publish_current(path):
    """Reuse the existing independent discovery; do not write research ledgers or submit orders."""
    from pathlib import Path
    from zoneinfo import ZoneInfo
    import os
    import tempfile
    import pandas_market_calendars as mcal
    import yfinance as yf
    from research_integrated_prospective_discovery import discover

    now = datetime.now(timezone.utc)
    local_day = now.astimezone(ZoneInfo("America/New_York")).date()
    schedule = mcal.get_calendar("NYSE").schedule(start_date=local_day, end_date=local_day+timedelta(days=10))
    if schedule.empty or schedule.index[0].date() != local_day or now < schedule.market_close.iloc[0]:
        print("NO_CURRENT_COMPLETED_SESSION; no candidate file changes")
        return
    if len(schedule) < 2:
        raise ValueError("Unable to determine next session expiry")
    day = str(local_day)
    close_at = schedule.market_close.iloc[0].to_pydatetime()
    expires_at = schedule.market_close.iloc[1].to_pydatetime()
    discovered = discover(dry=False)  # No backfilled or dry-run findings.
    if discovered.get("session") != day or discovered.get("dry") is not False:
        raise ValueError("Not the current independently observed closed session")
    rows, skipped = [], []
    for finding in discovered["candidates"]:
        try:
            ticker = yf.Ticker(finding["symbol"])
            history = ticker.history(period="5d", interval="1d", auto_adjust=False, raise_errors=True)
            meta = ticker.get_history_metadata()
            if history.empty or str(history.index[-1].date()) != day:
                raise ValueError("daily source lacks the current completed session")
            captured = datetime.now(timezone.utc)
            rows.append(public_candidate(finding, float(history.Close.iloc[-1]), meta, day,
                                         close_at, captured, expires_at))
        except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
            skipped.append((finding["symbol"], str(exc)))
    if skipped:
        # Keep the prior file intact when any selected candidate cannot be verified.
        raise RuntimeError(f"Candidate source verification failed: {skipped}")
    target = Path(path)
    existing = json.loads(target.read_text()) if target.exists() else []
    # An empty successful scan is valid. Expiry is never reset on old quotes.
    current = merge(existing+rows, datetime.now(timezone.utc))
    payload = json.dumps(current, indent=2, allow_nan=False)+"\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as handle:
        temporary = handle.name
        handle.write(payload)
    os.replace(temporary, target)
    print(f"PUBLIC_EXCHANGE session={day} universe={discovered['universe']} "
          f"discovery_blocked={len(discovered['blocked'])} verified_new={len(rows)} active={len(current)}")


def adapter_test():
    observed = datetime(2026,12,30,21,tzinfo=timezone.utc)
    candidate = dict(symbol="TEST", signal_session="2026-12-30", sector="XLK",
                     route="test", invalid=99, target=106)
    meta = dict(symbol="TEST", exchangeName="NMS", currency="USD", instrumentType="EQUITY")
    row = public_candidate(candidate,100,meta,"2026-12-30",observed,observed+timedelta(minutes=30),observed+timedelta(days=1))
    assert row["instrument"]["venue"]=="XNAS" and row["price"]==100
    assert row["levels"]==dict(support=99,resistance=106)
    assert merge([row,row],observed+timedelta(hours=1))==[row]
    assert not merge([row],observed+timedelta(days=1))
    for bad in [{**meta,"symbol":"OTHER"},{**meta,"currency":"EUR"},{**meta,"exchangeName":"UNKNOWN"}]:
        try:
            public_candidate(candidate,100,bad,"2026-12-30",observed,observed+timedelta(minutes=30),observed+timedelta(days=1))
        except ValueError:
            pass
        else:
            raise AssertionError("unverified identity accepted")
    try:
        public_candidate(candidate,100,meta,"2026-12-29",observed,observed+timedelta(minutes=30),observed+timedelta(days=1))
    except ValueError:
        pass
    else:
        raise AssertionError("wrong session accepted")
    print("PUBLIC_ADAPTER_PASS")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish-current", metavar="PATH")
    args = parser.parse_args()
    if args.publish_current:
        publish_current(args.publish_current)
    else:
        selftest()
        adapter_test()
