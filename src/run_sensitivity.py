"""Sensitivity: thin DE edges to ENGB's mean degree. Not a causal density control."""
import argparse, zipfile
from pathlib import Path
import numpy as np,pandas as pd,networkx as nx
from analyze_twitch import load_graph,robustness_curve,static_rank,SEED,integrate_curve
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--output',required=True);p.add_argument('--reps',type=int,default=8)
a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:
 en,_,_=load_graph(z,'ENGB');de,_,_=load_graph(z,'DE')
target_m=round(len(de)*(2*en.number_of_edges()/len(en))/2)
source_edges=list(de.edges);nodes=list(de)
result=[]
for rep in range(a.reps):
 rng=np.random.default_rng(SEED+202+rep)
 idx=rng.choice(len(source_edges),size=target_m,replace=False)
 g=nx.Graph();g.add_nodes_from(nodes);g.add_edges_from(source_edges[i] for i in idx)
 n=len(g);order=static_rank(g,dict(g.degree()));dc=robustness_curve(g,order);f=np.arange(n+1)/n
 rc=np.array([robustness_curve(g,rng.permutation(nodes).tolist()) for _ in range(6)])
 result.append({'replicate':rep,'mean_degree':2*g.number_of_edges()/n,'lcc_initial':dc[0],
  'static_degree_auc':integrate_curve(dc,f),'static_degree_S20':dc[round(.2*n)],
  'random_auc':integrate_curve(rc.mean(axis=0),f),
  'random_S20':float(rc.mean(axis=0)[round(.2*n)]),
  'components':nx.number_connected_components(g)})
res=Path(a.output)/'results';res.mkdir(parents=True,exist_ok=True)
pd.DataFrame(result).to_csv(res/'DE_thinned_to_ENGB_mean_degree.csv',index=False)
print('Saved thinned-DE sensitivity experiment',pd.DataFrame(result).mean(numeric_only=True).round(3).to_dict(),flush=True)
