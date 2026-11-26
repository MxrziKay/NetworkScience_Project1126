"""Attack experiments + ranking overlap in a separate process."""
import argparse,zipfile
from pathlib import Path
import pandas as pd
import networkx as nx
from analyze_twitch import load_graph,curves_for_graph,SEED
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--lang',required=True,choices=['ENGB','DE']);p.add_argument('--output',required=True);p.add_argument('--trials',type=int,default=24)
a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:g,t,_=load_graph(z,a.lang)
groups=nx.community.louvain_communities(g,seed=SEED)
mem={n:i for i,grp in enumerate(groups) for n in grp}
curves,auc,checks,central,f=curves_for_graph(g,mem,a.lang,trials=a.trials)
res=Path(a.output)/'results';res.mkdir(parents=True,exist_ok=True)
pd.DataFrame([{'language':a.lang,'strategy':k,'AUC':v} for k,v in auc.items()]).to_csv(res/f'{a.lang}_auc.csv',index=False)
checks.to_csv(res/f'{a.lang}_checkpoints.csv',index=False)
pd.DataFrame({'fraction_removed':f,**curves}).to_csv(res/f'{a.lang}_robustness_full.csv',index=False,float_format='%.8g')
rank50=lambda key:set(sorted(g,key=lambda v:(-central[key][v],int(v)))[:50])
bet=rank50('betweenness_sampled');deg=rank50('degree');ext=rank50('cross_degree')
df=pd.DataFrame({k:pd.Series(v) for k,v in central.items()})
pd.DataFrame([{'language':a.lang,'top50_degree_betweenness_overlap':len(deg&bet),
    'top50_degree_cross_community_overlap':len(deg&ext),
    'degree_betweenness_spearman':df[['degree','betweenness_sampled']].corr('spearman').iloc[0,1],
    'degree_external_spearman':df[['degree','cross_degree']].corr('spearman').iloc[0,1]}]).to_csv(res/f'{a.lang}_strategy_overlap.csv',index=False)
print(a.lang,'attacks and rankings saved')
