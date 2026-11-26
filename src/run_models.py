"""Three ER and BA baseline realizations in an isolated process."""
import argparse,zipfile
from pathlib import Path
import pandas as pd
from analyze_twitch import load_graph,model_comparison
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--lang',required=True,choices=['ENGB','DE']);p.add_argument('--output',required=True);p.add_argument('--reps',type=int,default=3)
a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:g,t,_=load_graph(z,a.lang)
df=pd.DataFrame(model_comparison(g,a.lang,a.reps));res=Path(a.output)/'results';res.mkdir(parents=True,exist_ok=True)
df.to_csv(res/f'{a.lang}_models.csv',index=False)
print(a.lang,'ER/BA models saved')
