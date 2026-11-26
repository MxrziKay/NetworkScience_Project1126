# Structural Analysis and Robustness of Twitch Social Networks

**ELTE Data Science MSc — Network Science, Fall 2026**  
**Team members:** [FILL IN NAMES AND STUDENT IDS]  
**Research question:** *How do degree heterogeneity, community organization and the targeting rule shape the structural vulnerability of English- and German-language Twitch friendship networks?*

## Project at a glance

The project uses the **Twitch Social Networks / MUSAE** archive from Stanford SNAP (May 2018 snapshot) to investigate two real undirected, unweighted mutual-friendship networks: **ENGB** (7,126 users, 35,324 edges) and **DE** (9,498 users, 153,138 edges). The other four language networks are described as context only. Node IDs are archive-local integers (`new_id`) and must not be confused with the separate `id` field.

The study satisfies the five substantive parts of the assignment:

- **A — Construction:** archive inspection, node/edge semantics, duplicate checks, no self-loops, optional user attributes, representative community-colored ego views.
- **B — Structure:** degree distribution and mean, density, clustering, assortativity, centrality, sampled shortest-path length and a diameter **lower bound**, connected components, Louvain communities and modularity.
- **C — Theory:** three independent matched-**N/M** ER `G(n,m)` and matched-approximate-average-degree BA simulations for *each* empirical graph, with degree-preserving rewiring as a supplementary null model.
- **D — Focused phenomenon:** exact LCC curves under random, static-degree, **adaptive-degree**, approximate-betweenness, and inter-community-degree removal. Robustness is expressed as the integrated LCC curve (AUC). An edge-thinning sensitivity test checks the consequence of matching mean degrees.
- **E — Reflection:** static-data assumptions, no observed temporal link formation, missing edges, uncertainty, sampling issues, connection-density confounding, simulation-versus-real-service failure.

### Main results (recompute to verify)

| Statistic | ENGB | DE |
|---|---:|---:|
| Mean degree | 9.914 | 32.246 |
| Mean local clustering | 0.131 | 0.201 |
| Assortativity | -0.122 | -0.115 |
| Louvain modularity | 0.451 | 0.295 |
| LCC after static top-degree 20% removal, / original N | 0.429 | 0.671 |
| AUC: random removal (24 replicates) | 0.441 | 0.479 |
| AUC: static degree attack | 0.162 | 0.290 |
| AUC: adaptive degree attack | 0.132 | 0.229 |

**Do not infer causality from cross-language comparisons:** DE is much denser. A transparent random edge-thinning sensitivity experiment changes the comparison and starts DE with about 90% of users in its LCC. Null rewiring preserves degree but changes clustering and connectedness. Neither represents real Twitch behavior.

## Dataset and how to obtain it

Original dataset: https://snap.stanford.edu/data/twitch-social-networks.html  
Download `twitch.zip` from this page and place the unmodified file in `data/twitch.zip`. We intentionally do **not** redistribute the SNAP dataset in this submission; include original attribution and check the source's data-use conditions. Files inside the archive are accessed without extraction.

- User records: `twitch/<LANG>/musae_<LANG>_target.csv` (`new_id`, `days`, `views`, `mature`, `partner`, etc.)
- Edge list: `twitch/<LANG>/musae_<LANG>_edges.csv` (`from`, `to`)
- Additional feature JSON files are not required for the present research question.
- The French user table contains **two duplicate `new_id` rows** (detected during the descriptive check), handled with `drop_duplicates`. ENGB and DE had no repeated user IDs. Other duplicate/self-loop validations are recorded in `data_quality.csv`.

No user names, profiles or account-level IDs are published in the results folder; only aggregate findings and anonymous node topology are used.

## Reproduce the project

Requires Python 3.10+.

```bash
python -m pip install -r requirements.txt
# Run the independent stages in RUN_STEPS.md (recommended).
# Optional single-command orchestrator on machines with sufficient resources:
python src/run_project.py --zip data/twitch.zip --output .
python src/run_sensitivity.py --zip data/twitch.zip --output . --reps 8
python -m unittest discover -s tests -v
```

The independent commands in [RUN_STEPS.md](RUN_STEPS.md) are the **verified reproduction path**. The `run_project.py` convenience orchestrator combines them but may exceed memory or uninterrupted compute budgets in restricted environments. Default seeds are fixed (42 plus transparent offsets); the results directory records the experimental parameters. A notebook with explanatory live code and compact demonstrations is in `notebooks/Twitch_Project_Demo.ipynb`.

If computational resources are limited, run the scripts with `--trials 8 --model-reps 1 --null-reps 1` first; publication results use **24 random attack replicates, 3 ER and BA instances per language, 3 degree-preserving surrogates, and 8 thinning replicates**. `nx.betweenness_centrality` uses 96 source nodes and is *approximate*, whereas each LCC curve for a specified order is computed exactly by reverse-addition union-find.

## Structure

```
README.md
RUN_STEPS.md
AI_DISCLOSURE.md
requirements.txt
data/README.md                  # dataset download instructions; not the archive itself
src/analyze_twitch.py          # reusable NetworkX methods
src/run_core.py                # structural analysis in isolated process
src/run_attacks.py             # targeted and random failure curves
src/run_models.py              # ER and BA reference ensembles
src/run_null.py                # degree-preserving rewired surrogate ensembles
src/run_sensitivity.py         # DE edge-thinning sensitivity test
src/run_project.py             # optional convenience workflow driver
src/aggregate.py               # results merge and visualizations
tests/test_robustness.py        # unit tests for exact LCC curves and adaptive deletion
notebooks/Twitch_Project_Demo.ipynb
results/*.csv, results/manifest.json
figures/*.png
report/Twitch_Network_Science_Report_DRAFT.md
report/Twitch_Network_Science_Report_DRAFT.pdf
```

## Scientific notes / limitations

1. All language-specific friendship graphs are **static, undirected, unweighted snapshots**. An absent edge does not prove two accounts do not interact elsewhere. A node removed from a graph is a *thought experiment*, not an actual suspended account or a service outage.
2. Betweenness uses source sampling (`k=96`), so its ranking is approximate and sensitive to the seed/sample size. For very large graphs exact path lengths are expensive; average shortest path is estimated using 64 uniformly sampled sources (all reachable targets), and the largest observed sampled eccentricity is a **lower bound** on graph diameter, **not an exact diameter**.
3. The ER baseline fixes N and edge count exactly. BA generates each new node with an integer `m`, so it is only approximately degree matched. The BA networks are generated cross-sectionally and do **not** prove preferential attachment occurred on Twitch.
4. Real-network clustering is calculated exactly. To keep ensembles feasible, model and degree-preserving-null **mean local clustering is estimated from 30,000 uniformly sampled node-wedges**, and reported as approximate.
5. Adaptive degree recomputes current degree after every deletion; the other targeted strategies use **initial** rankings. Louvain communities are algorithmic estimates without external labels.
6. Rewiring preserves the node-by-node degree sequence but may disconnect the graph; it is used as an explanatory comparison, not a claim about what would happen if Twitch connections were randomized.
7. The simulated density matching by random edge deletion is a deliberately aggressive perturbation; it creates isolated nodes and cannot isolate a unique causal influence of density.

## Submission checklist (complete before submission)

- [ ] Fill in the team members on the README and report cover.
- [ ] Each team member reviews the code and can explain union-find, Louvain, model matching and limitations.
- [ ] Run the code on your own machine; compare the CSV/plots and log Python/package versions.
- [ ] Ensure the final repository has the report, figures, results, source code, dependencies, and AI disclosure.
- [ ] Create **one** GitHub repository for the team and grant access to `sziklaye` before **26 Nov 2026, 23:59** (per instructor's provided assignment).
- [ ] Register for the **3 or 10 December 2026** presentation; prepare a 10–15-minute oral defense and live code demonstration.

## References

- Benedek Rozemberczki, Carl Allen and Rik Sarkar (2019), *Multi-scale Attributed Node Embedding*, arXiv:1909.13021. Attribution supplied by the Twitch archive.
- Stanford Network Analysis Project (SNAP), *Twitch Social Networks*: https://snap.stanford.edu/data/twitch-social-networks.html.
- Albert-László Barabási, *Network Science*, textbook sections on ER, BA, degree correlations and robustness (course readings).
- Network Science Project Work, 2026 Fall, supplied instructor handout.

## AI-use disclosure

See [AI_DISCLOSURE.md](AI_DISCLOSURE.md). AI assistance was used; independent review and accountability remain with the project team.
