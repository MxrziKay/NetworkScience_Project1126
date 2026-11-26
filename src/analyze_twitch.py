#!/usr/bin/env python3
"""Reproducible Network Science MSc project: Twitch ENGB and DE networks.

All experiments are descriptive, cross-sectional and non-causal.
Run the reproducible stages in RUN_STEPS.md; this file supplies shared methods.
"""
from __future__ import annotations
import argparse, heapq, json, time, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def integrate_curve(y, x):
    """Numerical trapezoidal integral, compatible with NumPy 1.x and 2.x."""
    if hasattr(np, 'trapezoid'):
        return float(np.trapezoid(y, x))
    return float(np.trapz(y, x))

SEED = 42
LANGS = ('ENGB', 'DE')
ALL_LANGS = ('ENGB', 'DE', 'ES', 'FR', 'PTBR', 'RU')

def load_graph(archive: zipfile.ZipFile, lang: str):
    base = f'twitch/{lang}/musae_{lang}_'
    edges = pd.read_csv(archive.open(base+'edges.csv'))
    targets = pd.read_csv(archive.open(base+'target.csv'))
    required_edges = {'from','to'}
    required_targets = {'new_id','days','views','mature','partner'}
    assert required_edges.issubset(edges.columns) and required_targets.issubset(targets.columns)
    dup = int(targets.new_id.duplicated().sum())
    targets = targets.drop_duplicates('new_id', keep='first').copy()
    raw_self = int((edges['from']==edges['to']).sum())
    duplicate_directed = int(edges.duplicated().sum())
    graph = nx.from_pandas_edgelist(edges, source='from', target='to', create_using=nx.Graph())
    graph.add_nodes_from(targets.new_id.tolist())
    graph.remove_edges_from(nx.selfloop_edges(graph))
    assert set(graph.nodes) == set(targets.new_id)
    return graph, targets, {'language':lang, 'raw_edge_rows':len(edges),
        'raw_user_rows':len(targets)+dup, 'duplicate_user_rows':dup,
        'raw_self_loops':raw_self,'raw_duplicate_directed_edge_rows':duplicate_directed,
        'clean_nodes':graph.number_of_nodes(),'clean_edges':graph.number_of_edges()}


def mean_sampled_distance(graph, seed=SEED, n_sources=64):
    """Sampled-source estimate of mean distance; max seen is diameter lower bound."""
    nodes=np.array(list(graph))
    rng=np.random.default_rng(seed)
    sample=rng.choice(nodes, size=min(n_sources,len(nodes)), replace=False)
    means=[]; max_dist=0
    for node in sample:
        d=nx.single_source_shortest_path_length(graph, node)
        means.append(sum(d.values())/(len(d)-1))
        max_dist=max(max_dist,max(d.values()))
    return float(np.mean(means)),float(np.std(means,ddof=1)/np.sqrt(len(means))),int(max_dist)


def core_metrics(graph, lang: str, paths=False):
    deg=np.fromiter((d for _,d in graph.degree()), dtype=int)
    comps=list(nx.connected_components(graph))
    communities=nx.community.louvain_communities(graph, seed=SEED)
    mem={node:idx for idx,c in enumerate(communities) for node in c}
    cross=sum(mem[u]!=mem[v] for u,v in graph.edges)
    out={'network':lang,'nodes':graph.number_of_nodes(),'edges':graph.number_of_edges(),
         'mean_degree':2*graph.number_of_edges()/graph.number_of_nodes(),
         'density':nx.density(graph),'max_degree':int(deg.max()),
         'degree_cv':float(deg.std()/deg.mean()),
         'avg_clustering':nx.average_clustering(graph),
         'transitivity':nx.transitivity(graph),
         'degree_assortativity':nx.degree_assortativity_coefficient(graph),
         'connected_components':len(comps), 'lcc_fraction':len(max(comps,key=len))/len(graph),
         'n_communities':len(communities),
         'modularity':nx.community.modularity(graph,communities),
         'cross_community_edge_fraction':cross/graph.number_of_edges()}
    if paths:
        lcc=graph.subgraph(max(comps,key=len)).copy()
        dist,sem,diam_lb=mean_sampled_distance(lcc)
        out.update(sampled_path_length=dist,sampled_path_SE=sem,diameter_lower_bound=diam_lb,source_count=min(64,len(lcc)))
    return out,mem,communities


def robustness_curve(graph, removal_order):
    """Compute EXACT LCC(f) for an arbitrary precomputed removal permutation.
    Reverse insertion with disjoint set union: O(N+M alpha(N)).
    This avoids repeating connected-components on N deletion steps.
    """
    nodes=list(graph)
    n=len(nodes)
    idx={v:i for i,v in enumerate(nodes)}
    order=[idx[v] for v in removal_order]
    if len(order)!=n or len(set(order))!=n:
        raise ValueError('Removal order must contain every node exactly once')
    adj=[[] for _ in nodes]
    for u,v in graph.edges:
        a,b=idx[u],idx[v]
        adj[a].append(b); adj[b].append(a)
    par=list(range(n)); size=[1]*n; active=bytearray(n)
    curve=np.zeros(n+1,float); max_size=0
    def find(a):
        while par[a]!=a:
            par[a]=par[par[a]]; a=par[a]
        return a
    for step in range(n-1,-1,-1):
        v=order[step];active[v]=1
        max_size=max(1,max_size)
        for w in adj[v]:
            if active[w]:
                r1,r2=find(v),find(w)
                if r1!=r2:
                    if size[r1]<size[r2]: r1,r2=r2,r1
                    par[r2]=r1;size[r1]+=size[r2]
                    max_size=max(max_size,size[r1])
        curve[step]=max_size/n
    return curve


def adaptive_degree_order(graph):
    """Current highest-degree node re-evaluated after every deletion."""
    deg=dict(graph.degree()); alive=set(graph)
    heap=[(-d,int(v),v) for v,d in deg.items()]
    heapq.heapify(heap); order=[]
    while heap:
        neg,_,node=heapq.heappop(heap)
        if node not in alive or -neg!=deg[node]: continue
        alive.remove(node);order.append(node)
        for nbr in graph[node]:
            if nbr in alive:
                deg[nbr]-=1
                heapq.heappush(heap,(-deg[nbr],int(nbr),nbr))
    assert len(order)==len(graph)
    return order


def static_rank(graph, scores):
    return sorted(graph, key=lambda v: (-scores[v],int(v)))


def curves_for_graph(graph, mem, lang, trials=24, bc_samples=96):
    nodes=np.array(list(graph))
    rng=np.random.default_rng(SEED+sum(map(ord,lang)))
    random_curves=[]
    for _ in range(trials):
        random_curves.append(robustness_curve(graph, rng.permutation(nodes).tolist()))
    random_curves=np.stack(random_curves)
    degree=dict(graph.degree())
    external_degree={node:sum(mem[nbr]!=mem[node] for nbr in graph[node]) for node in graph}
    bet=nx.betweenness_centrality(graph,k=min(bc_samples,len(graph)),normalized=True,seed=SEED)
    curves={'random_mean':random_curves.mean(axis=0),
            'random_sd':random_curves.std(axis=0, ddof=1),
            'static_degree':robustness_curve(graph,static_rank(graph,degree)),
            'adaptive_degree':robustness_curve(graph,adaptive_degree_order(graph)),
            'approx_betweenness':robustness_curve(graph,static_rank(graph,bet)),
            'external_community_degree':robustness_curve(graph,static_rank(graph,external_degree))}
    fractions=np.arange(len(graph)+1)/len(graph)
    auc={k:integrate_curve(v,fractions) for k,v in curves.items() if k!='random_sd'}
    sample=[0,0.01,0.05,0.1,0.15,0.2,0.25,0.3,0.4,0.5,0.75,1.0]
    rows=[]
    for f in sample:
        at=round(f*len(graph))
        rows.append({'language':lang,'removed_fraction':at/len(graph),
                **{k:float(a[at]) for k,a in curves.items()}})
    sample_frame=pd.DataFrame(rows)
    return curves,auc,sample_frame,{'degree':degree,'betweenness_sampled':bet,'cross_degree':external_degree},fractions


def model_comparison(graph,lang,replicates=3):
    n,m=graph.number_of_nodes(),graph.number_of_edges()
    param=max(1,int(round(m/n)))
    rows=[]
    for rep in range(replicates):
        er=nx.gnm_random_graph(n,m,seed=SEED+rep)
        ba=nx.barabasi_albert_graph(n,param,seed=SEED+rep)
        for label,g in [('ER G(n,m)',er),(f'BA m={param}',ba)]:
            deg=np.fromiter((d for _,d in g.degree()),dtype=int)
            rows.append({'language':lang,'replicate':rep,'model':label,
                'nodes':n,'edges':g.number_of_edges(),
                'mean_degree':2*g.number_of_edges()/n,
                'clustering':nx.approximation.average_clustering(g,trials=30000,seed=SEED+rep),
                'assortativity':nx.degree_assortativity_coefficient(g),
                'max_degree':int(deg.max()),
                'degree_cv':float(deg.std()/deg.mean()),
                'lcc_fraction':len(max(nx.connected_components(g),key=len))/n})
    return rows


def degree_preserving_null(graph,lang,replicates=3):
    """Degree-preserving rewiring for context on targeted fragility.
    This does not enforce connectedness; LCC normalization remains relative to original N.
    """
    degree=dict(graph.degree())
    rows=[]
    for rep in range(replicates):
        copy=graph.copy()
        nx.double_edge_swap(copy,nswap=2*copy.number_of_edges(),max_tries=30*copy.number_of_edges(),seed=SEED+rep)
        assert dict(copy.degree())==degree
        c=robustness_curve(copy,static_rank(copy,degree))
        x=np.arange(len(copy)+1)/len(copy)
        rows.append({'language':lang,'replicate':rep,'static_degree_auc':integrate_curve(c,x),
            'S_at_20pct':float(c[round(.2*len(copy))]),
            'clustering':nx.approximation.average_clustering(copy,trials=30000,seed=SEED+rep),
            'connected_components':nx.number_connected_components(copy)})
    return rows


def make_plots(figdir,struct,degree_dict,robust,models,all_lang,trials=24):
    plt.rcParams.update({'figure.dpi':150,'savefig.dpi':170,'font.size':10})
    # Degree PMF and empirical CCDF, no power-law claim.
    fig,axes=plt.subplots(1,2,figsize=(10,4.1))
    for lang in LANGS:
        d=np.fromiter(degree_dict[lang].values(),int)
        counts=np.bincount(d);ks=np.arange(len(counts));mask=(ks>0)&(counts>0)
        axes[0].loglog(ks[mask],counts[mask]/len(d),'o',markersize=3,alpha=.7,label=lang)
        axes[1].loglog(ks[mask],np.cumsum(counts[::-1])[::-1][mask]/len(d),'o',markersize=3,alpha=.7,label=lang)
    axes[0].set(xlabel='Degree k',ylabel='PMF P(K = k)',title='Empirical degree PMF')
    axes[1].set(xlabel='Degree k',ylabel='CCDF P(K >= k)',title='Empirical degree CCDF')
    for ax in axes: ax.legend();ax.grid(alpha=.15)
    fig.tight_layout();fig.savefig(figdir/'figure_1_degree_distributions.png');plt.close(fig)
    # targeted and random for ENGB and DE
    fig,axes=plt.subplots(1,2,figsize=(11,4.3),sharex=True,sharey=True)
    styles=[('random_mean','#2563eb','Random (mean)'),('static_degree','#dc2626','Degree (static)'),
            ('adaptive_degree','#7f1d1d','Degree (adaptive)'),('approx_betweenness','#059669','Betweenness (approx)'),
            ('external_community_degree','#9333ea','Cross-community degree')]
    for ax,lang in zip(axes,LANGS):
        x,curves=robust[lang]
        for key,color,label in styles:
            ax.plot(x,curves[key],color=color,label=label,linewidth=1.7,linestyle='--' if key=='adaptive_degree' else '-')
        ax.fill_between(x,np.maximum(0,curves['random_mean']-1.96*curves['random_sd']/np.sqrt(trials)),
                np.minimum(1,curves['random_mean']+1.96*curves['random_sd']/np.sqrt(trials)),
                color='#2563eb',alpha=.12)
        ax.set(title=lang,xlabel='Fraction of original nodes removed',xlim=(0,.5),ylim=(0,1.01))
        ax.grid(alpha=.17)
    axes[0].set_ylabel('Largest component / original N')
    h,l=axes[0].get_legend_handles_labels()
    fig.legend(h,l,loc='lower center',ncol=3,bbox_to_anchor=(.5,-.09),frameon=False,fontsize=8.5)
    fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(figdir/'figure_2_robustness_strategies.png',bbox_inches='tight');plt.close(fig)
    # direct normalized comparison focused on static/adaptive degree
    fig,ax=plt.subplots(figsize=(7.6,4.3))
    for lang,color in [('ENGB','#dc2626'),('DE','#2563eb')]:
        x,c=robust[lang]
        ax.plot(x,c['static_degree'],label=f'{lang} static degree',color=color,linewidth=2)
        ax.plot(x,c['random_mean'],label=f'{lang} random',color=color,linestyle=':',linewidth=2)
    ax.set(xlim=(0,.5),ylim=(0,1),xlabel='Fraction of removed nodes',ylabel='Relative LCC size',title='Relative resilience: ENGB vs DE')
    ax.grid(alpha=.18);ax.legend(frameon=False)
    fig.tight_layout();fig.savefig(figdir/'figure_3_cross_language_robustness.png');plt.close(fig)
    # ER / BA / empirical clustering and max degree, log y to show model mismatch.
    df=pd.DataFrame(models)
    fig,axes=plt.subplots(1,2,figsize=(9.8,4))
    for i,lang in enumerate(LANGS):
        d=df[df.language==lang]
        labels=['Twitch','ER','BA']
        cl=[float(struct[lang]['avg_clustering']),d[d.model.str.startswith('ER')].clustering.mean(),d[d.model.str.startswith('BA')].clustering.mean()]
        hubs=[int(struct[lang]['max_degree']),d[d.model.str.startswith('ER')].max_degree.mean(),d[d.model.str.startswith('BA')].max_degree.mean()]
        axes[0].bar(np.arange(3)+i*.29,cl,width=.29,label=lang)
        axes[1].bar(np.arange(3)+i*.29,hubs,width=.29,label=lang)
    for ax,title in zip(axes,['Mean local clustering','Maximum degree']):
        ax.set_xticks(np.arange(3)+.145,['Twitch','ER','BA']);ax.set_yscale('log');ax.set_title(title)
        ax.grid(axis='y',alpha=.18);ax.legend(frameon=False)
    fig.tight_layout();fig.savefig(figdir/'figure_4_model_comparisons.png');plt.close(fig)
    # Reproducible small community-colored network views, draw no node IDs.
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.8))
    # built from graphs in outer state? provided via hidden global no. populated separately.
    plt.close(fig)


def preview_subgraphs(graphs,members,figdir):
    fig,axes=plt.subplots(1,2,figsize=(10.6,4.8))
    for ax,lang in zip(axes,LANGS):
        g=graphs[lang]
        hub=max(g,key=lambda n:g.degree(n))
        neighbors=sorted(g.neighbors(hub),key=lambda v:g.degree(v),reverse=True)[:130]
        sub=g.subgraph([hub]+neighbors).copy()
        pos=nx.spring_layout(sub,seed=SEED,iterations=70)
        cols=[members[lang][n] for n in sub]
        sizes=[95 if n==hub else 14 for n in sub]
        nx.draw_networkx_edges(sub,pos,ax=ax,alpha=.07,width=.5)
        nx.draw_networkx_nodes(sub,pos,ax=ax,node_color=cols,cmap='tab20',node_size=sizes,linewidths=0)
        ax.set_title(f'{lang} — central-user ego sample (131 users)')
        ax.set_axis_off()
    fig.tight_layout();fig.savefig(figdir/'figure_5_community_ego_views.png',dpi=180);plt.close(fig)
