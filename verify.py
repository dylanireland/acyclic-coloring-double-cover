#!/usr/bin/env python3
"""Checks for the paper "Acyclic and star colorings of a graph and of its bipartite double cover".

Everything is tested from the definitions. A proper coloring is acyclic if no cycle has only two colors, and it is a star
coloring if no path with four vertices has only two colors. G x K_2 has the vertices (v,1), (v,2), and (u,1) is adjacent to
(v,2) if u and v are adjacent in G.

Python 3.8 or later, no packages. The last line is CONFIRMED, otherwise the program stops with an error.
"""
import itertools
import math
import random
import time
from fractions import Fraction

START = time.time()


def say(text):
    print('%5.1f s  %s' % (time.time() - START, text), flush=True)


# A graph is a list of sets of neighbors.
def graph(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def cover(G):
    """G x K_2. The vertex (v, 1) has the number 2v and (v, 2) has the number 2v+1."""
    return graph(2 * len(G), [(2 * u, 2 * v + 1) for u in range(len(G)) for v in G[u]])


def cycle_through(G, color, w):
    """Is there a cycle with two colors through w among the vertices that have a color?"""
    by_color = {}
    for v in G[w]:
        if v in color:
            by_color.setdefault(color[v], []).append(v)
    for c, nbs in by_color.items():
        seen = {w}
        for start in nbs:                       # two neighbors of w in one component without w give a cycle
            if start in seen:
                return True
            stack = [start]
            seen.add(start)
            while stack:
                x = stack.pop()
                for y in G[x]:
                    if y not in seen and color.get(y) in (c, color[w]):
                        seen.add(y)
                        stack.append(y)
    return False


def path_through(G, color, w):
    """Is there a path with four vertices and two colors through w among the vertices that have a color?"""
    for b in G[w]:
        if b not in color:
            continue
        ends = [a for a in G[b] if a != w and color.get(a) == color[w]]
        if ends and any(x != b and color.get(x) == color[b] for x in G[w]):
            return True                                                     # x, w, b, a
        if any(x != b and color.get(x) == color[b] for a in ends for x in G[a]):
            return True                                                     # w, b, a, x
    return False


def least(G, bad):
    """The least number of colors of a proper coloring in which no vertex is 'bad'. All colorings are tried."""
    def go(v, color, used, k):
        if v == len(G):
            return True
        for c in range(min(k, used + 1)):
            if any(color.get(u) == c for u in G[v]):
                continue
            color[v] = c
            if not bad(G, color, v) and go(v + 1, color, max(used, c + 1), k):
                return True
            del color[v]
        return False
    k = 1
    while not go(0, {}, 0, k):
        k += 1
    return k


def acyclic(G):
    return least(G, cycle_through)


def star(G):
    return least(G, path_through)


def canonical(G):
    n = len(G)
    inv = [(len(G[v]), sorted(len(G[u]) for u in G[v]), sum(len(G[v] & G[u]) for u in G[v])) for v in range(n)]
    cells = [[v for v in range(n) if inv[v] == key] for key in sorted({repr(i): i for i in inv}.values())]
    best = None
    for parts in itertools.product(*(itertools.permutations(c) for c in cells)):
        place = {v: i for i, v in enumerate(v for p in parts for v in p)}
        code = tuple(sorted(tuple(sorted((place[u], place[v]))) for v in range(n) for u in G[v] if u < v))
        if best is None or code < best:
            best = code
    return best


def connected_graphs(n):
    if n == 1:
        return [graph(1, [])]
    found = {}
    for old in connected_graphs(n - 1):
        edges = [(u, v) for v in range(n - 1) for u in old[v] if u < v]
        for size in range(1, n):
            for nb in itertools.combinations(range(n - 1), size):
                G = graph(n, edges + [(u, n - 1) for u in nb])
                found.setdefault(canonical(G), G)
    return list(found.values())


# 1. all connected graphs with at most 6 vertices
SIX = graph(6, [(1, 2), (4, 5)] + [(i, j) for i in range(3) for j in range(3, 6)])          # a b c x y z
C5 = graph(5, [(i, (i + 1) % 5) for i in range(5)])
smaller_a, smaller_s = [], []
for n in range(1, 7):
    graphs = connected_graphs(n)
    assert len(graphs) == [1, 1, 2, 6, 21, 112][n - 1]
    for G in graphs:
        D = cover(G)
        a, s, a2, s2 = acyclic(G), star(G), acyclic(D), star(D)
        assert a2 <= a <= 2 * a2 * a2 - a2 and s2 <= s <= 2 * s2 * s2 - s2 and a <= s and a2 <= s2
        if a2 < a:
            smaller_a.append((n, canonical(G), a, a2))
        if s2 < s:
            smaller_s.append((n, canonical(G), s, s2))
assert smaller_a == [(6, canonical(SIX), 5, 4)]
assert [x for x in smaller_s if x[0] <= 5] == [(5, canonical(C5), 4, 3)]
say('connected graphs with at most 6 vertices: chi_a(G x K_2) < chi_a(G) only for one graph, 4 < 5; chi_s: first C_5, 3 < 4')

# 2. the coloring of the smallest example, the coloring of C_10, the Moebius ladder, complete graphs
colors = {2 * v + side: int(pair[side]) for v, pair in enumerate(('11', '12', '13', '44', '42', '43')) for side in (0, 1)}
D = cover(SIX)
assert all(colors[u] != colors[v] for u in range(12) for v in D[u]) and not any(cycle_through(D, colors, w) for w in range(12))
D5, walk = cover(C5), [0]
while len(walk) < 10:
    walk.append(min(D5[walk[-1]] - set(walk)))
assert all(len(nbs) == 2 for nbs in D5) and 0 in D5[walk[9]]                      # C_5 x K_2 is a cycle of length 10
ten = dict(zip(walk, (1, 2, 3, 1, 2, 3, 1, 2, 1, 3)))
assert all(ten[u] != ten[v] for u in range(10) for v in D5[u])
assert not any(path_through(D5, ten, w) for w in range(10))
ladder = graph(8, [(i, (i + 1) % 8) for i in range(8)] + [(i, i + 4) for i in range(4)])
assert (star(ladder), star(cover(ladder)), acyclic(ladder), acyclic(cover(ladder))) == (6, 4, 4, 3)
for n in range(3, 6):
    K = graph(n, itertools.combinations(range(n), 2))
    assert acyclic(K) == acyclic(cover(K)) == n
say('the coloring in Figure 1 is acyclic; Moebius ladder with 8 vertices: chi_s 6 and 4, chi_a 4 and 3')


# 3. the construction: planes over the field with q elements, matched lines
def directions(q):
    """For each direction a dictionary: point -> number of the line with this direction."""
    points = list(itertools.product(range(q), repeat=2))
    return [{p: p[0] for p in points}] + [{p: (p[1] - m * p[0]) % q for p in points} for m in range(q)]


rng = random.Random(28)
for q, N, runs in ((2, 5, 20), (3, 5, 20), (5, 4, 8), (7, 3, 4)):
    dirs = directions(q)
    points = list(dirs[0])
    number = {(i, p): i * q * q + j for i in range(N) for j, p in enumerate(points)}
    for _ in range(runs):
        edges = []
        for i in range(N):
            for h in range(i):
                line, image = rng.choice(dirs), rng.sample(range(q), q)
                edges += [(number[h, a], number[i, b]) for a in points for b in points if line[b] == image[line[a]]]
        D = cover(graph(q * q * N, edges))
        colors = {2 * number[i, p] + side: (i, p[side], side) for i in range(N) for p in points for side in (0, 1)}
        assert len(set(colors.values())) == 2 * q * N
        assert all(colors[u] != colors[v] for u in range(len(D)) for v in D[u])
        assert not any(path_through(D, colors, w) for w in range(len(D)))
say('the construction: the coloring of G x K_2 with 2qN colors is a star coloring for 52 random graphs, q = 2, 3, 5, 7')

# 4. the probabilities (a) and (b), counted over all directions and all bijections
for q in (2, 3, 5):
    dirs = directions(q)
    points = list(dirs[0])
    images = list(itertools.permutations(range(q)))
    total = len(dirs) * len(images)
    assert len(dirs) == q + 1 and all(sum(d[a] == d[b] for d in dirs) == 1 for a, b in itertools.combinations(points, 2))
    for a in points:
        for b in points:
            assert Fraction(sum(d[b] == im[d[a]] for d in dirs for im in images), total) == Fraction(1, q)
    for l1, l2 in itertools.product(range(q), repeat=2):
        assert Fraction(sum(im[l1] == l2 for im in images), total) == Fraction(1, q * (q + 1))
say('q = 2, 3, 5: probability 1/q for two points and 1/(q(q+1)) for two lines, by counting all cases')

# 5. the inequalities with explicit constants
primes = [p for p in range(2, 2000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
for q in primes:
    main = math.ceil(400 * q ** 4 * math.log(q))
    for N in sorted({2, 3, 10, 100, q + 1, q ** 4, main, 10 * main}):
        lam = math.log(q * q * N)
        s, t = math.ceil(2 * q * (q + 1) * lam), math.ceil(4 * q ** 4 * lam)
        log_a = math.log(q + 1) + (s + 1) * math.log(q * N) + s * (s + 1) / 2 * math.log1p(-1 / (q * (q + 1)))
        log_b = (t + 1) * (2 * lam - math.log(2)) + t * (t + 1) / 2 * math.log1p(-1 / q ** 4)
        assert log_a < math.log(0.5) and log_b < math.log(0.5)
        assert q * q * (q + 1) * s + 2 * (2 * q * q - 1) * t <= 17 * q ** 6 * lam
    if q >= 3:
        assert 17 * q ** 6 * math.log(q * q * main) <= q * q * main / 2
        n = 2 * q * main
        assert n <= 801 * q ** 5 * math.log(q) and q * q * main / 2 >= n ** 1.2 / (16 * math.log(n) ** 0.2)
say('the union bounds and the constants 17, 400, 801 and 16 are right for all %d primes q < 2000' % len(primes))
print('CONFIRMED')
