# Does the book's own method work?

Chapter 24 of Wetherell's *Etudes for Programmers*, "A Code of Dishonor, or
Mathematical Cryptanalysis" (pp. 98–104 of the English edition), describes how
to break Miss Hari's message. Its keyword-length step is sound. Its next step,
lining up the key columns, does not work for the cipher the chapter itself
defines. Its last step, matching letters by frequency rank, is too weak to
produce readable text. This page explains why and measures each step on both
puzzles in this repository.

Run [`scripts/book_method.py`](scripts/book_method.py) to reproduce every
number below. The script uses the known keys and alphabets only to check the
book's steps; it is not a solver.

## The method as printed

1. **Keyword length (p. 101).** For each period 1–20, split the ciphertext
   into columns and compute the index of coincidence (IC) of each. Columns
   above .055 suggest a multiple of the key length. A second check looks for
   repeated ciphertext sequences of three or more letters and the common
   divisor of their distances.
2. **Relative rotations (p. 102).** Count letters in each column, listed in
   alphabetical order of the ciphertext letters (Table 24-1). For columns
   *i* and *j*, compute

   ```text
   R(i, j, r) = sum over a = 1..26 of f(i, a) * f(j, a + r)
   ```

   The largest `R` suggests that column *j* is shifted *r* places from column
   *i*. Merge the best pair into one combined distribution and repeat until
   one distribution remains. The caption under Table 24-1 confirms the
   alphabetical order: it multiplies "A through N of group G3" by "L through
   Z" of the other group.
3. **Plaintext equivalents (p. 102).** Sort the combined distribution by
   frequency and assign letters in the English order of Figure 24-5
   (`ETAOINRSHLDCUMPFGBYWXVKQZJ`). Fix "some of the low-frequency letters"
   by inspection, then recover the keyword.

## Why step 2 cannot work here

Figure 24-3 builds the Vigenère square so that every row is the **mixed**
alphabet rotated, while the plaintext letters run A–Z across the top. With a
mixed alphabet `B` and key shift `s`, encryption is

```text
c = B[(p + s) mod 26]
```

The frequency of ciphertext letter `c` in column *j* depends on `c`'s position
in `B`. Two columns are therefore cyclic shifts of each other **along the
order of `B`**, which is unknown. Neighbouring letters in A–Z order (A, B,
C, …) have no relationship to neighbouring positions in `B`
(E, X, A, C, R, …). Sliding A–Z counts against each other compares unrelated
letters, so `R` has no reason to peak at the true shift.

Ordering the counts by `B` instead would work, but that needs the answer
before the step can run. The cross-product test is valid when the sliding
alphabet has a known order, such as the plain A–Z alphabet. The chapter
applies it to a square whose sliding alphabet is the unknown one.

## Measurements

English uses [`crypted-en.txt`](data/en/crypted-en.txt) with key `COMPILE` and
alphabet `EXACRBTIONDFGWVYZHJKLMPQUS`, the same alphabet as the book's Figure
24-2. Russian uses [`crypted-ru.txt`](data/ru/crypted-ru.txt) with key
`РЕДИСКА` and alphabet `ЕХЭЦРБТИОНЪДФГЩЯВУЗШЬЖКЛМПЫЮСЙЧА`.

### Step 1: works

| Puzzle | Mean column IC, most periods | Period 7 | Period 14 |
| --- | ---: | ---: | ---: |
| English (650 letters) | 0.039–0.042 | **0.068** | 0.069 |
| Russian (738 letters) | 0.032–0.034 | **0.052** | 0.052 |

Across the book's range of 1–20, the English value clears its .055
threshold only at 7 and 14. The threshold is for English; Russian, with 32 letters, needs a
lower one, as this repository's solvers use.

### Step 2: fails

Each puzzle has 21 column pairs. For each pair, the table shows how often the
true relative shift gives the largest `R`.

| Puzzle | `R` in A–Z order (the book) | `R` in mixed-alphabet order (needs the answer) |
| --- | ---: | ---: |
| English | **1 / 21** | 21 / 21 |
| Russian | **2 / 21** | 21 / 21 |

In A–Z order the true shift lands anywhere: its rank among the 26 English
candidates ranges from 1st to 25th, and among the 32 Russian candidates from
1st to 30th. That is what chance would give. In mixed order it is first every
time, which shows the data is fine and the ordering is the problem.

The book's greedy merge, run exactly as described, recovers these shifts
relative to the first column:

| Puzzle | Book's merge | True shifts |
| --- | --- | --- |
| English | `0 3 20 10 23 20 5` | `0 12 10 13 6 9 2` |
| Russian | `0 31 21 31 2 22 29` | `0 21 20 24 1 26 16` |

Only the first column, fixed at zero, matches. The combined distribution
built from these shifts mixes unrelated letters, so step 3 would start from
noise.

### Step 3: weak even with perfect input

To test step 3 alone, the script gives it the true shifts and the true
alphabet, so the whole English message becomes one simple substitution. It then
sorts by frequency and assigns Figure 24-5's order. The result is **4 of 26
letters** right and **91 of 650** text positions right:

```text
OMTSUHDOAHTIHRORANHIPTGREDGMTIAOHIELUNTPNOSREPSEIARRATUEOMCR...
```

The true text begins `ACOMPILATIONISASTRINGOFSELFCONTAINED...`. In a
650-letter sample, letters with close probabilities, such as A, O, I, N and R
(.067–.077), swap freely. The book expects only "some of the low-frequency
letters" to be misplaced. In practice most letters are, though a person could
still finish the job as an ordinary substitution puzzle. The book gives no
Russian frequency table, so step 3 is measured for English only.

## How the method could be repaired

- **Classical repair:** solve one or two columns partly by hand, then link
  equivalent letters between columns ("chaining") to rebuild the order of
  `B`. Once `B` is known, `R` in `B` order recovers every shift, as the
  measurements above show.
- **This repository's approach:** skip column alignment entirely. Simulated
  annealing searches the alphabet and key shifts together and scores
  candidate plaintext with trigram and tetragram statistics. See
  [How the attack works](README.md#how-the-attack-works).

The chapter's References section credits Sinkov's *Elementary Cryptanalysis*
for its discussion. The mismatch looks like a technique for a known sliding
alphabet carried over to a square where the sliding alphabet is the secret.
