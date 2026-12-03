SAMPLE={"XLI":["CAT","DE","HON","GE","ETN","UPS","FDX","UNP","CSX","RTX","LMT","NOC","GD","BA","MMM","EMR","PH","ROK","ITW","PCAR"],
"XLC":["META","GOOGL","NFLX","DIS","CMCSA","TMUS","VZ","T","EA","TTWO","CHTR","OMC"],
"XLE":["XOM","CVX","COP","EOG","SLB","HAL","OXY","MPC","VLO","PSX","DVN","FANG","BKR","KMI","WMB"]}
BASELINE_SYMBOLS={s for symbols in SAMPLE.values() for s in symbols}
SAMPLE.update({
"XLK":["NVDA","MSFT","AAPL","AVGO","AMD","CRM","ORCL","ADBE","NOW","MU","AMAT","LRCX"],
"XLF":["JPM","BAC","WFC","C","GS","MS","BLK","SCHW","AXP","V","MA","USB"],
"XLV":["LLY","UNH","JNJ","ABBV","MRK","PFE","AMGN","GILD","TMO","DHR","ISRG","ABT"],
"XLB":["LIN","APD","SHW","FCX","NEM","NUE","STLD","VMC","MLM","DD"],
"XLP":["PG","KO","PEP","COST","WMT","MDLZ","CL","KMB","GIS","KHC"],
"XLY":["AMZN","TSLA","HD","LOW","MCD","SBUX","NKE","BKNG","TJX","GM","F","MAR"],
"XLU":["NEE","DUK","SO","AEP","EXC","SRE","D","XEL","ED","PEG"],
"XLRE":["PLD","AMT","EQIX","WELL","SPG","O","DLR","PSA","AVB","EQR"]})
RETIRED={"EA":{"effective":"2026-08-05","source":"https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-545"}}
