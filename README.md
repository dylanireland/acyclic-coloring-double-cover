# Acyclic and star colorings of a graph and of its bipartite double cover

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

<!-- paper: add the Hexagon link here -->

Color the points of a network such that linked points always have different colors and no closed round trip shows only two
colors. Such a coloring is called acyclic. The least number of colors is the acyclic chromatic number of the network.

Every network has a double. The double has two copies of each point, a first one and a second one. For every link between two
points u and v of the network it has two links: from the first copy of u to the second copy of v, and from the first copy of v
to the second copy of u. In the language of graph theory this is the direct product G x K_2, or the bipartite double cover.

If a network can be colored with n colors, so can its double: give both copies the color of the original point. In 2008
S. Špacapan and A. Tepeh Horvat [1] showed that the double can need fewer colors, but not fewer than about the square root of
half the number, and asked whether there is a constant c > 0 such that the double always needs at least c times as many colors
as the network itself.

The paper in this repository, [paper.tex](paper.tex), shows that there is no such constant.

## The smallest example

Take six points a, b, c, x, y, z. Link b with c, link y with z, and link each of a, b, c with each of x, y, z.

This network needs five colors. If two of the points a, b, c had the same color and two of the points x, y, z as well, these
four points would give a round trip with two colors. The double needs only four colors:

| point | a | b | c | x | y | z |
| --- | --- | --- | --- | --- | --- | --- |
| color of the first copy | 1 | 1 | 1 | 4 | 4 | 4 |
| color of the second copy | 1 | 2 | 3 | 4 | 2 | 3 |

No network with fewer points has a double that needs fewer colors than the network itself, and with six points this is the
only one.

## The large examples

Take many square boards with q times q points, where q is a prime number. For any two boards choose at random one of the q + 1
directions of straight lines (the lines wrap around at the edges of a board), and pair the q parallel lines of this direction on
one board with those on the other board, also at random. Link every point of a line with every point of its partner.

- The double can be colored with 2q colors per board: the color of a first copy tells the board and the column, and the color
  of a second copy tells the board and the row. The lines that are linked can agree with the columns or with the rows, but not
  with both, and this is why no round trip has only two colors.
- The network itself has so many round trips of length four that, with many boards, hardly any two points can have the same
  color. So it needs almost q times q colors per board.

The paper has all constants. With n colors for the double, the network itself can need more than n^(6/5) divided by a small power
of log n. It never needs more than 2 n^2 - n [1], so the true exponent is somewhere between 6/5 and 2. The same is true for star
colorings, where already a path with four points must have three colors.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes a few seconds. The last line has to be CONFIRMED. The program
knows only the rules above. It goes through all connected networks with at most 6 points, tests the coloring of the double for
random choices of the lines, counts the probabilities that the proof uses, and tests its inequalities for all prime numbers
below 2000.

    python3 second_check.py

This also takes a few seconds. It shares no code with the first program and follows the steps of the proofs on random networks.

The programs only cover examples. The general statements rest on the proofs in the paper, which do not use them.

How the work was made is stated in the Acknowledgments of the paper.

1. S. Špacapan and A. Tepeh Horvat, [On acyclic colorings of direct products](https://doi.org/10.7151/dmgt.1408), *Discussiones
   Mathematicae Graph Theory* 28 (2008), 323-333.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this
work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
