# Exact Sharp Bound on the Odd Chromatic Number of Distance-Hereditary Graphs

This repository resolves an open research direction posed by **Musarof Hossain, Sandeep Kumar, Vikash Tripathi, and Mirza Galib Anwarul Husain Baig** in [*Odd Chromatic Number of Graph Classes: Bounds and Structural Results*](https://arxiv.org/abs/2611.29332) (`arXiv:2611.29332`, November 2026, Section 7: *"Establishing bounds on the odd chromatic number of other important graph classes, such as distance-hereditary graphs, is also a promising research direction."*).

## Main Results

A proper vertex coloring of a graph $`G`$ is an **odd coloring** if every non-isolated vertex $`v \in V(G)`$ has at least one color appearing an odd number of times in its open neighborhood $`N_G(v)`$. Its minimum number of colors is the **odd chromatic number** $`\chi_o(G)`$.

1. **Theorem 1 (One-Sided $`3`$-Coloring of Bipartite Distance-Hereditary Graphs):**
   For every bipartite distance-hereditary graph $`G = (A, B, E)`$, there exists a $`3`$-coloring $`c : A \to \lbrace 1, 2, 3 \rbrace`$ such that every non-isolated vertex $`b \in B`$ has a color appearing an odd number of times in $`N_G(b)`$. Consequently, every bipartite distance-hereditary graph satisfies $`\chi_o(G) \le 6`$.
2. **Theorem 2 (Independent-Set Bipartite Subgraph Preservation):**
   For every distance-hereditary graph $`G`$ and every independent set $`I \subseteq V(G)`$, every connected component of the spanning bipartite subgraph $`G_I = (I, V(G) \setminus I, E_I)`$ (keeping only edges incident to $`I`$) is a bipartite distance-hereditary graph.
3. **Theorem 3 (Exact Sharp Bound for All Distance-Hereditary Graphs):**
   Every distance-hereditary graph $`G`$ satisfies
   ```math
   \chi_o(G) \le 3\omega(G)
   ```
   (with $`\chi_o(G) = 1`$ when $`\omega(G) = 1`$). Moreover, this bound is **exact and sharp for every integer $`\omega \ge 2`$**: there is an explicit connected distance-hereditary graph $`D_\omega`$ on $`7\omega`$ vertices with $`\omega(D_\omega) = \omega`$ and $`\chi_o(D_\omega) = 3\omega`$. In particular, for bipartite distance-hereditary graphs ($`\omega = 2`$), the exact sharp maximum is $`\chi_o(D_2) = 6`$ on $`14`$ vertices.

## Proof Overview

- **Upper bound:** Since distance-hereditary graphs are perfect, $`G`$ admits a proper $`\omega`$-coloring $`V(G) = V_1 \sqcup \dots \sqcup V_\omega`$. By Theorem 2, each bipartite slice $`G_{V_j}`$ is distance-hereditary. By Theorem 1 — proved via a clean structural induction on the binary $`\lbrace \oplus, \odot \rbrace`$-decomposition tree using the two $`3`$-element orbits $`O_1 = \lbrace e_1, e_2, e_3 \rbrace`$ and $`E_2 = \lbrace e_1+e_2, e_1+e_3, e_2+e_3 \rbrace`$ in $`\mathbb{F}_2^3`$ — each color class $`V_j`$ can be refined into $`3`$ colors so that every vertex outside $`V_j`$ with a neighbor in $`V_j`$ sees some color of $`V_j`$ an odd number of times.
- **Sharpness ($`D_\omega`$):** Let $`H_3`$ be the $`7`$-vertex bipartite distance-hereditary gadget with twin set $`T_3 = \lbrace a_1, a_2, a_3, a_4 \rbrace`$ and internal vertices $`w_1`$ (adjacent to $`a_1, a_2`$), $`w_2`$ (adjacent to $`a_3, a_4`$), and $`x`$ (adjacent to all four of $`T_3`$). Any odd coloring forces $`c(a_1) \neq c(a_2)`$, $`c(a_3) \neq c(a_4)`$, and $`\lbrace c(a_1), c(a_2) \rbrace \neq \lbrace c(a_3), c(a_4) \rbrace`$ (else $`x`$ sees both colors twice), so $`|c(T_3)| \ge 3`$. Taking $`\omega`$ disjoint copies of $`H_3`$ and joining all $`T_3^{(i)}`$ pairwise yields the $`7\omega`$-vertex distance-hereditary graph $`D_\omega`$ with $`\omega(D_\omega) = \omega`$ and $`\chi_o(D_\omega) \ge 3\omega`$.

## What Remains Open

- Whether the **proper conflict-free chromatic number** $`\chi_{\mathrm{pcf}}(G)`$ of distance-hereditary graphs also satisfies $`\chi_{\mathrm{pcf}}(G) \le 3\omega(G)`$.
- The exact sharp upper bound on $`\chi_o(G)`$ for **general chordal graphs** in terms of $`\omega(G)`$ (between $`\omega(G) + 1`$ and $`2\omega(G) - 1`$).

## Files

- `proof.tex` — Complete, self-contained LaTeX proof of Lemma 1 and Theorems 1–3.
- `verify.py` — Zero-dependency Python verifier:
  - exhaustively verifies the $`7`$-vertex gadget $`H_3`$ over all $`1`$- and $`2`$-colorings of $`T_3`$,
  - verifies $`\chi_o(D_2) = 6`$ by exact backtracking (no odd $`5`$-coloring exists; explicit odd $`6`$-coloring verified),
  - verifies $`D_\omega`$ for $`\omega \in \lbrace 2, 3, 4, 5 \rbrace`$ is connected, distance-hereditary, has $`\omega(D_\omega) = \omega`$, and admits an explicit odd $`3\omega`$-coloring,
  - implements the constructive coloring algorithm from Theorems 1–3 and verifies it on $`500`$ random distance-hereditary graphs (and checks Theorem 2 on every color class).
- `test_verify.py` — Independent `unittest` suite.

## Running Verification

```bash
python3 -W error verify.py
python3 -W error -m unittest -v test_verify.py
```
