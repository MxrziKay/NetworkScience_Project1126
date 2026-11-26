"""Minimal correctness checks before trusting attack tolerance curves."""
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/'src'))
import networkx as nx
from analyze_twitch import robustness_curve,adaptive_degree_order

class TestRobustness(unittest.TestCase):
    def test_curve_matches_bruteforce(self):
        for seed in [11,23,42]:
            g=nx.gnp_random_graph(32,.12,seed=seed)
            for order in [list(g),adaptive_degree_order(g)]:
                curve=robustness_curve(g,order)
                copy=g.copy()
                self.assertAlmostEqual(curve[0],len(max(nx.connected_components(g),key=len))/len(g))
                for i in range(len(g)+1):
                    expected=max([len(c) for c in nx.connected_components(copy)],default=0)/len(g)
                    self.assertAlmostEqual(curve[i],expected)
                    if i<len(g):copy.remove_node(order[i])
    def test_star_hub_attack(self):
        g=nx.star_graph(10)
        order=sorted(g,key=lambda n:(-g.degree(n),n))
        c=robustness_curve(g,order)
        self.assertAlmostEqual(c[0],1)
        self.assertAlmostEqual(c[1],1/11)
        self.assertAlmostEqual(c[-1],0)
    def test_adaptive_order_is_permutation(self):
        g=nx.barabasi_albert_graph(100,3,seed=42)
        order=adaptive_degree_order(g)
        self.assertEqual(len(order),len(g))
        self.assertEqual(set(order),set(g))

if __name__=='__main__':unittest.main()
