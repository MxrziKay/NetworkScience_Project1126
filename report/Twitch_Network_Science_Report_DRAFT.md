<div class="cover">

# Structural Analysis and Robustness of Twitch Social Networks

## The Role of Hubs, Degree Structure, and Community Bridges in English- and German-Language Networks

**ELTE — Data Science MSc | Network Science Project | Fall 2026**

**Team members:** [INSERT NAMES]  
**Submission:** 26 November 2026  
**Dataset:** SNAP Twitch Social Networks (MUSAE), May 2018 snapshot

### Abstract

We investigate how different targeting rules affect the structural robustness of two real-world Twitch friendship networks, ENGB (7,126 nodes and 35,324 edges) and DE (9,498 nodes and 153,138 edges). We first measure degree heterogeneity, density, clustering, shortest-path structure, assortativity, and Louvain communities; next, we compare each graph against Erdős–Rényi and Barabási–Albert baselines. The focused experiment systematically removes nodes at random, by initial degree, by adaptively updated degree, by approximately estimated betweenness, and by cross-community degree. Fragmentation is tracked by the largest connected component (LCC) relative to the initial number of users. The English-language network loses connectivity substantially faster than the German-language network in the unmodified data: at 20% removal by initial degree, the relative LCC is 0.429 versus 0.671. However, the German network has over three times the average degree; a controlled edge-thinning sensitivity analysis shows that this difference cannot be interpreted as a purely community-driven effect. The findings demonstrate both the utility and limitations of graph-theoretic attack experiments on static platform data.

**Keywords:** Network robustness; Twitch; social networks; targeted attack; preferential attachment; community structure; assortativity.

</div>

<div class="pb"></div>

# 1. Introduction and Research Question

Network science provides a way to quantify how local relationships create global connectivity. On a platform such as Twitch, an undirected friendship graph captures one specific relationship among accounts. High-degree users may connect many others, while users lying between densely linked groups can be important for keeping distant parts of the graph mutually reachable. These concepts can be operationalized and tested, while recognizing that a friendship edge is not the same as an observed communication, view, influence, or traffic flow.

Our primary research question is:

> **How do degree heterogeneity, community organization and the targeting rule shape the structural vulnerability of English- and German-language Twitch friendship networks?**

We test three descriptive hypotheses. **H1:** removing high-degree users fragments each network more rapidly than removing an equal fraction of users uniformly at random. **H2:** adaptively re-evaluating degree after each deletion can be more destructive than a one-time initial-degree ranking, and bridge-oriented rankings may differ. **H3:** language networks exhibit different attack-tolerance profiles, but those differences must be interpreted in light of their distinct average degrees, densities and degree sequences.

The objective is not to determine which accounts are malicious, to perform an intervention on Twitch, or to infer actual behavior. The graph experiment is a counterfactual study of **topological connectivity** under explicitly defined deletions. This distinction governs all interpretations below.

## 1.1 Theoretical motivation

Two generative reference models help distinguish a generic random-link baseline from a hub-forming growth mechanism. Erdős–Rényi `G(n,m)` fixes the number of nodes and randomly places exactly `m` edges. The Barabási–Albert model creates a growing network through preferential attachment, favoring already well-connected nodes. Neither is a full generative explanation for Twitch; comparing their expected and observed statistics reveals which structural regularities they capture and which they miss. Degree-degree correlations and node-removal percolation further connect local structure with potential global failure.

<div class="pb"></div>

# 2. Dataset and Graph Construction

The source is the public **Stanford SNAP Twitch Social Networks** archive (`twitch.zip`), which includes six language-based mutual-friendship networks collected in May 2018 and auxiliary user attributes and feature JSON files. Following the archive README, a node represents a Twitch user, and an undirected edge represents a **mutual friendship relation** in the sampled platform graph. The archive is not a complete longitudinal Twitch interaction log. We focus on ENGB (English) and DE (German), retaining ES, FR, PTBR and RU for descriptive context.

**Graph definition.** Let `G = (V,E)` be a simple, unweighted and undirected graph. Vertex labels are integers in the `new_id` column of each `musae_<LANG>_target.csv`; edges come from `from` and `to` in `musae_<LANG>_edges.csv`. The separate `id` user-table column is not an endpoint identifier. We remove self-loops if present, collapse duplicate undirected edges through `nx.Graph`, and add every validated `new_id` as a node so accounts with zero observed friendships would still be represented. Language networks are analyzed separately; we do not assume that integers are shared identities across languages.

| Validation / size | ENGB | DE |
|:--|--:|--:|
| Raw user records / unique `new_id` | 7,126 / 7,126 | 9,498 / 9,498 |
| Raw edge records / cleaned edges | 35,324 / 35,324 | 153,138 / 153,138 |
| Self-loops in source | 0 | 0 |
| Duplicate directed rows | 0 | 0 |
| Missing values in selected user fields | 0 | 0 |
| Connected components at baseline | 1 | 1 |

In the separate French descriptive check, two duplicate `new_id` user rows were found; they were deduplicated before counting its 6,549 unique users. This issue does **not** affect the ENGB–DE graphs used for the core experiments. We retain the network as a single undirected snapshot and do not create unsupported edge weights from `views`, `days`, or `partner` attributes. User-level information is excluded from published aggregate result tables.

**Data and ethics.** The dataset comprises sampled friendship topology and cannot by itself identify the full Twitch population, predict influence or establish user motives. The repository contains source links and instructions rather than redistributing the ZIP. Original SNAP authors are acknowledged in the reference list.

<div class="pb"></div>

# 3. Analysis Protocol and Metrics

Our workflow is deterministic conditional on a random seed: read and validate archive data; construct each graph; calculate descriptive metrics; detect communities; simulate independent theoretical baselines; run removal strategies; evaluate additional null and sensitivity analyses; save CSV results and figures. All scripts use Python, NetworkX, NumPy, pandas and matplotlib, with seed 42 and documented offsets.

For a simple undirected graph with `N` nodes and `M` edges, we compute mean degree `⟨k⟩=2M/N` and density `2M/[N(N−1)]`. We measure the fraction of closed local wedges as **mean local clustering**, the global transitivity, maximum degree, and degree variation. We use the Pearson degree assortativity coefficient `r`, whose negative values indicate a tendency for high-degree endpoints to connect to relatively low-degree endpoints. Its magnitude is a descriptive association, not a causal account of why links were created.

Connected components are determined exactly. Because exact all-pairs shortest paths and exact diameter are expensive on dense graphs, mean shortest-path length is **estimated from 64 uniformly sampled source vertices**, calculating shortest-path distances to all reachable vertices from each selected source. We also report the largest eccentricity observed from these sources as a **lower bound on the true diameter**, not an exact value. This is a justified approximation rather than an omission of the distance concepts.

We apply seeded Louvain community detection (`nx.community.louvain_communities`) and report community count, modularity and the proportion of edges whose endpoints belong to different detected communities. The groups are algorithmically detected modules and are **not** independently verified audience categories. Global shortest paths are not necessarily actual movement paths, and high degree or betweenness need not imply user influence.

## 3.1 Experimental reproducibility

Random node removal uses **24 independent permutations** for each empirical graph. Model comparison uses three independent ER and three independent BA networks per language. Approximate betweenness uses 96 sampled source vertices. Reference-model mean local clustering uses 30,000 sampled node-wedges per realization (the empirical mean clustering is calculated exactly). Robustness under any particular full deletion order is computed exactly with a reverse-insertion union-find procedure and checked against brute-force component calculations on small test networks.

<div class="pb"></div>

# 4. Structural Properties of the Empirical Networks

| Statistic | ENGB | DE |
|:--|--:|--:|
| Number of nodes `N` | 7,126 | 9,498 |
| Number of edges `M` | 35,324 | 153,138 |
| Mean degree | 9.914 | 32.246 |
| Density | 0.001391 | 0.003395 |
| Maximum degree | 720 | 4,259 |
| Degree coefficient of variation | 2.238 | 2.630 |
| Mean local clustering | 0.131 | 0.201 |
| Transitivity | 0.042 | 0.047 |
| Degree assortativity `r` | −0.122 | −0.115 |
| Sampled mean shortest-path length | 3.702 | 2.806 |
| Observed diameter **lower bound** | ≥9 | ≥7 |
| Connected components | 1 | 1 |

Both graphs are globally connected in the source snapshot and contain high-degree hubs. The German graph has approximately **3.25 times the average degree** of the English graph, a fact that has direct implications for robustness comparisons. DE also has a higher maximum degree, but max degree alone does not summarize redundancy or robustness. Degree coefficient of variation exceeds two in both cases, showing strong heterogeneity relative to a graph with narrowly concentrated degrees.

The difference between *mean local clustering* (0.131 and 0.201) and *transitivity* (0.042 and 0.047) is a reminder that these are **different statistical summaries**, with distinct weighting of nodes and connected triples. A social network can have tightly clustered local groups while retaining relatively low global density.

The path estimates suggest that the more connected DE graph has shorter typical distances than ENGB. Source sampling uncertainty is approximately 0.065 for ENGB and 0.049 for DE as estimated from across-source standard errors. Because the 64 source summaries are not wholly independent of each other, these are diagnostic sampling errors, not population-wide confidence intervals. Exact graph diameters were not computed and should not be invented from the lower bounds.

Across all six language graphs the initial connected-component count is one, and the degree assortativity coefficient is negative. The broader language statistics appear in `results/all_languages_overview.csv`; our substantive comparisons remain limited to ENGB and DE.

<div class="pb"></div>

# 5. Community Structure and Visual Evidence

![Representative ego-network views, colored by Louvain community; node IDs deliberately omitted.](../figures/figure_5_community_ego_views.png)

*Figure 1. Representative 131-node ego-network samples around the highest-degree user in each graph. Each color is an algorithmically assigned Louvain community. These layouts visualize a sample and do not represent the entire graph.*

For ENGB, Louvain detects **17 communities** with modularity **0.451**. Approximately **43.4%** of its edges join vertices in different Louvain communities. For DE, the same procedure detects **10 communities**, with modularity **0.295** and **55.0%** cross-community edges. These differences are consistent with stronger algorithmic compartmentalization in ENGB, although group counts and modularity depend on resolution, topology, random seed and the method's assumptions.

At an individual level, the two roles studied here are not identical. A **hub** has many immediate connections, whereas a potential **broker** may lie on many short paths or participate in edges crossing community partitions. To distinguish them, we compare attack rankings based on raw degree, sampled betweenness and the number of a node's edges leaving its Louvain community. For the top 50 nodes, degree and betweenness rankings overlap in **30 cases** in each graph, while degree and cross-community-degree rankings overlap in **41 of 50** for ENGB and **46 of 50** for DE. Thus the bridge-oriented lists are related to the degree hubs but not identical.

The visualization and metrics alone do not prove which metric will produce the greatest fragmentation. That is the question tested by the targeted-deletion experiments in Section 8.

<div class="pb"></div>

# 6. Theoretical Models: ER and BA

**Erdős–Rényi (`G(n,m)`).** We independently generate a graph with the same number of nodes and **exactly the same number of edges** as each empirical graph. In a sparse ER ensemble, edges are placed without additional preference and the degree distribution is comparatively narrow. This is a baseline for identifying clustering and degree heterogeneity above random-link expectations.

**Barabási–Albert (`BA`).** Growth with preferential attachment provides a hub-producing mechanism. We choose an integer attachment parameter near `M/N`: `m=5` for ENGB and `m=16` for DE. This matches mean degree only approximately, and BA generation is not a fitted history of Twitch. Three independent realizations of each baseline are used to avoid making a conclusion from a single lucky graph.

| Measure | ENGB empirical | ENGB ER mean | ENGB BA mean | DE empirical | DE ER mean | DE BA mean |
|:--|--:|--:|--:|--:|--:|--:|
| Mean degree | 9.914 | 9.914 | 9.993 | 32.246 | 32.246 | 31.946 |
| Mean local clustering | **0.1309** | ~0.0015 | ~0.0089 | **0.2009** | ~0.0032 | ~0.0168 |
| Max degree | **720** | ~23 | ~338 | **4,259** | ~56 | ~635 |
| Assortativity | −0.122 | ~−0.002 | ~−0.031 | −0.115 | ~−0.001 | ~−0.011 |

![Theoretical model comparisons.](../figures/figure_4_model_comparisons.png)

*Figure 2. Empirical graphs, three ER baselines and three BA baselines. Model clustering is sampled and approximate; plotted error bars are omitted, so see the CSV for replicate values.*

Neither ER nor the standard BA model matches empirical clustering. BA produces more heterogeneous degrees than ER, but it still substantially underestimates the largest observed hubs in both graphs. For example, DE has a maximum degree of 4,259, versus approximately 635 in the three BA realizations. The mismatch shows that degree-only preferential attachment is an incomplete *description* of this snapshot. It does **not** prove that preferential attachment did or did not occur during Twitch network formation.

<div class="pb"></div>

# 7. Degree Distribution: What We Can—and Cannot—Conclude

![Empirical degree PMF and CCDF.](../figures/figure_1_degree_distributions.png)

*Figure 3. Empirical probability mass function and complementary cumulative degree distribution (CCDF), both with logarithmic axes. The observed extreme-degree tails motivate model comparison but are not power-law goodness-of-fit evidence.*

The empirical PMF and CCDF reveal strong degree heterogeneity, visible in both networks. The CCDF is defined as `P(K ≥ k)` and is less noisy than a raw histogram in regions where only a few observations have extremely high degree. In the standard BA limit, preferential attachment produces a tail with exponent `γ=3`; ER has a much narrower distribution under corresponding sparse regimes. Our finite Twitch data are not guaranteed to follow either distribution.

A straight-looking tail in log–log coordinates is **insufficient** to establish a statistically convincing scale-free network. A formal claim would require estimating a discrete power-law tail and lower cutoff, testing fit quality, comparing alternatives such as lognormal or truncated power-law tails, and quantifying finite-size effects. For this project, we use the degree distributions as empirical evidence of heterogeneity and compare them with the ER/BA generative benchmarks. We deliberately **do not report an unsupported power-law exponent** for Twitch.

The distinction matters when interpreting robustness. Networks can have hubs without being described by one universal degree exponent. In turn, two graphs with heterogeneous degree distributions can have markedly different component-size responses to deletion because of connectivity redundancy, community structure, degree-degree correlations and average degree.

<div class="pb"></div>

# 8. Focused Investigation: Node-Removal Robustness

We simulate a hypothetical loss of accounts and associated friendship edges. For any removal fraction `f`, let `G_f` denote the graph after removing the first `round(fN)` nodes in a specified order. The response is:

**`S(f) = |LCC(G_f)| / N_original`**, 

where the denominator is the initial number of users, not the current surviving nodes. AUC is the numerical integral of `S(f)` from `0` to `1`; **larger AUC indicates better retention of global connectivity** for that attack process. Every curve is exact for its prescribed order, including those based on approximated centrality rankings.

Five strategies are defined precisely:

1. **Random:** a uniformly randomized full order, independently repeated 24 times; report mean and standard deviation.
2. **Static degree:** sort all nodes descending by **initial** degree, break ties by archive-local node integer; never re-rank.
3. **Adaptive degree:** at each step remove the node with greatest **current** degree; after removal update affected neighbor degrees.
4. **Betweenness:** rank once by sampled `nx.betweenness_centrality(k=96,seed=42)`; this is approximate and may miss critical brokers.
5. **Cross-community degree:** rank once by the number of edges connecting the node to nodes assigned to other baseline Louvain communities.

The reverse-addition disjoint-set method constructs the sequence of largest-component sizes by adding nodes in reverse deletion order and joining active neighboring components. This produces an exact curve for a fixed permutation in nearly linear time, avoiding thousands of repeated connected-component searches. It is separately unit-tested against brute-force node deletions on small graphs.

**Scope.** Removing an account from a static friendship graph is a structural experiment; we do not model the platform's algorithms, moderation decisions, user replacement, messaging, or dynamic edge formation. Random deletion trials provide a Monte Carlo reference, not an external failure probability.

<div class="pb"></div>

# 9. Robustness Results and Interpretation

![Random, static and adaptive degree, approximate betweenness and cross-community removal curves.](../figures/figure_2_robustness_strategies.png)

*Figure 4. Mean random-removal trajectory and four targeted deletion strategies. For readability the plot shows 0–50% node removal; full 0–100% trajectories are saved and used for AUC.*

| Strategy | ENGB LCC at 20% | DE LCC at 20% | ENGB AUC | DE AUC |
|:--|--:|--:|--:|--:|
| Random (mean) | 0.764 | 0.790 | 0.441 | 0.479 |
| Static degree | 0.429 | 0.671 | 0.162 | 0.290 |
| **Adaptive degree** | **0.253** | **0.645** | **0.132** | **0.229** |
| Sampled betweenness | 0.465 | 0.661 | 0.191 | 0.295 |
| Cross-community degree | 0.467 | 0.678 | 0.196 | 0.308 |

**H1 supported descriptively.** In both Twitch graphs, deleting by degree causes much more fragmentation than random deletion at matched removal fractions. At 20% static-degree removal, the retained LCC is 0.429 for ENGB and 0.671 for DE, compared with 0.764 and 0.790 under random removal. This is a strong property of the sampled topology.

**H2 partly supported.** Adaptive degree attack gives lower AUC than static degree attack for both graphs and produces a particularly pronounced collapse in ENGB. Approximate betweenness removal is competitive but does not globally outperform degree-based removal in AUC; no theoretical law guarantees that it must. External-community-degree targeting is also less destructive than adaptive degree targeting in this study. Because betweenness is sampled, its ranking may change with a larger source sample.

**H3 observed but not causally identified.** The original DE graph retains substantially larger components under the specified attacks than ENGB. However, DE's average degree is 32.25 compared with 9.91 for ENGB, making simple attribution to particular hubs or modules inappropriate. We investigate this caveat using two more controlled comparisons in Section 10.

<div class="pb"></div>

# 10. Null Model and Density Sensitivity

## 10.1 Degree-preserving random rewiring

To ask how much the exact wiring adds beyond the observed degree sequence, we generate three randomized graphs per language using simple-edge swaps. Each swap preserves the degree of every node exactly (verified in code) while altering who connects to whom; it may disconnect previously connected graphs. We then apply the original **static degree ranking**, which is still valid because each node's degree is unchanged.

| Metric | ENGB actual | ENGB rewired (mean, 3) | DE actual | DE rewired (mean, 3) |
|:--|--:|--:|--:|--:|
| Static-degree attack AUC | 0.162 | 0.172 | 0.290 | 0.282 |
| LCC after 20% removal | 0.429 | 0.467 | 0.671 | 0.692 |
| Mean local clustering | 0.131 | ~0.032 | 0.201 | ~0.140 |

Despite strong clustering reductions, degree-preserving rewiring produces AUCs of similar magnitude to the observed graphs. This suggests that degree heterogeneity and the hub-removal order explain substantial aspects of the attack curves, while other topological patterns also matter. These are **three descriptive null replicates, not a formal statistical significance test**. Some ENGB surrogates became disconnected before removals; reporting their initial giant component explicitly prevents ignoring this distinction.

## 10.2 Matching mean degree through edge thinning

Because DE is much denser, we create eight new DE graphs by uniformly sampling approximately 47,080 of its edges without replacement, preserving its **9,498 nodes** but matching the ENGB average degree of approximately 9.91. We then recompute static degree and random-removal curves (six random permutations per thinned graph). Average initial LCC drops to **0.899**; many isolated nodes appear as a result of thinning. Mean static-degree AUC is **0.142** with an LCC of **0.367** at 20% removal; mean random AUC is **0.405**.

This is a **sensitivity experiment, not a fair causal test of language or of density alone**. Uniform thinning modifies local clustering, node degrees and component structure simultaneously, and the thinned graphs do not begin fully connected. Nevertheless, the large change in robustness shows that the initial ENGB–DE difference is heavily confounded by network connectivity levels, and simplistic explanations about one language group being inherently more robust are unwarranted.

<div class="pb"></div>

# 11. Discussion, Limitations and Conclusions

**Summary.** The empirical Twitch graphs exhibit heterogeneous degrees, nontrivial local clustering, negative degree assortativity and detectable community structure. Neither ER nor standard BA reproduces the observed clustering, while BA only partly captures the broad degree variability. Random account removals preserve connectivity substantially better than targeted removal. Recomputing degree during deletion is a particularly strong fragmentation strategy. The unmodified German graph retains a larger LCC under the chosen fractions, but its much greater mean degree strongly affects any interpretation of that contrast.

**Limitations.** (1) The datasets are **May 2018 static snapshots**, not longitudinal ties; no growth, fitness or preferential attachment mechanism is identified from time series. (2) The source is a sampled mutual-friendship topology, not observed interaction flows. (3) Missing ties and node-selection effects may change computed centralities and degree tails. (4) Shortest paths and diameter are sampled/partially bounded, and betweenness ranks are approximate. (5) A fitted Louvain partition is not a validated sociological group. (6) Three model/null realizations and 24 random failure permutations are suitable for a course investigation but insufficient for strong probabilistic generalization. (7) The two languages differ in network size, edge count and degree distribution, so a language effect cannot be isolated from those factors. (8) The analysis measures connectivity, not platform availability, monetary impact, information diffusion or real account vulnerabilities.

**Possible extensions.** A larger ensemble of degree-preserving nulls, multiple Louvain seeds/resolution values, increasing betweenness sample sizes and alternative degree-matched sampling designs could test numerical stability. If genuine temporal snapshots become available, attachment and aging processes could be estimated rather than inferred from a single heavy-tailed plot. Robustness to edge deletion and simulated link redundancy could extend the current focused node-removal question.

**Conclusion.** The most defensible finding is about the specified mathematical experiment: under equal removal fractions, strategic deletion of important accounts fragments the two empirical friendship graphs more quickly than random deletion, and an adaptive degree strategy is particularly destructive. How strongly this applies to real Twitch behavior remains an open question. The results support the broader network science lesson that structural measures and mechanistic explanations must be distinguished.

## References and attribution

1. Stanford Network Analysis Project, *Twitch Social Networks*, https://snap.stanford.edu/data/twitch-social-networks.html (source of the six language networks).
2. Rozemberczki, B., Allen, C. and Sarkar, R. (2019). *Multi-scale Attributed Node Embedding*. arXiv:1909.13021 (credited in the Twitch archive).
3. Barabási, A.-L. (2016), *Network Science*, Cambridge University Press / online textbook (course reference).
4. Blondel, V. D., Guillaume, J.-L., Lambiotte, R. and Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics*, P10008.
5. ELTE Network Science (2026), *Network Science Project Work, 2026 Fall* (provided instructor requirements).

**Reproduction / AI-use statement:** Analysis code, experimental settings and results are in the companion repository. See `AI_DISCLOSURE.md`. This is an AI-assisted draft that requires final independent team review; replace the team-name placeholder before submission.
