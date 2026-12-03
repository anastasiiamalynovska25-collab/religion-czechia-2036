import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import t
# Expected harmonised IVS trend codes; inspect official dictionary before running.
def run(paths):
    cols=['S003','S020','S002VS','X002','S017','F050','F024','F028']
    frames=[]
    for p in paths:
        p=Path(p)
        if p.suffix=='.sav':
            import pyreadstat
            d,_=pyreadstat.read_sav(str(p),usecols=cols)
        elif p.suffix=='.dta': d=pd.read_stata(p,columns=cols,convert_categoricals=False)
        else: d=pd.read_csv(p,usecols=cols,low_memory=False)
        frames.append(d.loc[d.S003==203].copy())
    d=pd.concat(frames,ignore_index=True)
    d=d[d.S020.between(1981,2025)&(d.S002VS>0)&(d.S017>0)].copy()
    d['cohort']=pd.cut(d.X002.where(d.X002.between(1900,2010)),[1899,1945,1964,1980,1996,2010],labels=['pre-1946','1946–1964','1965–1980','1981–1996','1997–2010'])
    for name,col,valid,yes in [('believing','F050',[1,2],[1]),('belonging','F024',[1,2],[1]),('practice','F028',list(range(1,9)),[1,2,3])]:
        d[name]=np.where(d[col].isin(valid),d[col].isin(yes).astype(float),np.nan)
    out=Path('results');out.mkdir(exist_ok=True)
    metrics=['believing','belonging','practice']
    def aggregate(keys):
        rows=[]
        for k,g in d.groupby(keys,observed=True):
            k=k if isinstance(k,tuple) else (k,)
            for m in metrics:
                a=g.dropna(subset=[m]); w=a.S017
                if len(a): rows.append(dict(zip(keys,k),metric=m,n=len(a),percent=100*np.average(a[m],weights=w)))
        return pd.DataFrame(rows)
    cohorts=aggregate(['S002VS','S020','cohort']);cohorts.to_csv(out/'cohorts.csv',index=False)
    waves=aggregate(['S002VS','S020']);waves.to_csv(out/'waves.csv',index=False)
    forecasts=[]; tests=[]
    def predict(x,y,target):
        x=np.asarray(x,float);y=np.asarray(y,float);X=np.column_stack([np.ones(len(x)),x-x.mean()]);v=np.array([1,target-x.mean()]);b=np.linalg.lstsq(X,y,rcond=None)[0];p=v@b
        if len(x)>2:
            s=np.sqrt(np.sum((y-X@b)**2)/(len(x)-2));h=t.ppf(.975,len(x)-2)*s*np.sqrt(1+v@np.linalg.pinv(X.T@X)@v)
        else:h=np.nan
        return np.clip(p,0,100),np.clip(p-h,0,100),np.clip(p+h,0,100)
    for m in metrics:
        a=waves[waves.metric==m].groupby('S020').percent.mean().sort_index();x=a.index.to_numpy();y=a.to_numpy()
        if len(x)<3: raise ValueError(f'Need at least three survey years for {m}')
        p,lo,hi=predict(x,y,2036);back,*_=predict(x[:-1],y[:-1],x[-1]);forecasts.append(dict(metric=m,estimate=p,lower=lo,upper=hi));tests.append(dict(metric=m,year=x[-1],actual=y[-1],predicted=back,absolute_error=abs(back-y[-1])))
        fig,ax=plt.subplots();ax.plot(x,y,'o-',label='Observed');ax.plot([x[-1],2036],[y[-1],p],'--',label='Projection');ax.vlines(2036,lo,hi);ax.set(ylim=(0,100),ylabel='Percent',title=m.title());ax.legend();fig.savefig(out/f'{m}.png',dpi=150);plt.close(fig)
    pd.DataFrame(forecasts).to_csv(out/'forecast.csv',index=False);pd.DataFrame(tests).to_csv(out/'backcast.csv',index=False)
if __name__=='__main__': run(sys.argv[1:])
