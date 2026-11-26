"""Structural metrics in a separate process."""
import argparse,zipfile
from pathlib import Path
import pandas as pd
from analyze_twitch import load_graph,core_metrics
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--lang',required=True,choices=['ENGB','DE']);p.add_argument('--output',required=True)
a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:g,t,quality=load_graph(z,a.lang)
struct,_,_=core_metrics(g,a.lang,paths=True)
res=Path(a.output)/'results';res.mkdir(parents=True,exist_ok=True)
pd.DataFrame([quality]).to_csv(res/f'{a.lang}_data_checks.csv',index=False)
pd.DataFrame([struct]).to_csv(res/f'{a.lang}_structure.csv',index=False)
print(a.lang,'structural statistics saved')
