import sys,numpy as np; sys.path.insert(0,"src")
from scipy.stats import kstest, norm
from anchored_hedging import *
S0,K,R,SIG,T,n,N=100.,100.,.05,.2,1.,25,15000; dt=T/n
def cev(s0,mu,beta,sig0,n,N,seed):
    # local vol sigma(S)=sig0*(S/100)^(beta-1), exact-in-step lognormal with frozen vol
    rng=np.random.default_rng(seed); out=np.empty((n+1,N)); out[0]=s0
    for j in range(n):
        sv=sig0*(out[j]/100.)**(beta-1); z=rng.standard_normal(N)
        out[j+1]=out[j]*np.exp((mu-.5*sv**2)*dt+sv*np.sqrt(dt)*z)
    return out
for gen,name in ((lambda sd: simulate_gbm(S0,.55,SIG,T,n,N,seed=sd),"GBM Sharpe 2.5"),
                 (lambda sd: cev(S0,.15,0.0,SIG,n,N,sd),"local vol sigma~1/S")):
    tr,te=gen(1),gen(2)
    print(f"\n== {name} ==")
    for sdeg in (0,2):
        ks=[];cov=[]
        for j in (0,6,12,18,24):
            m=LocationScaleReturnModel.fit(tr[j],tr[j+1],dt,0,sdeg)
            a=np.log(te[j+1]/te[j])/dt; z=(a-m.m(te[j]))/m.s(te[j])
            emp=np.sort(m.z); u=np.searchsorted(emp,z)/emp.size   # PIT vs train empirical law
            ks.append(kstest(u,"uniform").pvalue)
            q=np.quantile(emp,[.025,.975]); cov.append(np.mean((z<q[0])|(z>q[1])))
        print(f" s_degree={sdeg}: OOS PIT KS p-values {np.round(ks,3)} | test exceedances of train 2.5/97.5% {np.round(cov,4)} (nominal 0.05)")
# does the nodes result survive estimated (empirical) Z and train/test separation?
call=lambda s: np.maximum(s-K,0.)
for sh in (0.,2.5):
    mu=R+sh*SIG; truth=lrm_price_gbm_grid(S0,call,mu,SIG,R,T,n)[0]; res=[]
    for seed in (100,101,102):
        tr=simulate_gbm(S0,mu,SIG,T,n,N,seed=seed)
        mn=martingale_nodes(tr,R,dt,N,seed=seed+1000)
        h=VarianceHMC(R,dt,call,innovation="empirical",n_quad=200,basis_factory=HingeFactory(16)).fit(tr,nodes=mn)
        res.append(100*(h.price/truth-1))
    print(f"Sharpe {sh}: empirical Z + martingale nodes, hinge16 price err vs truth {np.round(res,3)} %")
