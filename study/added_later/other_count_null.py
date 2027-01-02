"""A separate simulation of the question of plans/PLAN_ACCURACY_ALONE.md, written in a review session (an AI system) from a description of the method and the stored rows,
not from null_world.py (plans/PLAN_SECOND_COUNTS.md). First the expected gaps without drawing worlds, for thirteen sources, then 500 worlds for the model.
Usage, inside study/: python3 -I -B added_later/other_count_null.py ."""
import csv, sys, time, numpy as np
from scipy.special import gammaln
from scipy.optimize import minimize, brentq
T0=time.time(); WORLDS=3000; BATCH=500; SEED=7
D=sys.argv[1]+'/results/rows/'; CL='FBDO'
SRC=['the model','boosting','logistic regression','neural network','support vectors','nearest alloys','Omega and size','enthalpy and size','entropy over size','packing','first window','electrons alone','refitted rule']
def say(*a): print(*a,flush=True)
def rd(n): return list(csv.reader(open(D+n+'.csv')))[1:]
named={r['alloy']:r for r in csv.DictReader(open(D+'named.csv'))}
sides={}
for run,test,a,n,*v in rd('sides'):
    if test=='H1 any': sides.setdefault(run,{})[a]=(int(n),np.array([float(x) for x in v]))
J={}
for run,a,c,w,h,*_ in rd('judged'): J.setdefault(run,[]).append((a,CL.index(c),float(w),float(h)))
JT={'second':261,'all':612}
def data(run):
    S=sides[run]; al=list(S); n=np.array([S[a][0] for a in al])
    z=np.array([S[a][1][3:7] for a in al]); h=0.25/(0.25-z.min()); q=0.25+h*(z-0.25)
    zc=np.clip(z,0,None); zc/=zc.sum(1,keepdims=True)
    ja=sorted({x[0] for x in J[run]},key=int); ix=np.array([al.index(a) for a in ja])
    agree=float(np.mean([S[a][1][0] for a in al]))
    agreej=float(np.mean([S[a][1][0] for a in ja]))   # the same on the judged alloys, the only ones a world holds
    return dict(al=al,n=n,q=q,zc=zc,z=z,ja=ja,ix=ix,agree=agree,agreej=agreej)
def fit(cnt):
    N=cnt.sum(1)
    def nll(la):
        a=np.exp(la); A=a.sum()
        return -(np.sum(gammaln(A)-gammaln(N+A))+np.sum(gammaln(cnt+a)-gammaln(a)))
    r=minimize(nll,np.zeros(4),method='L-BFGS-B'); return np.exp(r.x)
def gapsum(w,hits,call):
    sup=(call[...,None]==np.arange(4))
    s1=(w*sup).sum(1); s0=(w*~sup).sum(1); h1=(hits*sup).sum(1); h0=(hits*~sup).sum(1)
    least=np.minimum(s1,s0); ok=least>0
    d=np.where(ok,h1/np.where(s1>0,s1,1)-h0/np.where(s0>0,s0,1),0)
    return 100*(np.where(ok,least,0)*d).sum(1)/np.where(ok,least,0).sum(1)
def observed(run,d):
    out={}
    for who in SRC:
        s=np.zeros((4,2)); h=np.zeros((4,2))
        for a,c,w,hh in J[run]:
            y=int(CL.index(named[a][who])==c); s[c,y]+=w; h[c,y]+=hh
        least=s.min(1); ok=least>0
        gap=100*float((least[ok]*(h[ok,1]/s[ok,1]-h[ok,0]/s[ok,0])).sum()/least[ok].sum())
        calls=np.array([CL.index(named[a][who]) for a in d['ja']])
        out[who]=dict(gap=gap,acc=float(d['z'][d['ix'],calls].mean()),freq=np.bincount(calls,minlength=4)/len(calls))
    return out
def temper(P,tau):
    W=np.where(P>0,np.power(np.clip(P,1e-12,1),tau),0.0); return W/W.sum(-1,keepdims=True)
def world(run,d,obs,kind,counts,sources,worlds,seed):
    rng=np.random.default_rng(seed); ix=d['ix']; m=len(ix); nj=d['n'][ix]
    base=d['q'] if counts=='recorded' else d['zc']
    cnt=(d['n'][:,None]*base); alpha=fit(cnt); post=alpha+cnt[ix]
    def draw(k,r):
        if kind=='observed': return np.broadcast_to(d['zc'][ix],(k,m,4))
        g=r.gamma(np.broadcast_to(post,(k,m,4))); return g/g.sum(2,keepdims=True)
    cal=draw(2000 if kind!='observed' else 1,np.random.default_rng(seed+1)); tau=1.0
    if kind=='matched':                                   # own extra check: sharpen the fitted shares until two reports agree as often as in the rows
        tau=brentq(lambda t:float((temper(cal,t)**2).sum(2).mean())-d['agreej'],0.05,20); cal=temper(cal,tau)
    top=float(cal.max(2).mean())
    frac=JT[run]/nj.sum(); mj=np.clip(np.round(frac*nj).astype(int),1,nj)
    setting={}
    for who in sources:
        acc=obs[who]['acc']; freq=obs[who]['freq']
        a0=float((cal*freq).sum(2).mean()); s=min(max((acc-a0)/(top-a0),0.0),1.0)
        f=lambda g: float((temper(cal,g)*cal).sum(2).mean())
        g=60.0 if f(60.0)<=acc else (0.0 if f(0.0)>=acc else brentq(lambda t:f(t)-acc,0.0,60.0,xtol=1e-3))
        setting[who]=(s,g,freq)
    res={(who,form):[] for who in sources for form in ('anywhere','mixed')}; agr=[]
    for b in range(worlds//BATCH):
        P=draw(BATCH,rng)
        if kind=='matched': P=temper(P,tau)
        P=P/P.sum(2,keepdims=True)
        k=rng.multinomial(np.broadcast_to(nj,(BATCH,m)),P)
        agr.append(((k*(k-1)).sum(2)/(nj*(nj-1))).mean(1))
        left=np.broadcast_to(mj,(BATCH,m)).copy(); rest=np.broadcast_to(nj,(BATCH,m)).copy(); jk=np.zeros((BATCH,m,4),int)
        for c in range(3):                                # judged reports drawn without replacement among the n
            rest=rest-k[...,c]
            jk[...,c]=rng.hypergeometric(k[...,c],rest,left); left=left-jk[...,c]
        jk[...,3]=left
        w=jk/mj[None,:,None]; hits=w*np.clip(k-1,0,None)/(nj-1)[None,:,None]
        modal=np.argmax(P+rng.random(P.shape)*1e-12,2)
        for who in sources:
            s,g,freq=setting[who]
            other=np.minimum(np.searchsorted(np.cumsum(freq),rng.random((BATCH,m)),side='right'),3)
            res[who,'anywhere'].append(gapsum(w,hits,np.where(rng.random((BATCH,m))<s,modal,other)))
            W=temper(P,g)
            res[who,'mixed'].append(gapsum(w,hits,np.minimum((rng.random((BATCH,m))[...,None]>np.cumsum(W,2)).sum(2),3)))
    res={k:np.concatenate(v) for k,v in res.items()}
    return alpha,tau,top,float(np.concatenate(agr).mean()),frac,res
def summ(x): return '%.1f [%.1f, %.1f]'%(np.nanmean(x),np.nanpercentile(x,2.5),np.nanpercentile(x,97.5))
def block(kind,counts,sources,worlds,seed):
    for run in DS:
        alpha,tau,top,agr,frac,res=world(run,DS[run],OB[run],kind,counts,sources,worlds,seed)
        say('WORLD',run,kind,counts,'alpha',alpha.round(3),'tau',round(tau,3),'reach',round(100*top,2),'agree',round(100*agr,2),'fraction judged',round(frac,3),round(time.time()-T0,1))
        for who in sources:
            g=OB[run][who]['gap']
            for form in ('anywhere','mixed'):
                x=res[who,form]
                say('SIM',run,kind,counts,who,'|',form,summ(x),'| obs',round(g,1),'ABOVE' if g>np.nanpercentile(x,97.5) else 'BELOW' if g<np.nanpercentile(x,2.5) else 'inside')
# ---- small run: expected values first (no worlds), then 500 worlds for the model only
K=1500
DS={r:data(r) for r in ('second','all')}; OB={r:observed(r,DS[r]) for r in DS}
for run,d in DS.items():
    obs=OB[run]; ix=d['ix']; m=len(ix)
    say('OBS',run,'judged',m,'reports',int(d['n'][ix].sum()),'rows agree all',round(100*d['agree'],2),'judged',round(100*d['agreej'],2),
        'observed-shares expected agree all',round(100*float((d['zc']**2).sum(1).mean()),2),'judged',round(100*float((d['zc'][ix]**2).sum(1).mean()),2))
    for counts in ('corrected','recorded'):
        base=d['q'] if counts=='recorded' else d['zc']; cnt=d['n'][:,None]*base; alpha=fit(cnt); post=alpha+cnt
        A=post.sum(1); ag=(post*(post+1)).sum(1)/(A*(A+1))
        say('FIT',run,counts,'alpha',alpha.round(3),'fitted expected agree all',round(100*float(ag.mean()),2),'judged',round(100*float(ag[ix].mean()),2))
    base=d['zc']; cnt=d['n'][:,None]*base; post=fit(cnt)+cnt
    g=np.random.default_rng(99).gamma(np.broadcast_to(post[ix],(K,m,4))); P=g/g.sum(2,keepdims=True)
    for world_name,Pw in (('fitted',P),('observed',d['zc'][ix][None])):
        top=float(Pw.max(2).mean()); modal=(Pw==Pw.max(2,keepdims=True)); modal=modal/modal.sum(2,keepdims=True)
        say('REACH',run,world_name,round(100*top,2))
        for who in SRC:
            acc=obs[who]['acc']; freq=obs[who]['freq']
            a0=float((Pw*freq).sum(2).mean()); s=min(max((acc-a0)/(top-a0),0.0),1.0)
            f=lambda t: float((temper(Pw,t)*Pw).sum(2).mean())
            gg=60.0 if f(60.0)<=acc else (0.0 if f(0.0)>=acc else brentq(lambda t:f(t)-acc,0.0,60.0,xtol=1e-3))
            out=[]
            for v in (s*modal+(1-s)*freq, temper(Pw,gg)):
                s1=(Pw*v).mean(0).sum(0); h1=(Pw**2*v).mean(0).sum(0); s0=(Pw*(1-v)).mean(0).sum(0); h0=(Pw**2*(1-v)).mean(0).sum(0)
                least=np.minimum(s1,s0); ok=least>0
                out.append(100*float((least[ok]*(h1[ok]/s1[ok]-h0[ok]/s0[ok])).sum()/least[ok].sum()))
            say('EXP',run,world_name,who,'| right',round(100*acc,2),'| anywhere',round(out[0],2),'mixed',round(out[1],2),'| observed gap',round(obs[who]['gap'],2),round(time.time()-T0,1))
say('closed form done',round(time.time()-T0,1))
block('fitted','corrected',['the model'],500,SEED)
block('observed','corrected',['the model'],500,SEED)
say('done',round(time.time()-T0,1))
