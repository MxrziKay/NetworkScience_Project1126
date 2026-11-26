"""Degree-preserving rewiring, isolated process to bound garbage-collection overhead."""
import argparse,zipfile
from pathlib import Path
import pandas as pd
from analyze_twitch import load_graph,degree_preserving_null
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--lang',required=True,choices=['ENGB','DE']);p.add_argument('--output',required=True);p.add_argument('--reps',type=int,default=3)
a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:g,_,_=load_graph(z,a.lang)
null=degree_preserving_null(g,a.lang,replicates=a.reps)
res=Path(a.output)/'results';res.mkdir(parents=True,exist_ok=True)
pd.DataFrame(null).to_csv(res/f'{a.lang}_degree_preserving_null.csv',index=False)
print(a.lang,'degree-preserving null saved')
