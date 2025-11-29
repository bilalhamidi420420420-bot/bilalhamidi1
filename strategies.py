
def vote_signal(ind):
    score=0
    if ind['ema9']>ind['ema21']: score+=2
    else: score-=2
    if ind['rsi14']<35: score+=1
    elif ind['rsi14']>65: score-=1
    if ind['macd_hist']>0: score+=1
    else: score-=1
    if score>=2: return {'vote':'buy','score':score}
    if score<=-2: return {'vote':'sell','score':score}
    return {'vote':'neutral','score':score}
