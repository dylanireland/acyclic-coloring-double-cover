#!/usr/bin/env python3
"""Second program for the paper "Acyclic and star colorings of a graph and of its bipartite double cover".

It shares no code with verify.py and uses other methods: it goes through all partitions of the vertices of the smallest
example, compares the list of edges that is printed in the paper, looks at the rows and columns of the construction
directly, follows the two proofs step by step on random graphs, and computes the constants with 40 digits.

Python 3.8 or later, no packages. The last line is CONFIRMED, otherwise the program stops with an error.
"""
import itertools
import random
from decimal import Decimal, getcontext

getcontext().prec = 40
rng = random.Random(6)


def is_forest(vertices, edges):
    """A graph is a forest if and only if it has as many edges as vertices minus components."""
    root = {v: v for v in vertices}

    def find(v):
        while root[v] != v:
            v = root[v]
        return v
    for a, b in edges:
        a, b = find(a), find(b)
        if a == b:
            return False
        root[a] = b
    return True


def has_two_colored_path(edges, color):
    """A path a, u, v, b with the colors of v, u, v, u ... : look at the middle edge."""
    nbs = {}
    for a, b in edges:
        nbs.setdefault(a, []).append(b)
        nbs.setdefault(b, []).append(a)
    return any(any(a != v and color[a] == color[v] for a in nbs[u]) and any(b != u and color[b] == color[u] for b in nbs[v])
               for u, v in edges)


def partitions(n, k):
    """All partitions of 0..n-1 into at most k classes, as strings of class numbers."""
    word = [0] * n

    def go(i, used):
        if i == n:
            yield word
            return
        for c in range(min(k, used + 1)):
            word[i] = c
            yield from go(i + 1, max(used, c + 1))
    return go(0, 0)


def acyclic(n, edges, word):
    if any(word[a] == word[b] for a, b in edges):
        return False
    for c, d in itertools.combinations(range(max(word) + 1), 2):
        if not is_forest([v for v in range(n) if word[v] in (c, d)], [e for e in edges if {word[e[0]], word[e[1]]} == {c, d}]):
            return False
    return True


# 1. the graph with six vertices
names = 'abcxyz'
E = [(1, 2), (4, 5)] + [(i, j) for i in range(3) for j in range(3, 6)]
assert not any(acyclic(6, E, w) for w in partitions(6, 4)) and any(acyclic(6, E, w) for w in partitions(6, 5))
D = [(u, v + 6) for u, v in E] + [(v, u + 6) for u, v in E]
assert not any(acyclic(12, D, w) for w in partitions(12, 3))
label = [v + '1' for v in names] + [v + '2' for v in names]
classes = {1: 'a1 b1 c1 a2', 4: 'x1 y1 z1 x2', 2: 'b2 y2', 3: 'c2 z2'}
printed = {(1, 4): 'a1x2 b1x2 c1x2 a2x1 a2y1 a2z1', (1, 2): 'a1y2 b1y2 c1y2 c1b2', (1, 3): 'a1z2 b1z2 c1z2 b1c2',
           (2, 4): 'x1b2 y1b2 z1b2 z1y2', (3, 4): 'x1c2 y1c2 z1c2 y1z2', (2, 3): ''}
where = {v: c for c, cls in classes.items() for v in cls.split()}
assert sorted(where) == sorted(label)
for pair, text in printed.items():
    computed = {frozenset((label[u], label[v])) for u, v in D if {where[label[u]], where[label[v]]} == set(pair)}
    assert computed == {frozenset((e[:2], e[2:])) for e in text.split()}
    assert is_forest(label, [tuple(e) for e in computed])
assert all(where[label[u]] != where[label[v]] for u, v in D)
print('six vertices: no acyclic coloring of G with 4 colors and none of G x K_2 with 3; the list of edges in the paper is right')

# 2. rows and columns: between them one side has all degrees at most 1
for q in (2, 3, 5, 7, 11):
    points = [(x, y) for x in range(q) for y in range(q)]
    slopes = [None] + list(range(q))

    def number(p, slope):
        return p[0] if slope is None else (p[1] - slope * p[0]) % q
    for slope in slopes:
        for _ in range(3):
            image = rng.sample(range(q), q)
            for x, y in itertools.product(range(q), repeat=2):
                row, column = [p for p in points if p[0] == x], [p for p in points if p[1] == y]
                degree = [sum(image[number(r, slope)] == number(c, slope) for c in column) for r in row]
                degree2 = [sum(image[number(r, slope)] == number(c, slope) for r in row) for c in column]
                assert max(degree) <= 1 or max(degree2) <= 1
                assert sum(degree) == q
print('q = 2, 3, 5, 7, 11: for every direction one side of the graph between a row and a column has all degrees at most 1')


# 3. the counting argument on random graphs with greedy acyclic colorings
def planes(q, N):
    points = [(x, y) for x in range(q) for y in range(q)]
    edges, choice = [], {}
    for h, i in itertools.combinations(range(N), 2):
        slope, image = rng.choice([None] + list(range(q))), rng.sample(range(q), q)
        choice[h, i] = (slope, image)
        num = {p: p[0] if slope is None else (p[1] - slope * p[0]) % q for p in points}
        edges += [((h,) + a, (i,) + b) for a in points for b in points if image[num[a]] == num[b]]
    return [(i,) + p for i in range(N) for p in points], edges, choice


for q, N in ((2, 8), (3, 7), (3, 9)):
    for _ in range(4):
        V, edges, choice = planes(q, N)
        adj = {v: set() for v in V}
        for a, b in edges:
            adj[a].add(b)
            adj[b].add(a)
        order = V[:]
        rng.shuffle(order)
        color, members = {}, []
        for v in order:
            for c in range(len(members) + 1):
                if c == len(members):
                    members.append([])
                if any(u in adj[v] for u in members[c]):
                    continue
                ok = True
                for d in range(len(members)):
                    if d != c and ok:
                        U = members[c] + [v] + members[d]
                        ok = is_forest(U, [(a, b) for a in members[c] + [v] for b in members[d] if b in adj[a]])
                if ok:
                    color[v] = c
                    members[c].append(v)
                    break
        members = [m for m in members if m]
        pairs = [(m[j], m[j + 1]) for m in members for j in range(0, len(m) - 1, 2)]
        assert len(members) >= q * q * N - 2 * len(pairs)
        for (u, u2), (w, w2) in itertools.combinations(pairs, 2):
            assert not (w in adj[u] and w2 in adj[u] and w in adj[u2] and w2 in adj[u2])
        for u, u2 in pairs:                                     # a pair inside a plane is on exactly one line
            if u[0] == u2[0]:
                on = [s for s in [None] + list(range(q)) if (u[1] == u2[1] if s is None else (u[2] - s * u[1] - u2[2] + s * u2[1]) % q == 0)]
                assert len(on) == 1
        cov = [((a, 1), (b, 2)) for a, b in edges] + [((b, 1), (a, 2)) for a, b in edges]
        col = {(v, s): (v[0], v[s], s) for v in V for s in (1, 2)}
        assert all(col[a] != col[b] for a, b in cov) and not has_two_colored_path(cov, col) and len(set(col.values())) == 2 * q * N
print('random graphs: the steps of the counting argument hold for greedy acyclic colorings, G x K_2 has a star coloring with 2qN colors')

# 4. Proposition 6: a star coloring of G x K_2 with n colors gives one of G with at most 2n^2 - n colors
tested = 0
while tested < 300:
    n = rng.randint(3, 9)
    G = [e for e in itertools.combinations(range(n), 2) if rng.random() < rng.choice((0.3, 0.5, 0.7))]
    if not G:
        continue
    cov = [((a, 1), (b, 2)) for a, b in G] + [((b, 1), (a, 2)) for a, b in G]
    verts = [(v, s) for v in range(n) for s in (1, 2)]
    rng.shuffle(verts)
    f = {}
    for v in verts:
        c = 0
        while True:
            f[v] = c
            part = [e for e in cov if e[0] in f and e[1] in f]
            if all(f[a] != f[b] for a, b in part) and not has_two_colored_path(part, f):
                break
            c += 1
    k = max(f.values()) + 1
    new = {}
    for v in range(n):
        i, j = f[v, 1], f[v, 2]
        inside = [w for w in range(n) if ((v, w) in G or (w, v) in G) and (f[w, 1], f[w, 2]) == (i, j)]
        assert not (i == j and inside)
        if not inside or len(inside) > 1:
            role = 'center'
        else:
            w = inside[0]
            more = [x for x in range(n) if ((x, w) in G or (w, x) in G) and (f[x, 1], f[x, 2]) == (i, j)]
            role = 'leaf' if len(more) > 1 or w < v else 'center'
        new[v] = (i, j, role)
    assert all(new[a] != new[b] for a, b in G) and not has_two_colored_path(G, new)
    assert len(set(new.values())) <= 2 * k * k - k
    tested += 1
print('Proposition 6: the construction of the proof gives a star coloring in 300 random cases')

# 5. constants with 40 digits
rows = []
for q in (2, 3, 5, 7, 11, 13, 101, 1009):
    Q = Decimal(q)
    N = int((400 * Q ** 4 * Q.ln()).to_integral_value(rounding='ROUND_CEILING'))
    lam = (Q * Q * N).ln()
    s = (2 * Q * (Q + 1) * lam).to_integral_value(rounding='ROUND_CEILING')
    t = (4 * Q ** 4 * lam).to_integral_value(rounding='ROUND_CEILING')
    A = (Q + 1).ln() + (s + 1) * (Q * N).ln() - s * (s + 1) / (2 * Q * (Q + 1))
    B = (t + 1) * (2 * lam - Decimal(2).ln()) - t * (t + 1) / (2 * Q ** 4)
    assert A < -Decimal(2).ln() and B < -Decimal(2).ln()
    low = Q * Q * N - Q * Q * (Q + 1) * s - 2 * (2 * Q * Q - 1) * t
    assert low >= Q * Q * N - 17 * Q ** 6 * lam
    if q >= 3:
        n = 2 * Q * N
        assert low >= Q * Q * N / 2 and n <= 801 * Q ** 5 * Q.ln() and low >= n ** Decimal('1.2') / (16 * n.ln() ** Decimal('0.2'))
        rows.append('q=%d: %.3f' % (q, n / low))
print('constants are right; proved bound for chi(G x K_2)/chi(G) with N = 400 q^4 ln q: ' + ', '.join(rows))
print('CONFIRMED')
