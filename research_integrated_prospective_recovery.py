"""Group D: observational only; never alters A-C portfolios."""
import math
from datetime import datetime
from research_integrated_prospective_monitor import held_sessions
from research_integrated_prospective_feed import pair

def review(row,bars,observed_at):
    if row["status"] not in ("WATCH_PENDING","RECOVERY_WATCH"):return row["status"]
    n=held_sessions(row["rejected_at"],observed_at)
    if n>=5:
        row["status"]="EXPIRED";return row["status"]
    if len(bars)<4 or bars.index[-1].date()!=datetime.fromisoformat(observed_at).date():raise ValueError("Missing current daily bar")
    higher_low=bars.Low.iloc[-1]>bars.Low.iloc[-2]
    reclaim=bars.Close.iloc[-1]>bars.High.iloc[-2]
    row.setdefault("checks",{})[observed_at[:10]]=dict(at=observed_at,higher_low=bool(higher_low),reclaim=bool(reclaim),sessions=n)
    if higher_low and reclaim:
        if row["status"]=="WATCH_PENDING":
            row["status"]="RECOVERY_WATCH";row["recovery_at"]=observed_at
    return row["status"]

def revalidate(row,review_quote,fill_quote,fx,review_fx=None):
    if row["status"]!="RECOVERY_WATCH":raise ValueError("No recovery signal")
    q=pair(review_quote,fill_quote)
    if review_quote["symbol"]!=row["symbol"] or datetime.fromisoformat(review_quote["bar_start"])<=datetime.fromisoformat(row["recovery_at"]):raise ValueError("Noncausal recovery")
    if held_sessions(row["rejected_at"],q["fill_at"])>=5:
        row["status"]="EXPIRED";return False
    if not math.isfinite(fx) or fx<=0:raise ValueError("Invalid FX")
    review_fx=fx if review_fx is None else review_fx
    if not math.isfinite(review_fx) or review_fx<=0:raise ValueError("Invalid review FX")
    def econ(price,fx):
        px=price*1.001;qty=math.floor(3490*fx/px)
        gain=qty*(row["target"]*.999-px)/fx-20
        risk=qty*(px-row["invalid"]*.999)/fx+20
        return dict(qty=qty,gain=gain,risk=risk,eligible=qty>0 and price>row["invalid"] and gain>=150 and risk>0 and gain/risk>=2)
    a,b=econ(q["review"],review_fx),econ(q["fill"],fx)
    eligible=a["eligible"] and b["eligible"]
    row.setdefault("revalidations",[]).append(dict(quotes=q,fx=fx,review_fx=review_fx,review=a,fill=b,eligible=eligible))
    if eligible:row["status"]="RECOVERED_ELIGIBLE"
    return eligible

def selftest():
    import pandas as pd
    row=dict(symbol="TEST",status="WATCH_PENDING",rejected_at="2026-12-07T10:00:00-05:00",target=110,invalid=98)
    bars=pd.DataFrame(dict(Low=[94,95,96,97],High=[98,99,100,103],Close=[97,98,99,102]),index=pd.to_datetime(["2026-12-03","2026-12-04","2026-12-07","2026-12-08"]))
    assert review(row,bars,"2026-12-08T16:30:00-05:00")=="RECOVERY_WATCH"
    a=dict(symbol="TEST",price=100,bar_start="2026-12-09T09:35:00-05:00",bar_end="2026-12-09T09:36:00-05:00",observed_at="2026-12-09T09:36:10-05:00")
    b=dict(a,bar_start="2026-12-09T09:37:00-05:00",bar_end="2026-12-09T09:38:00-05:00",observed_at="2026-12-09T09:38:10-05:00")
    assert revalidate(row,a,b,1.08,1.07)
    assert row["status"]=="RECOVERED_ELIGIBLE"
    assert row["revalidations"][0]["review_fx"]==1.07
    print("RECOVERY_SYNTHETIC_PASS")
if __name__=="__main__":selftest()
