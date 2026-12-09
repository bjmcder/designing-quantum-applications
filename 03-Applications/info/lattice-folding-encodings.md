<!-- techlint: ste flavored -->
# Qubit Encodings for Lattice Protein Folding

<a id="audience"></a>
Audience and prerequisites: these notes assume Unit 1
([01-Building-Blocks/README.md](../../01-Building-Blocks/README.md)) and basic
QAOA from
[02-Assembling/notebooks/qaoa.ipynb](../../02-Assembling/notebooks/qaoa.ipynb).
The *Quantum Approximate Optimization Algorithm (QAOA)* is a variational
algorithm that alternates a cost layer, which encodes the problem, with a mixing
layer. Terms and symbols are defined at first use. Two reference lists are at
the end: the [Glossary of terms](#glossary-of-terms) and the
[Glossary of symbols](#glossary-of-symbols). Read the
[Symbol conventions](#symbol-conventions) before the equations.

Source: H. Linn, I. Lyngfelt, L. García-Álvarez, and G. Johansson, "Resource
analysis of quantum algorithms for coarse-grained protein folding models,"
Phys. Rev. Research 6, 033112 (2024). Section, equation, table, and
appendix numbers below refer to that paper. Code from the authors:
<https://github.com/HannaLinn/resources-qaoa-protein-folding>.

These notes cover only how a protein conformation becomes a bitstring and what
circuit the paper assumes. The Hamiltonian appears only where it forces extra
qubits or rules out bitstrings.

## Symbol conventions

<a id="symbol-conventions"></a>
The course notation is the table in the
[Unit 1 README](../../01-Building-Blocks/README.md#glossary-of-symbols). These notes keep
the symbols of the paper where they differ from it (for example, $N$ is the number
of beads here, and $q_k$ names a qubit), so some symbols have two meanings.
Read each one with its subscript and its context. The clashes are:

- $D$ is the lattice dimension (2 or 3), as in $DN$ and $2D$. The paper also
  uses $D_{ij}$ for the squared distance between beads $i$ and $j$ (Eq. C9). A
  subscript pair always marks the squared distance.
- A bare $x$ is a bit or a bitstring, with bit index $k$, as in $x_k$. The paper
  also uses $x_i$ for the $x$ coordinate of bead $i$ (Eq. C7). Bead indices mark
  coordinates.
- $\alpha_{ij}$ is the slack integer of a bead pair (Eq. C15). The paper also
  uses $\alpha$ without subscripts for a rotation angle (App. B, Eq. B1).
- $c_i$ is the number of conformations of bead $i$. In Eq. C25 the paper writes
  $DN - c_1$, where $c_1$ is a constant (8 for the cubic lattice). It is not the
  cardinality of bead 1.
- $M$ is the number of qubits. The paper also uses $M$ for the Hamming weight of
  a unary bitstring (Sec. III A 1). These notes never use $M$ for that weight.
- $u$ is a size parameter from Table IV (slack-register sizes) and also a
  summation index in Eq. C14. Likewise $n$ is the bit count of a block, and it
  is also a summation index in Eq. C14.
- $k$ is a bit, bead, or summation index. In "$k$-local" it is the locality
  bound. The imaginary unit is upright $\mathrm{i}$, and the index $i$ is italic.

## 1. Common framework

<a id="sec-1"></a>
Chain. A protein is a sequence of $N$ *beads* (amino acids) $a_1,\dots,a_N$. A
bead is one unit of the coarse-grained chain. In the hydrophobic-polar (HP)
*model* each bead is hydrophobic (H) or polar (P).

Cardinality vector (Eq. 1). Each bead $a_i$ picks one *conformation* $r_i$ from
a finite set $R_i$ with $c_i = |R_i|$ elements. The conformation is the choice
that the encoding records for that bead. The *cardinality vector* lists the sizes
of these sets. The paper describes every model by

$$\mathbf{C} = (c_1, c_2, \dots, c_N).$$

The meaning of "conformation" changes from model to model. It is one of three
things:

- a lattice site (coordinate-based model)
- a step direction from one bead to the next, called a *turn* (turn-based model)
- a side-chain *rotamer* (side-chain model), which is one of a finite set of
  preferred spatial arrangements of an amino-acid side chain

Bitstring. Each integer $r_i$ is written in some binary code. The codes are
concatenated: $x = r_1 r_2 \cdots r_N = x_1 x_2 \cdots x_M$ with $x_k \in
\{0,1\}$ (Sec. III). Here $M$ is the total number of bits, which equals the
number of qubits. The encoding (unary, binary, or block-unary binary
(BU-binary), all defined in Section 2 below) sets $M$.

Bit to qubit (Sec. III, before Eq. 7). Each bit becomes one qubit through

$$x_k \;\to\; \frac{I-Z_k}{2},$$

where $Z_k$ is the Pauli-$Z$ operator on qubit $k$ (the paper writes $\sigma^z_k$)
and $I$ is the identity. Thus $x_k = 0 \leftrightarrow |0\rangle$ ($Z = +1$) and
$x_k = 1 \leftrightarrow |1\rangle$ ($Z = -1$). Any polynomial cost in the bits then becomes an
*Ising Hamiltonian*, which is a sum of products of Pauli-$Z$ operators:

$$H_\text{cost} = \sum h_iZ_i + \sum J_{ij}Z_iZ_j + \sum
J_{ijk}Z_iZ_jZ_k + \cdots \quad\text{(Eq. 7)},$$

where $h_i$, $J_{ij}$, and $J_{ijk}$ are real coefficients. The Hamiltonian is
*$k$-local* when no term acts on more than $k$ qubits. The *locality* of a
Hamiltonian is the smallest such $k$. A product of $m$ bits gives Pauli-$Z$
strings on up to $m$ qubits. This is why dense encodings produce high-order
terms.

Feasible set (Sec. IV C). Let $S$ be the set of all $2^M$ bitstrings. The
*feasible set* $F \subseteq S$ holds the bitstrings that pick exactly one valid
conformation per bead and violate no physical constraint. Every bitstring
outside $F$ has to be penalized in the cost or excluded by the circuit.

> Qiskit note: Qiskit prints count keys with qubit 0 as the rightmost
> character. The paper writes bitstrings left to right in index order. Reverse
> the string when decoding.

## 2. Integer-to-qubit encodings (Sec. III A, Tables I–III)

<a id="sec-2"></a>
Every encoding below takes one integer $r \in \{0,\dots,c-1\}$, the conformation
index for one bead. Here $c$ is the number of conformations of that bead.

### 2.1 Unary (one-hot, "sparse")

<a id="sec-2-1"></a>
- The *unary* code uses $c$ bits. Bit number $r$ is 1 and all the others are 0,
  so the code is *one-hot*. Table I (example codes for $c=5$) writes position 0
  on the left: $0 \to 10000$, $1 \to 01000$, …, $4 \to 00001$.
- Qubits: $\sum_i c_i$ (Table II, qubit counts and locality per encoding).
- Validity: each block of $c_i$ bits must have Hamming weight exactly 1. The
  *Hamming weight* of a bitstring is its number of 1 bits. The bitstring as a
  whole has Hamming weight $N$, one per bead.
- Feasible fraction (one-hot condition only): $|F|/|S| = \prod_i c_i/2^{c_i}$
  (Table III, feasible fraction per encoding). If every bead has $c_i = 2$,
  this is $(2/2^2)^N = 2^{-N}$, where $N$ is the number of beads.
- Locality: 2. Only one- and two-body terms appear. One-body terms: $\sum_i
  c_i$. Two-body terms: $\binom{\sum_i c_i}{2}$ (Table II, Sec. IV B).

### 2.2 Binary ("dense")

<a id="sec-2-2"></a>
- The *binary* code uses $n_i = \lceil \log_2 c_i \rceil$ bits. They hold the
  ordinary base-2 value of $r$, with the most significant bit on the left: $0
  \to 000$, $3 \to 011$, $4 \to 100$ (Table I).
- Qubits: $\sum_i \lceil \log_2 c_i \rceil$ (Table II).
- Validity: codes with value $\ge c_i$ are invalid. Hamming weight cannot detect
  them (Sec. III A 2). When $c_i$ is a power of two, every code is valid.
- Feasible fraction: $\prod_i c_i / 2^{\lceil\log_2 c_i\rceil}$ (Table III).
  The worst case is $c_i = 2^l + 1$, where $l$ is a positive integer.
- Locality: $\lceil\log_2 \max(c_i)\rceil + \lceil\log_2 \max_2(c_i)\rceil$,
  where $\max_2$ is the second-largest $c_i$ (Table II). A two-bead interaction
  couples all bits of both beads.

### 2.3 Block-unary binary (BU-binary)

<a id="sec-2-3"></a>
- The *BU-binary* code splits each bead into blocks of a fixed size. Choose a
  block size $g$ (the paper uses $g = 3$ throughout). Each bead gets $\lceil
  c_i/g \rceil$ blocks. Each block has $n = \lceil\log_2(g+1)\rceil$ bits.
- The all-zero block means "inactive." Exactly one block per bead is active. Its
  nonzero binary value (1 to $g$) picks one of $g$ conformations inside that
  block.
- Mapping in Table I ($g=3$, $n=2$, blocks written right to left): $0
  \to 00\,01$, $1 \to 00\,10$, $2 \to 00\,11$, $3 \to 01\,00$, $4 \to 10\,00$.
  In general, block $b = \lfloor r/g \rfloor$ (counted from the right) holds the
  value $(r \bmod g) + 1$ and every other block is 00.
- Qubits: $\sum_i \lceil c_i/g\rceil\,\lceil\log_2(g+1)\rceil$ (Table II).
- Validity: exactly one nonzero block per bead. The value of that block must map
  to $r < c_i$.
- Feasible fraction: $\prod_i c_i / 2^{2\lceil c_i/g\rceil}$ as printed in Table
  III. This is the $g=3$ case of $\prod_i c_i/2^{n\lceil c_i/g\rceil}$.
- Locality in the paper: $2\lceil\log_2(g+1)\rceil$ (Table II), set by $g$ and
  not by $c_i$. This would let you match $g$ to the largest native multiqubit
  gate. The choice $g = 1$ recovers unary. The limit $g \to \max(c_i)$
  approaches binary.
- Implementation limit: the paper's $g$-local result needs a construction that
  builds each indicator from the active block alone. The code in
  `03-Applications/scripts/folding` does not do this. It builds each bead's
  terms over all of the bead's bits, so the largest term grows with the grid.
  Take an 8-bead chain on a 3x3 grid ($c_i$ alternates 5 and 4). Binary needs
  20 qubits and its largest term acts on 6 qubits. BU with $g=3$ needs 32
  qubits and its largest term acts on 8 qubits. The 2x3 grid ($c_i = 3$) hides
  this, because there BU and binary use the same number of qubits and give the
  same largest term. The code words differ: binary stores $r$ (`00`, `01`,
  `10`), and BU stores $r+1$ (`01`, `10`, `11`), because `00` marks a block that
  is off.

### Worked example: $c = 5$ (Table I)

| $r$ | Unary (5 qubits) | Binary (3 qubits) | BU-binary, $g=3$ (4 qubits) |
|---|---|---|---|
| 0 | 10000 | 000 | 00 01 |
| 1 | 01000 | 001 | 00 10 |
| 2 | 00100 | 010 | 00 11 |
| 3 | 00010 | 011 | 01 00 |
| 4 | 00001 | 100 | 10 00 |
| valid codes | 5 of 32 | 5 of 8 | 5 of 16 |

For unary, the invalid codes are any weight other than 1 (for example 11000 or
00000). For binary, they are 101, 110, and 111. For BU-binary there are 11
invalid codes:

- 00 00 (no active block)
- the 9 strings with both blocks active (for example 01 01)
- 11 00, which would mean $r = 5 \ge c$

## 3. Lattice models

<a id="sec-3"></a>
The paper studies square (2D) and simple cubic (3D) lattices. It also compares
against the tetrahedral-lattice turn model of Robert et al. (Ref. 13). The
introduction of the paper notes that early coordinate encodings (Ref. 32) need at
least $DN\log_2 N$ qubits, where $D$ is the lattice dimension.

### 3.1 Coordinate-based HP lattice model (Sec. II A 1, Eqs. 2–3, Ref. 41)

<a id="sec-3-1"></a>
Idea. Each bead's conformation is the lattice site it occupies.

Lattice. The lattice is an $L_1 \times L_2$ rectangular grid (or an $L_1\times
L_2\times L_3$ cubic grid). Here $L_1$, $L_2$, and $L_3$ are the side lengths in
sites. The resource study scans every grid with $N \le L_1L_2 \le 1.5N$ sites
(or $L_1L_2L_3$ in 3D) (Sec. IV).

Checkerboard symmetry. Color sites even or odd by the parity of $x+y(+z)$, where
$x$, $y$, and $z$ are the site coordinates. Consecutive beads must sit on
opposite colors, so bead $i$ is allowed only on sites of its own parity. This
halves the choices:

$$
\mathbf{C}^\text{coord}_\text{square} = \left(\left\lceil
\tfrac{L_1L_2}{2}\right\rceil, \left\lfloor \tfrac{L_1L_2}{2}\right\rfloor,
\left\lceil \tfrac{L_1L_2}{2}\right\rceil, \dots\right) \quad\text{(Eq. 2)}
$$

$$
\mathbf{C}^\text{coord}_\text{cubic} = \left(\left\lceil
\tfrac{L_1L_2L_3}{2}\right\rceil, \left\lfloor
\tfrac{L_1L_2L_3}{2}\right\rfloor, \dots\right) \quad\text{(Eq. 3)}
$$

The first bead uses the ceiling, which is the larger (even) sublattice when the
site count is odd. After that the entries alternate. The course code always puts
the first bead on the even sublattice. With an even site count the two
sublattices are mirror images, so no fold is lost. With an odd site count, folds
that start on an odd site cannot be encoded, and for some sequences the best fold
is one of them (for example `HPHPPHHP` on $3\times3$: energy $-2$ on the full
grid, $-1$ from an even start).

Bitstring to conformation. Index the sites of each parity class $0,1,2,\dots$ in
some fixed order, for example row-major. The code of bead $i$ (unary, binary, or
BU-binary) gives an index $r_i$ into its parity list, and that index is its
site. Unary is the "one qubit per (bead, site)" formulation. Here qubit $(i,s) =
1$ means that bead $i$ is on site $s$.

Qubits. Apply Table II (qubit counts per encoding) to $\mathbf{C}$:
- Unary: $\sum_i c_i \approx N\cdot L_1L_2/2$, which is about $N^2$ because the
  site count grows with $N$ (Sec. IV A).
- Binary: $\sum_i \lceil\log_2 c_i\rceil$, about $N\log N$ (the text writes
  $ND\log N$).
- BU-binary: $\sum_i \lceil c_i/g\rceil\lceil\log_2(g+1)\rceil$.

Constraints the encoding needs (Sec. II A 1). No auxiliary qubits are needed.
Three penalty terms remove nonphysical bitstrings:
1. One site per bead. This is the one-hot condition in unary. Binary needs it
   only when $c_i$ is not a power of two.
2. Self-avoidance. *Self-avoidance* means that no two beads occupy the same
   site. Only beads of the same parity can collide.
3. Chain connectivity. Beads $i$ and $i+1$ must be on neighboring sites.

The contact energy is evaluated only between adjacent even and odd sites.

Worked example: $N=4$ on a $2\times2$ square grid. The even sites (row-major)
are $[(0,0),(1,1)]$ and the odd sites are $[(0,1),(1,0)]$. Then $\mathbf{C} =
(2,2,2,2)$.
- Binary uses 1 qubit per bead, 4 qubits total. The bitstring 0110 decodes to
  bead 0 at $(0,0)$, bead 1 at $(1,0)$, bead 2 at $(1,1)$, and bead 3 at
  $(0,1)$. This is a valid U-shaped fold. The bitstring 0100 places beads 0 and 2
  both at $(0,0)$, which violates self-avoidance.
- Unary uses 2 qubits per bead, 8 total. The same fold is $10\;01\;01\;10$.
- BU-binary with $g=3$ uses one 2-bit block per bead, 8 total. Each bead is $01$
  for $r=0$ and $10$ for $r=1$, so the fold is $01\;10\;10\;01$.
- Brute force finds exactly 4 valid folds ($0011, 0110, 1001, 1100$). That is 4
  of 16 binary strings and 4 of 256 unary strings.
- Table III (feasible fraction per encoding) predicts a feasible fraction of 1
  for binary and 1/16 for unary. The difference shows that Table III counts only
  the one-conformation-per-bead condition. For lattice models it is therefore an
  upper bound (the paper calls it approximate, Sec. IV C).

### 3.2 Turn-based HP lattice model (Sec. II A 2, Eqs. 4–5, App. C)

<a id="sec-3-2"></a>
Idea. The conformation is the sequence of turns from each bead to the next. Bead
0 sits at the origin. The position of bead $i$ is the sum of the earlier turns.

Cardinality. The number of choices equals the lattice *coordination number*,
which is the number of nearest neighbors of one lattice site:

$$
\mathbf{C}^\text{turn}_\text{square} = (4,\dots,4)\ \ \text{(Eq. 4)}, \qquad
\mathbf{C}^\text{turn}_\text{cubic} = (6,\dots,6)\ \ \text{(Eq. 5)}.
$$

The tetrahedral lattice (Ref. 13) also has 4 choices per turn.

Turn qubits per step. Unary uses $2D$ (4 on square, 6 on cubic, one per
direction $\pm x, \pm y, \pm z$). Binary uses $\lceil\log_2 2D\rceil$ (2 on
square, 3 on cubic). BU-binary uses $\lceil 2D/g\rceil\lceil\log_2(g+1)\rceil$
by the general rule.

Binary indexing on the cubic lattice (App. C, Eqs. C1, C2, C7). The appendix
follows Babej et al. (Ref. 36). It numbers beads $0,\dots,N-1$ and turns
$j = 0,\dots,N-2$, where turn $j$ goes from bead $j$ to bead $j+1$.

- Symmetry fixing.
  - Turn 0 is fixed to $+x$, so bead 1 is at $(1,0,0)$. This costs no qubits.
  - Turn 1 uses a single qubit $q_0$. The value $q_0 = 1$ means $+x$ and $q_0 =
    0$ means $+y$. Rotations make every other perpendicular choice equivalent to
    $+y$. The choice $-x$ would be a *backturn*, which is a turn that reverses the
    previous turn. This follows from $x_i = 1 + q_0 + \dots$ in Eq. C7 and the
    first two terms of $H_\text{back}$ in Eq. C6.
- Turns $j = 2,\dots,N-2$ use three qubits each, $(q_{3j-5}, q_{3j-4},
  q_{3j-3})$. The paper gives only the $\pm x$ indicator functions. The function
  $d^j_{+x}$ (or $d^j_{-x}$) equals 1 when turn $j$ points along $+x$ (or $-x$)
  and 0 otherwise.

$$
d^j_{+x} = (1-q_{3j-4})\,q_{3j-5}\,q_{3j-3} \quad\text{(C1)} \;\Rightarrow\;
(q_{3j-5},q_{3j-4},q_{3j-3}) = (1,0,1)
$$
$$
d^j_{-x} = (1-q_{3j-3})\,q_{3j-5}\,q_{3j-4} \quad\text{(C2)} \;\Rightarrow\;
(q_{3j-5},q_{3j-4},q_{3j-3}) = (1,1,0)
$$

- The $\pm y$ and $\pm z$ codes come from Ref. 36. To implement, assign four of
  the six remaining 3-bit codes to $\pm y, \pm z$. The last two codes then mean
  no direction, so they are invalid and must be penalized. The paper does not
  write that penalty out.
- Conformation qubits. There are $1 + 3(N-3) = 3N-8$ of them, numbered
  $q_0,\dots,q_{3N-9}$. For $D = 3$ this equals $DN-8$. It matches the slack
  pointer offset $DN-8$ in Eq. C14 and the general form "$DN - c_1$" in Eq. C25.
  The paper gives no explicit 2D indexing. The direct analog (turn 0 fixed, 1
  qubit for turn 1, then 2 qubits per turn) would use $2N-5$. That figure is our
  derivation, not the paper's.
- Decoding positions (Eq. C7). Here $x_0 = 0$ and $x_1 = 1$. For $i \ge 2$,
  $$
  x_i = 1 + q_0 + \sum_{j=2}^{i-1}\left(d^j_{+x} - d^j_{-x}\right), \qquad
  d^j_{+x}-d^j_{-x} = q_{3j-3}q_{3j-5} - q_{3j-4}q_{3j-5}\ \text{(C8)}.
  $$
  The paper says $y_i$ and $z_i$ follow the same pattern. By the same logic
  $y_i = (1-q_0) + \sum_{j\ge2}(d^j_{+y}-d^j_{-y})$ and $z_i =
  \sum_{j\ge 2}(d^j_{+z}-d^j_{-z})$.

Constraints the encoding needs. Here the encoding forces extra qubits.

1. No backturns, $H_\text{back}$ (Eq. C6). Penalize turn $j$ followed by its
   opposite at turn $j+1$: $d^j_{+x}d^{j+1}_{-x} + d^j_{-x}d^{j+1}_{+x} + (\pm
   y) + (\pm z)$ for $j = 2,\dots,N-3$. Add two boundary terms that combine
   $q_0$ with turn 2. The paper writes these with $\vee$, but they must be read
   as products, for example $q_0\,d^2_{-x}$. This term needs no extra qubits.
2. No overlap (Eqs. C9–C16). The squared distance is $D_{ij} = (x_i-x_j)^2 +
   (y_i-y_j)^2 + (z_i-z_j)^2$ (C9). Bounds are $0\le D_{ij}\le (i-j)^2$ (C10).
   The constraint is $D_{ij}\ge 1$ (C11–C12).
   - Only pairs with $j \ge i+4$ and $j - i$ even are checked. Lattice parity
     means only same-parity beads can collide. The case $j = i+2$ is already
     covered by $H_\text{back}$. The factor $(|1+i-j| \bmod 2)$ selects these
     pairs.
   - The inequality becomes an equality with a *slack integer* $\alpha_{ij}$. A
     slack integer is a nonnegative integer that absorbs the gap between the two
     sides of an inequality. Here it is stored on $\mu_{ij}$ auxiliary qubits:
     $$
     \alpha_{ij} = \sum_{k=0}^{\mu_{ij}-1} q_{p_{ij}+k}\,2^{\mu_{ij}-1-k}\
     \text{(C15)}, \qquad H_\text{overlap} =
     \lambda\sum_{i=0}^{N-5}\sum_{j=i+4}^{N-1}(|1+j-i|\bmod 2)\,(2^{\mu_{ij}} -
     D_{ij} - \alpha_{ij})^2\ \text{(C16)}.
     $$
     Here $\lambda$ is the penalty weight. Because $0\le\alpha_{ij}\le
     2^{\mu_{ij}}-1$, the penalty vanishes only when $D_{ij} =
     2^{\mu_{ij}}-\alpha_{ij} \ge 1$.
   - The qubits per pair are $\mu_{ij} = \lceil 2u\rceil$, with $u$ from Table IV
     (slack-register size parameter per encoding). For unary $u = j-i$. For
     binary $u = \log_2(j-i)$, so $\mu_{ij} = \lceil 2\log_2(j-i)\rceil$. This is
     enough to hold values up to $(j-i)^2$. For BU-binary $u = \lceil
     (j-i)/g\rceil\lceil\log_2(g+1)\rceil$.
   - Totals and layout, where $p_{ij}$ is the index of the first qubit of the
     slack register for pair $(i,j)$:
     $$
     M^\text{dist}_\text{aux} =
     \sum_{i=0}^{N-5}\sum_{j=i+4}^{N-1}
     \left\lceil 2u\,(|1+i-j|\bmod 2)\right\rceil
     \ \text{(C13)},\qquad p_{ij} = (DN-8) +
     \sum_{u=0}^{i}\sum_{n=u+4}^{N-1}\mu_{un} - \sum_{m=j}^{N-1}\mu_{im}\
     \text{(C14)}.
     $$
     The slack registers follow the conformation qubits in lexicographic order
     of $(i,j)$. Set $\mu_{ij}=0$ for odd-separation pairs.
3. Contacts, $H_\text{pair}$ (Eqs. C19–C21). One auxiliary qubit $\omega_{jk}$
   marks each pair that can touch, with $\omega_{jk} = 1$ iff $D_{jk} = 1$
   (C19). Candidate pairs have $k \ge j+3$ and $k - j$ odd:
   $$
   M^\text{pair}_\text{aux} = \sum_{j=0}^{N-4}\sum_{k=j+3}^{N-1}(|j-k|\bmod 2)\
   \text{(C20)}, \qquad H_\text{pair} = \sum
   (|j-k|\bmod 2)\,\omega_{jk}P_{jk}(2-D_{jk})\ \text{(C21)}.
   $$
   Here $P_{jk}$ is the pair-dependent factor of the paper in Eq. C21. The paper
   does not say where the $\omega$ qubits go. Placing them after the slack
   registers is a natural choice.

Total qubits (Eq. C24). $M_\text{total} = M_\text{conf} + M^\text{dist}_\text{aux}
+ M^\text{pair}_\text{aux}$, where $M_\text{conf}$ is the number of conformation
qubits. Explicitly:

- Binary (C25): $(DN - c_1) +
  \sum_{i=0}^{N-5}\sum_{j=i+4}^{N-1}\lceil 2\log_2(j-i)\rceil(|1+j-i| \bmod 2) +
  \sum_{j=0}^{N-4}\sum_{k=j+3}^{N-1}(|j-k|\bmod 2)$. Asymptotically
  $\tfrac12N^2\log_2N - (\tfrac14 - \tfrac{3}{4\ln2})N^2 + O(N)$ (C26).
- Unary (C27): $2DN + \sum\sum\lceil 2(j-i)\rceil(|1+j-i| \bmod 2) +
  \sum\sum(|j-k|\bmod 2)$. Asymptotically $\tfrac16N^3 + \tfrac14N^2 + O(N)$
  (C28).
- BU-binary (C29): $\lceil\log_2(g+1)\rceil\lceil ND/g\rceil + \sum\sum 2\lceil
  (j-i)/g\rceil\lceil\log_2(g+1)\rceil(|1+j-i|\bmod 2) +
  \sum\sum(|j-k|\bmod 2)$. Asymptotically $\frac{\log_2(1+g)}{6g}N^3 +
  \frac{\log_2(1+g)}{4g}N^2 + O(N)$ (C30).

The auxiliary qubits dominate. Turn-based models therefore scale quadratically or
worse in $N$, even though the turn qubits alone grow linearly (Sec. IV A, Sec.
V).

Worked example: $N = 5$ on the cubic lattice, binary.
- Conformation qubits: $3N-8 = 7$ ($q_0$ for turn 1, $q_1q_2q_3$ for turn 2,
  $q_4q_5q_6$ for turn 3).
- The bitstring $q_0\dots q_6 = 0\;110\;110$ decodes as turn 0 $=+x$, turn 1
  $=+y$, turn 2 $=-x$, turn 3 $=-x$. Bead positions are $(0,0,0), (1,0,0),
  (1,1,0), (0,1,0), (-1,1,0)$. Eq. C7 check: $x_4 = 1 + 0 - 1 - 1 = -1$.
- Changing turn 3 to $+x$ ($q_4q_5q_6 = 101$) gives a backturn onto bead 2,
  which $H_\text{back}$ penalizes.
- Overlap slack: the only checked pair is $(0,4)$, with $\mu_{04} =
  \lceil 2\log_2 4\rceil = 4$ qubits at $p_{04} = 7$, that is, $q_7\dots q_{10}$.
  For the fold above $D_{04} = 2$, so $\alpha_{04} = 16 - 2 = 14 = 1110_2$.
- Contact qubits: pairs $(0,3)$ and $(1,4)$ get $\omega_{03}, \omega_{14}$ at
  $q_{11}, q_{12}$. In the fold above $D_{03} = 1$, so $\omega_{03}=1$. Also
  $D_{14}=5$, so $\omega_{14}=0$.
- Total is 13 qubits, matching C24 and C25 with $c_1 = 8$. The unary count by C27
  is $30 + 8 + 2 = 40$.
- In unary, each turn would be a 6-bit one-hot word, for example $-x \to 010000$
  with order $(+x,-x,+y,-y,+z,-z)$.
- The 3-bit codes in this example (for instance $+x = 101$, $-x = 110$) are the
  paper's App. C codes. The shipped `decode_turn` in `scripts/folding/encoding.py` does
  not use them. It numbers the directions in the order $(+x,-x,+y,-y,+z,-z)$ and writes the
  index in plain binary (Table I order), so $-x = 001$, and `110` (index 6) is an invalid
  code there.

Variants named in Sec. II A 2.
- *Turn ancilla encoding* is the one above. It stores distance and interaction
  information in auxiliary qubits, and its qubit count grows quadratically.
- *Turn circuit encoding* (Refs. 12, 35) tracks the same information with
  multiqubit terms built from nonunitary half adders and XNOR gates. Its qubit
  count is linear, but half adders may add ancillas. The paper does not analyze
  it.
- *Tetrahedral turn model* (Ref. 13) has 4 directions per turn. For $N = 15$ it
  needs 76 qubits (unary) or 53 (binary).

Open question OQ1 (qubit-count mismatch for the turn model, Sec. IV A versus
Eqs. C25 and C27).

<a id="oq1"></a>

| ID | Descriptor | Status | Next action |
|---|---|---|---|
| OQ1 | Qubit-count mismatch: paper-reported 404/226 versus printed C25 and C27 | open | recompute with code |

- Reported numbers. The paper reports 404/226 for the square turn model. It
  reports 135/52.5 on average for the coordinate model at coordination number 4
  (Sec. IV A).
- Mismatch. Plugging into the printed C25 and C27 does not exactly reproduce
  404/226. For binary we get about 279 minus $c_1$.
- Interim guidance. Treat the formulas as the definition. Check counts with your
  own code.

## 4. Side-chain conformation model (Sec. II B, Eq. 6)

<a id="sec-4"></a>
This model is off-lattice but uses the same encodings, so it is included for
completeness. The backbone is fixed, and residue $i$ picks one of $c_i$
rotamers. The energy is pairwise, $E(\mathbf r) =
\sum_{i=2}^{N}\sum_{j<i}E_{ij}(r_i,r_j)$ (Eq. 6). Here $\mathbf r$ is the vector
of chosen rotamers $(r_1,\dots,r_N)$ and $E_{ij}$ is the pair energy of
residues $i$ and $j$.

The only constraint is one rotamer per residue. Table II (qubit counts and
locality per encoding) and Table III (feasible fraction per encoding) are
therefore exact for this model. There are no geometry penalties and no auxiliary
qubits. The study draws $c_i$ from the uniform distribution $\mathcal U(2,100)$
(and $\mathcal U(2,20)$ for the small-$N$ insets).

## 5. Ansatz and circuit structure assumed (Sec. III B, Sec. IV, App. B)

<a id="sec-5"></a>
- What the paper builds. An *ansatz* is a parametrized circuit that a
  variational algorithm tunes. The paper builds one cost layer of the QAOA
  ansatz, $\mathrm{e}^{-\mathrm{i}\gamma H_\text{cost}}$, with a real parameter
  $\gamma$. All resource numbers count a single cost layer, which is a lower
  bound. The paper does not determine how many layers are needed or whether the
  algorithm succeeds (Sec. I).
- Gate compilation (App. B, Eq. B1, Fig. 10). Each $m$-body term
  $\exp[-\mathrm{i}\tfrac{\alpha}{2}Z_i\cdots Z_\ell]$ becomes a
  ladder of CX gates, where $\alpha$ is a rotation angle and $\ell$ is the last
  qubit index of the term. A *CX* gate (controlled NOT, also called CNOT) is a two-qubit gate
  that flips the target qubit when the control qubit is 1. The ladder computes the
  parity onto one qubit. Then an $R_z(\alpha)$ gate (a rotation about the $z$
  axis by the angle $\alpha$) acts, followed by the reverse ladder. That costs
  $2(m-1)$ CX gates. One-body terms are single $R_z$ gates. The study assumes
  all-to-all connectivity. Naive routing on limited connectivity can add $O(n^3)$
  depth, where $n$ is the size parameter of Sec. III B. Swap networks reduce that
  to linear overhead (Sec. III B).
- What the paper does not specify. It gives no initial state and no
  hardware-efficient layers. It also gives no *mixer*, which is the QAOA layer
  that moves amplitude between bitstrings. It cites QAOA (Ref. 9) and the
  quantum alternating operator ansatz (Ref. 37). Ref. 12 used the latter to
  enforce hard constraints when folding a 4-bead chain. Implementation choices
  beyond the paper:
  - With the standard $|+\rangle^{\otimes M}$ start and $X$ mixer, every
    bitstring is reachable. All constraints must then be penalty terms. Here $X$
    is the Pauli-$X$ operator.
  - For unary codes, a Hamming-weight-preserving (XY) mixer started from a valid
    one-hot state stays inside the one-hot subspace. That makes the
    one-site-per-bead penalty of Sec. 3.1 unnecessary. This is the
    alternating operator ansatz idea of Ref. 37 and is not analyzed in this
    paper. The course code keeps the one-hot penalty in the cost anyway. It
    is zero on every state that the circuit reaches, so it changes no energy
    that QAOA sees, but its terms still count in the unary term count and
    still cost gates in the cost layer.
- Encoding versus hardware (Sec. V).
  - Binary has the fewest qubits and the smallest infeasible set but the highest
    locality. It suits hardware with native multiqubit gates, such as trapped
    ions.
  - Unary has the most qubits but only 2-local terms (in the coordinate and
    side-chain models). It suits hardware limited to two-qubit gates, such as
    superconducting qubits.
  - BU-binary sits between the two in qubit count, tuned by $g$. The paper
    also gives it $g$-local terms. The code here does not reach that (see
    [§2.3](#sec-2-3)).

## 6. Comparison

<a id="sec-6"></a>
| Encoding | Qubits per bead | Locality (coord./side-chain) | Feasible fraction (Table III) | Invalid strings |
|---|---|---|---|---|
| Unary | $c_i$ | 2 | $\prod c_i/2^{c_i}$ | weight $\ne 1$ per block |
| Binary | $\lceil\log_2 c_i\rceil$ | $\lceil\log_2 c_{\max}\rceil+\lceil\log_2 c_{\max,2}\rceil$ | $\prod c_i/2^{\lceil\log_2 c_i\rceil}$ | codes $\ge c_i$ |
| BU-binary | $\lceil c_i/g\rceil\lceil\log_2(g+1)\rceil$ | $2\lceil\log_2(g+1)\rceil$ | $\prod c_i/2^{2\lceil c_i/g\rceil}$ ($g=3$) | not exactly one active block, or value $\ge c_i$ |

| Model | $c_i$ | Conformation qubits | Auxiliary qubits | Geometric constraints |
|---|---|---|---|---|
| Coordinate, square | $\lceil L_1L_2/2\rceil$, $\lfloor L_1L_2/2\rfloor$ alternating | Table II on $\mathbf C$ (unary about $N^2$, binary about $N\log N$) | none | one site per bead, self-avoidance, connectivity |
| Coordinate, cubic | same with $L_1L_2L_3$ | same | none | same |
| Turn, square | 4 | unary $4N$, binary about $2N$ | $M^\text{dist}_\text{aux}+M^\text{pair}_\text{aux}$ | no backturn, overlap (slack), contact flags |
| Turn, cubic | 6 | unary $6N$, binary $3N-8$ | same | same |
| Side-chain | rotamers, $c_i$ | Table II | none | one rotamer per residue |

The locality in the BU-binary row is the paper's result. The code in this repo
does not reach it, as the worked contrast in [§2.3](#sec-2-3) shows.

## 7. Implementation checklist

<a id="sec-7"></a>
1. Build $\mathbf C$ for the model. Then write a per-bead `encode(r, c)` and
   `decode(bits, c)` for each encoding, following the bit orders of Table I
   (example codes for $c=5$). Return `None` for invalid codes.
2. Lay out qubits bead by bead in a fixed order. For the turn model, place
   conformation qubits first. Then place slack registers in $(i,j)$ order (Eq.
   C14), and then contact flags.
3. Write the classical decoder from bitstring to coordinates, plus validity
   checks (one-hot, range, self-avoidance, connectivity, no backturn). Use them
   to classify sampled bitstrings.
4. Build costs as polynomials in bits. Substitute $x = (I-Z)/2$, where $Z$ is the
   Pauli-$Z$ operator, and collect Pauli-$Z$ strings (for example as a Qiskit
   `SparsePauliOp`).
5. Use `PauliEvolutionGate` or explicit CX ladders for
   $\mathrm{e}^{-\mathrm{i}\gamma H}$, where $H$ is the Hamiltonian. Confirm that
   the CX count is $2(m-1)$ per $m$-body term.
6. Reverse Qiskit count keys before decoding.

## Glossary of terms

| Term | Definition | First use |
|---|---|---|
| ansatz | A parametrized circuit that a variational algorithm tunes. | [§5](#sec-5) |
| backturn | A turn that reverses the previous turn. It is not allowed. | [§3.2](#sec-3-2) |
| bead | One unit (amino acid) of the coarse-grained protein chain. | [§1](#sec-1) |
| BU-binary | Block-unary binary encoding. Each bead has blocks of $g$ conformations. Exactly one block is active, and its nonzero binary value picks a conformation. | [§1](#sec-1), defined in [§2.3](#sec-2-3) |
| cardinality vector | The vector $\mathbf C$ of set sizes $c_i$, one per bead. | [§1](#sec-1) |
| conformation | The choice that the encoding records for one bead: a lattice site, a turn, or a rotamer. | [§1](#sec-1) |
| coordination number | The number of nearest neighbors of one lattice site. It is 4 on the square lattice and 6 on the cubic lattice. | [§3.2](#sec-3-2) |
| CX | Controlled NOT: a two-qubit gate that flips the target qubit when the control qubit is 1. Also called CNOT. | [§5](#sec-5) |
| feasible set | The set $F$ of bitstrings that pick exactly one valid conformation per bead and violate no physical constraint. | [§1](#sec-1) |
| Hamming weight | The number of 1 bits in a bitstring. | [§2.1](#sec-2-1) |
| HP model | Hydrophobic-polar model. Each bead is hydrophobic (H) or polar (P). | [§1](#sec-1) |
| Ising Hamiltonian | A Hamiltonian that is a sum of products of Pauli-$Z$ operators. | [§1](#sec-1) |
| $k$-local | Describes a Hamiltonian in which no term acts on more than $k$ qubits. | [§1](#sec-1) |
| locality | The smallest $k$ for which a Hamiltonian is $k$-local. | [§1](#sec-1) |
| mixer | The QAOA layer that moves amplitude between bitstrings. | [§5](#sec-5) |
| one-hot | A unary code in which exactly one bit is 1. | [§2.1](#sec-2-1) |
| open | Status of a record whose answer is not yet known. | [§3.2](#oq1) |
| QAOA | Quantum Approximate Optimization Algorithm: a variational algorithm that alternates a cost layer with a mixing layer. | [Audience](#audience) |
| rotamer | One of a finite set of preferred spatial arrangements of an amino-acid side chain. | [§1](#sec-1) |
| self-avoidance | The condition that no two beads occupy the same site. | [§3.1](#sec-3-1) |
| slack integer | A nonnegative integer that absorbs the gap between the two sides of an inequality, so that the inequality becomes an equality. | [§3.2](#sec-3-2) |
| turn | The step direction from one bead to the next. | [§1](#sec-1) |

## Glossary of symbols

| Symbol | Meaning | Units | First use |
|---|---|---|---|
| $a_i$ | Bead $i$ of the chain, $i = 1,\dots,N$ | n/a | [§1](#sec-1) |
| $b$ | Block index in a BU-binary code, counted from the right | 1 | [§2.3](#sec-2-3) |
| $c$ | Number of conformations of one bead | 1 | [§2](#sec-2) |
| $c_i$ | Number of conformations of bead $i$, $c_i = \lvert R_i\rvert$ | 1 | [§1](#sec-1) |
| $c_1$ | Constant in Eq. C25 (8 for the cubic lattice). Not the cardinality of bead 1 | 1 | [Conventions](#symbol-conventions) |
| $\mathbf C$ | Cardinality vector $(c_1,\dots,c_N)$ | n/a | [§1](#sec-1) |
| $d^j_{\pm x}$ | Indicator that turn $j$ points along $\pm x$. The same form holds for $\pm y$ and $\pm z$ | 1 | [§3.2](#sec-3-2) |
| $D$ | Lattice dimension (2 or 3) | 1 | [Conventions](#symbol-conventions) |
| $D_{ij}$ | Squared distance between beads $i$ and $j$ | lattice spacing squared | [§3.2](#sec-3-2) |
| $E$, $E_{ij}$ | Total energy and pair energy of residues $i$ and $j$ in the side-chain model | energy (model units) | [§4](#sec-4) |
| $F$ | Feasible set of bitstrings | n/a | [§1](#sec-1) |
| $g$ | Block size of the BU-binary code (3 in the paper) | 1 | [§2.3](#sec-2-3) |
| $h_i$, $J_{ij}$, $J_{ijk}$ | Real coefficients of the one-, two-, and three-body terms of $H_\text{cost}$ | energy (model units) | [§1](#sec-1) |
| $H$ | Generic Hamiltonian in $\mathrm{e}^{-\mathrm{i}\gamma H}$ | energy (model units) | [§7](#sec-7) |
| $H_\text{back}$ | Penalty Hamiltonian for backturns (Eq. C6) | energy (model units) | [§3.2](#sec-3-2) |
| $H_\text{cost}$ | Cost Hamiltonian (Eq. 7) | energy (model units) | [§1](#sec-1) |
| $H_\text{overlap}$ | Penalty Hamiltonian for overlapping beads (Eq. C16) | energy (model units) | [§3.2](#sec-3-2) |
| $H_\text{pair}$ | Contact Hamiltonian (Eq. C21) | energy (model units) | [§3.2](#sec-3-2) |
| $I$ | Identity operator | 1 | [§1](#sec-1) |
| $i$, $j$ | Indices of beads (or turns, in $d^j$). Also summation indices | n/a | [§1](#sec-1) |
| $\mathrm{i}$ | Imaginary unit | 1 | [§5](#sec-5) |
| $k$ | Bit, bead, or summation index. In "$k$-local" it is the locality bound | n/a | [§1](#sec-1) |
| $l$ | Positive integer in the worst case $c_i = 2^l + 1$ | 1 | [§2.2](#sec-2-2) |
| $\ell$ | Last qubit index of a term in Eq. B1 | n/a | [§5](#sec-5) |
| $L_1$, $L_2$, $L_3$ | Side lengths of the lattice grid | sites | [§3.1](#sec-3-1) |
| $m$ | Number of bodies in a term. Also a summation index in Eq. C14 | 1 | [§1](#sec-1) |
| $M$ | Total number of bits, which equals the number of qubits | 1 | [§1](#sec-1) |
| $M_\text{conf}$ | Number of conformation qubits | 1 | [§3.2](#sec-3-2) |
| $M^\text{dist}_\text{aux}$ | Number of slack (distance) auxiliary qubits (Eq. C13) | 1 | [§3.2](#sec-3-2) |
| $M^\text{pair}_\text{aux}$ | Number of contact auxiliary qubits (Eq. C20) | 1 | [§3.2](#sec-3-2) |
| $M_\text{total}$ | Total number of qubits (Eq. C24) | 1 | [§3.2](#sec-3-2) |
| $n$ | Bits per block in a BU-binary code. Also a summation index in Eq. C14, and the size parameter in $O(n^3)$ | 1 | [§2.3](#sec-2-3) |
| $n_i$ | Number of bits of the binary code of bead $i$ | 1 | [§2.2](#sec-2-2) |
| $N$ | Number of beads | 1 | [§1](#sec-1) |
| $O(\cdot)$ | Order of growth in the stated variable | n/a | [§3.2](#sec-3-2) |
| $p_{ij}$ | Index of the first qubit of the slack register of pair $(i,j)$ | 1 | [§3.2](#sec-3-2) |
| $P_{jk}$ | Pair-dependent factor in Eq. C21, as defined in the paper | energy (model units) | [§3.2](#sec-3-2) |
| $q_k$ | Qubit (bit) variable $k$ of the turn model | 1 | [§3.2](#sec-3-2) |
| $r$ | Conformation index of one bead, $r \in \{0,\dots,c-1\}$ | 1 | [§2](#sec-2) |
| $r_i$ | Conformation of bead $i$ | 1 | [§1](#sec-1) |
| $\mathbf r$ | Vector $(r_1,\dots,r_N)$ of chosen conformations | n/a | [§4](#sec-4) |
| $R_i$ | Finite set of conformations of bead $i$ | n/a | [§1](#sec-1) |
| $R_z(\alpha)$ | Rotation about the $z$ axis by the angle $\alpha$ | n/a | [§5](#sec-5) |
| $s$ | Site index in the unary coordinate encoding | 1 | [§3.1](#sec-3-1) |
| $S$ | Set of all $2^M$ bitstrings | n/a | [§1](#sec-1) |
| $u$ | Slack-size parameter from Table IV. Also a summation index in Eq. C14 | 1 | [§3.2](#sec-3-2) |
| $x$ | A bit or bitstring, as in $x_k$ | 1 | [§1](#sec-1) |
| $x$, $y$, $z$ | Site coordinates. Written $x_i$, $y_i$, $z_i$ for bead $i$ | lattice spacing | [§3.1](#sec-3-1) |
| $X$, $Z$, $Z_k$ | Pauli-$X$ and Pauli-$Z$ operators, and the Pauli-$Z$ operator on qubit $k$ | 1 | [§1](#sec-1) |
| $\alpha$ | Rotation angle in Eq. B1 | rad | [§5](#sec-5) |
| $\alpha_{ij}$ | Slack integer of bead pair $(i,j)$ (Eq. C15) | 1 | [§3.2](#sec-3-2) |
| $\gamma$ | Real parameter of the QAOA cost layer | inverse energy | [§5](#sec-5) |
| $\lambda$ | Penalty weight in Eq. C16 | energy (model units) | [§3.2](#sec-3-2) |
| $\mu_{ij}$ | Number of slack qubits of pair $(i,j)$, $\mu_{ij} = \lceil 2u\rceil$ | 1 | [§3.2](#sec-3-2) |
| $\omega_{jk}$ | Contact flag qubit of pair $(j,k)$ | 1 | [§3.2](#sec-3-2) |
| $\sigma^z_k$ | The paper's name for $Z_k$, the Pauli-$Z$ operator on qubit $k$ | 1 | [§1](#sec-1) |
| $\mathcal U(a,b)$ | Uniform distribution on the range $a$ to $b$ | n/a | [§4](#sec-4) |
| $\lceil\cdot\rceil$, $\lfloor\cdot\rfloor$ | Ceiling and floor | n/a | [§2.2](#sec-2-2) |
| $\lvert\cdot\rvert$ | Number of elements of a set | n/a | [§1](#sec-1) |
