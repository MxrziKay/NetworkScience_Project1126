"""Combine per-language results and make publication-ready visualizations."""
import argparse,json,zipfile
from pathlib import Path
import pandas as pd
import numpy as np
import networkx as nx
from analyze_twitch import load_graph,make_plots,preview_subgraphs,ALL_LANGS,LANGS,SEED
p=argparse.ArgumentParser();p.add_argument('--zip',required=True);p.add_argument('--output',required=True);p.add_argument('--trials',type=int,default=24);p.add_argument('--model-reps',type=int,default=3);p.add_argument('--null-reps',type=int,default=3)
a=p.parse_args();root=Path(a.output);res=root/'results';fig=root/'figures';fig.mkdir(parents=True,exist_ok=True)
collect=lambda suffix: pd.concat([pd.read_csv(res/f'{l}_{suffix}.csv') for l in LANGS],ignore_index=True)
structure=collect('structure');models=collect('models');auc=collect('auc');checks=collect('data_checks');points=collect('checkpoints');null=collect('degree_preserving_null');overlap=collect('strategy_overlap')
for filename,df in [('structural_summary',structure),('theoretical_models',models),('robustness_auc',auc),('robustness_checkpoints',points),('data_quality',checks),('degree_preserving_null',null),('strategy_overlap',overlap)]:df.to_csv(res/f'{filename}.csv',index=False)
with zipfile.ZipFile(a.zip) as z:
    graphs={l:load_graph(z,l)[0] for l in LANGS}
    allrows=[]
    more_checks=[]
    for lang in ALL_LANGS:
        if lang in LANGS: continue
        g,users,check=load_graph(z,lang)
        more_checks.append(check)
        ds=np.fromiter((d for _,d in g.degree()),int)
        allrows.append({'network':lang,'nodes':len(g),'edges':g.number_of_edges(),
            'mean_degree':2*g.number_of_edges()/len(g),'density':nx.density(g),
            'max_degree':ds.max(),'degree_assortativity':nx.degree_assortativity_coefficient(g),
            'connected_components':nx.number_connected_components(g),
            'lcc_fraction':len(max(nx.connected_components(g),key=len))/len(g)})
    pd.concat([structure,pd.DataFrame(allrows)],ignore_index=True).to_csv(res/'all_languages_overview.csv',index=False)
    pd.concat([checks,pd.DataFrame(more_checks)],ignore_index=True).to_csv(res/'data_quality.csv',index=False)
robust={};info={};members={};degs={}
for lang in LANGS:
    temp=pd.read_csv(res/f'{lang}_robustness_full.csv')
    robust[lang]=(temp.fraction_removed.to_numpy(),{k:temp[k].to_numpy() for k in temp.columns if k!='fraction_removed'})
    info[lang]=structure.set_index('network').loc[lang].to_dict()
    degs[lang]=dict(graphs[lang].degree())
    groups=nx.community.louvain_communities(graphs[lang],seed=SEED)
    members[lang]={n:i for i,g in enumerate(groups) for n in g}
make_plots(fig,info,degs,robust,models.to_dict('records'),None,trials=a.trials)
preview_subgraphs(graphs,members,fig)
manifest={'seed':SEED,'languages_primary':LANGS,'random_trials':a.trials,
    'betweenness_sampled_sources':96,'model_repetitions':a.model_reps,'null_repetitions':a.null_reps,
    'sampled_shortest_paths_sources':64,'null_swaps_per_graph':'2 * number_of_edges',
    'model_and_null_clustering': 'estimated via 30,000 sampled wedges per graph',
    'empirical_clustering':'exact nx.average_clustering',
    'networkx_version':nx.__version__,'note':'Snapshot 2018, undirected unweighted networks. Noncausal structural experiment.'}
(res/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Aggregate results and figures done')
