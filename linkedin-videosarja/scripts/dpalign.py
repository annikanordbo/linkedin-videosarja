import numpy as np, wave, re, sys, json
def chunks_from(wav, t0, t1, thr=-55, minsil=0.25, minspeech=0.15):
    w=wave.open(wav); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
    hop=800; db=np.array([20*np.log10(np.sqrt(np.mean(x[i:i+hop]**2))/32768+1e-12) for i in range(0,len(x)-hop,hop)])
    sp=db>thr; segs=[]; i=int(t0*20)
    while i<int(t1*20):
        if sp[i]:
            j=i
            while j<len(sp) and sp[j]: j+=1
            segs.append([i/20,j/20]); i=j
        else: i+=1
    m=[]
    for a,b in segs:
        if m and a-m[-1][1]<minsil: m[-1][1]=b
        else: m.append([a,b])
    return [s for s in m if s[1]-s[0]>=minspeech]
def syl(t): return max(1,len(re.findall(r"[aeiouyäö]+",t.lower()))+len(re.findall(r"\d",t))*2)
def align(ch, ph):
    S=[syl(p) for p in ph]; D=[b-a for a,b in ch]; rate=sum(S)/sum(D)
    n,m=len(ph),len(ch); INF=1e18
    dp=[[INF]*(m+1) for _ in range(n+1)]; bk=[[None]*(m+1) for _ in range(n+1)]; dp[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            if dp[i][j]>=INF: continue
            for k in range(1,5):
                if i+k>n: break
                s=sum(S[i:i+k])
                for l in range(1,6):
                    if j+l>m: break
                    d=ch[j+l-1][1]-ch[j][0]
                    c=dp[i][j]+(s/rate-d)**2+0.3*(k-1)+0.2*(l-1)
                    if c<dp[i+k][j+l]: dp[i+k][j+l]=c; bk[i+k][j+l]=(i,j)
    out=[]; i,j=n,m
    while (i,j)!=(0,0):
        pi,pj=bk[i][j]; out.append((ch[pj][0],ch[j-1][1],ph[pi:i])); i,j=pi,pj
    return list(reversed(out)), dp[n][m], rate
if __name__=="__main__":
    cfg=json.load(open(sys.argv[1]))
    ch=chunks_from(cfg["wav"],cfg["t0"],cfg["t1"])
    groups,cost,rate=align(ch,cfg["phrases"])
    print("rate",round(rate,2),"cost",round(cost,2))
    for a,b,p in groups: print(f"{a:6.2f} {b:6.2f}  {' | '.join(p)}")
    json.dump([[a,b,p] for a,b,p in groups],open(cfg["out"],"w"),ensure_ascii=False)
