from pathlib import Path
import nbformat as nbf
nb=nbf.v4.new_notebook()
c=[]
def md(t):c.append(nbf.v4.new_markdown_cell(t))
def code(t):c.append(nbf.v4.new_code_cell(t))
md('''# Twitch Social Networks — MSc Project & Oral Defense Demo

**Dataset:** SNAP Twitch social networks (ENGB, DE). **Focused investigation:** network robustness under node removal.

This notebook is designed for a live code demonstration and scientific discussion. The complete results are generated reproducibly by `python src/run_project.py --zip data/twitch.zip --output .` and `run_sensitivity.py`. The notebook uses the prepared outputs and redoes selected computations **live**.

**Research question:** How do degree heterogeneity, community organization and targeting rules shape the structural vulnerability of Twitch friendship graphs?

**Important:** friendship edges are not observed information flows; static-network attacks are mathematical experiments, not real Twitch outages.''')
md('## 1. Imports, project paths and random seed')
code(r'''from pathlib import Path
import sys, zipfile
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

# Optional: set this to the actual extracted project folder on your computer.
# Example (Windows): Path(r"C:\Users\YOUR_USER\Downloads\Twitch_Network_Science_Project")
# Example (macOS): Path.home() / "Downloads" / "Twitch_Network_Science_Project"
PROJECT_ROOT = None

def find_project_root():
    if PROJECT_ROOT is not None:
        candidates = [Path(PROJECT_ROOT).expanduser().resolve()]
    else:
        current = Path.cwd().resolve()
        # Covers notebooks launched from project root, notebooks/ subfolder,
        # or the enclosing folder containing Twitch_Network_Science_Project.
        candidates = []
        for directory in (current, *current.parents):
            candidates.extend((directory, directory / "Twitch_Network_Science_Project"))

    for candidate in candidates:
        if (candidate / "src" / "analyze_twitch.py").is_file():
            return candidate

    raise FileNotFoundError(
        "Could not find src/analyze_twitch.py. Unzip the FULL "
        "Twitch_Network_Science_Project_Submission_DRAFT.zip archive, "
        "keep the src/ and notebooks/ folders together, then open the "
        "notebook from the project folder. Alternatively set PROJECT_ROOT "
        "above to the full path of your extracted project. "
        f"Jupyter current working directory: {Path.cwd()}"
    )

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))
from analyze_twitch import (load_graph, robustness_curve, adaptive_degree_order,
                            static_rank, SEED)
ARCHIVE = ROOT / "data" / "twitch.zip"
print("Project root:", ROOT)
print("Source found:", (ROOT / "src" / "analyze_twitch.py").is_file())
print("ZIP available:", ARCHIVE.exists())
print("NetworkX version:", nx.__version__)
''')
md('## 2. Load an undirected graph from the original ZIP')
code('''if not ARCHIVE.exists():
    raise FileNotFoundError('Download twitch.zip from Stanford SNAP and place it in data/twitch.zip')
with zipfile.ZipFile(ARCHIVE) as z:
    G_en, users_en, en_check = load_graph(z, 'ENGB')
    G_de, users_de, de_check = load_graph(z, 'DE')
print('ENGB:', len(G_en), 'nodes,', G_en.number_of_edges(), 'edges')
print('DE:', len(G_de), 'nodes,', G_de.number_of_edges(), 'edges')
print('Graph class:', type(G_en).__name__)
print('Attribute columns:', users_en.columns.tolist())''')
md('''**Interpretation:** `new_id` identifies graph endpoints in the edge list, NOT the `id` account column. Friendships are undirected and unweighted; there are no direction or traffic weights in the source edge list. Repeated `new_id` records would be deduplicated. Each initial graph is connected.''')
md('## 3. Structural properties: read measured metrics')
code('''structure = pd.read_csv(ROOT/'results'/'structural_summary.csv')
columns = ['network','nodes','edges','mean_degree','density','max_degree',
           'avg_clustering','degree_assortativity','n_communities','modularity',
           'sampled_path_length','diameter_lower_bound']
display(structure[columns].round(4))''')
md('''**Defense question:** Why is the diameter shown as a *lower bound*? Exact all-pairs graph distances are expensive. The recorded max is the greatest shortest-path distance seen from 64 sampled sources, which cannot exceed the true diameter. Average path length is also a sampled-source estimate.''')
md('## 4. Community detection, using a seed')
code('''communities = nx.community.louvain_communities(G_en, seed=SEED)
print('Number of ENGB Louvain communities:',len(communities))
print('Modularity:',round(nx.community.modularity(G_en,communities),4))
print('Largest five community sizes:',sorted((len(g) for g in communities),reverse=True)[:5])''')
md('''Louvain detects *topological* modules. It does not prove that these are sociological communities. The exact partition depends on resolution and algorithm choices.''')
md('## 5. Compare theoretical ER and BA networks')
code('''models=pd.read_csv(ROOT/'results'/'theoretical_models.csv')
display(models.groupby(['language','model'])[['mean_degree','clustering','max_degree','assortativity']].mean().round(4))
fig,ax=plt.subplots(figsize=(9,3.8))
from IPython.display import Image,display as show
show(Image(filename=str(ROOT/'figures'/'figure_4_model_comparisons.png')))''')
md('''**Defense question:** Why are the average degrees of BA and the real graph slightly different? BA attaches each arriving node to an **integer** number of existing nodes, whereas the empirical mean is not constrained to the corresponding value. ER `G(n,m)` preserves the **exact** empirical `N` and edge count `M`. We do not infer BA dynamics from a static degree tail.''')
md('## 6. Compare PMF and CCDF — do not infer a power law from a picture')
code('''show(Image(filename=str(ROOT/'figures'/'figure_1_degree_distributions.png')))''')
md('''**Defense question:** Does a straight-looking log-log tail prove the data are scale free? No. A statistical fit with a lower cutoff, fit uncertainty and alternative distribution models would be required. The present project evaluates ER and BA as theoretical reference models, without claiming a confirmed power-law tail.''')
md('## 7. Focused experiment: load five attack curves')
code('''checkpoints=pd.read_csv(ROOT/'results'/'robustness_checkpoints.csv')
display(checkpoints[checkpoints.removed_fraction.round(2).eq(.20)][[
    'language','random_mean','static_degree','adaptive_degree','approx_betweenness','external_community_degree']].round(3))
show(Image(filename=str(ROOT/'figures'/'figure_2_robustness_strategies.png')))''')
md('''The largest connected component is normalized to the **original** user count, `S(f)=|LCC(G_f)|/N_original`. The adaptive-degree curve reranks at every deletion; static-degree, betweenness and cross-community orders are set **once** at baseline. Betweenness rankings are **approximate** (`k=96` sampled sources).''')
md('## 8. Live code modification: attack only the 10 most connected ENGB accounts')
code('''top_n = 10  # CHANGE THIS TO 5, 20 OR 50 DURING THE PRESENTATION
ranking=static_rank(G_en,dict(G_en.degree()))
H=G_en.copy()
H.remove_nodes_from(ranking[:top_n])
new_lcc=len(max(nx.connected_components(H),key=len))
print(f'{top_n} highest-degree users removed:',new_lcc,'of',len(G_en),
      'remain in the largest connected component')
print('Relative LCC after removals:',round(new_lcc/len(G_en),4))''')
md('''This intentionally simple deletion exercise can be explained live. The full scalable implementation uses reverse-addition union-find (`robustness_curve`) and is tested against the brute-force procedure.''')
md('## 9. Check that the accelerated attack is *exact* on a tiny graph')
code('''small=nx.barabasi_albert_graph(20,2,seed=SEED)
order=static_rank(small,dict(small.degree()))
fast=robustness_curve(small,order)
slow=[]
G_test=small.copy()
for idx in range(len(small)+1):
    slow.append(max([len(x) for x in nx.connected_components(G_test)],default=0)/len(small))
    if idx<len(small): G_test.remove_node(order[idx])
assert np.allclose(fast,slow)
print('PASS: accelerated LCC curve equals brute-force deletion curve')''')
md('## 10. Robustness AUC and degree-preserving null controls')
code('''auc=pd.read_csv(ROOT/'results'/'robustness_auc.csv')
null=pd.read_csv(ROOT/'results'/'degree_preserving_null.csv')
display(auc.pivot(index='strategy',columns='language',values='AUC').round(3))
display(null.groupby('language')[['static_degree_auc','S_at_20pct','clustering','connected_components']].mean().round(3))''')
md('''**Key interpretation:** Lower AUC is more vulnerability to the specified removal order. Rewiring preserves every node degree but changes edges and can disconnect ENGB before attacks. Similar AUCs mean much of the observed fragility survives degree-preserving randomization, not that community structure is irrelevant.''')
md('## 11. Density sensitivity: why the languages are not causally comparable')
code('''sensitivity=pd.read_csv(ROOT/'results'/'DE_thinned_to_ENGB_mean_degree.csv')
display(sensitivity[['mean_degree','lcc_initial','static_degree_auc','static_degree_S20','random_auc']].agg(['mean','std']).round(3))''')
md('''The DE graph has approximately 3.25 times the ENGB average degree. Random edge thinning equalizes mean degree but creates many disconnected components. **It is a perturbation demonstrating confounding, not proof that language or density causes the original difference.**''')
md('## 12. Oral-defense checklist\n\n- What are nodes and edges? Why is the graph undirected?\n- Which columns (`new_id`, `from`, `to`) connect the tables?\n- Why do we compute clustering and modularity as well as degree?\n- What do ER and BA assume? What do they fail to reproduce?\n- What is a *static* vs. an *adaptive* degree attack?\n- Why does random deletion need repeated trials?\n- How does union-find compute the whole LCC curve?\n- What are the differences between sampled shortest paths, sampled betweenness, and exact LCC sizes?\n- What does the density sensitivity experiment show, and what does it not establish?\n- Why is topological fragmentation not equivalent to a real Twitch outage?\n\n**AI use** was disclosed in `AI_DISCLOSURE.md`. All team members must understand and verify their code and findings.')
nb.cells=c
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11'}}
out=Path('/mnt/data/Twitch_Network_Science_Project/notebooks/Twitch_Project_Demo.ipynb')
nbf.write(nb,out)
print(out,len(c),'cells')
