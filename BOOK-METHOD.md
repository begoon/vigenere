# Does the book's own method work?

Chapter 24 of Wetherell's *Etudes for Programmers*, "A Code of Dishonor, or
Mathematical Cryptanalysis" (pp. 98–104 of the English edition), describes how
to break Miss Hari's message. Its keyword-length step is sound. Its next step,
lining up the key columns, does not work for the cipher the chapter itself
defines. Its last step, matching letters by frequency rank, is too weak to
produce readable text. This page explains why and measures each step on both
puzzles in this repository.

The Russian edition, Уэзерелл Ч. *Этюды для программистов* (М.: Мир, 1982),
chapter "Секрет фирмы", pp. 143–157, keeps the author's method but adds a
translator's note that reaches the same diagnosis and proposes a Bayesian
replacement. That note is assessed in
[The Russian edition's alternative](#the-russian-editions-alternative). In
short, the translator's statistic is correct and works on both puzzles, but
the hand search the note recommends around it is fragile.

Run [`scripts/book_method.py`](scripts/book_method.py) and
[`scripts/translator_method.py`](scripts/translator_method.py) to reproduce
every number below. The scripts use the known keys and alphabets only to
check each step; they are not solvers.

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
threshold only at 7 and 14. The Russian edition lowers the threshold to .045
for its 32-letter alphabet, and the Russian value clears that only at 7 and
14 as well.

### Step 2: fails

Each puzzle has 21 column pairs. For each pair, the table shows how often the
true relative shift gives the largest `R`. The Russian edition prints the same
procedure, also in alphabetical order of the ciphertext letters.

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
alphabet, so the whole message becomes one simple substitution. It then sorts
by frequency and assigns the order of the language's frequency table: Figure
24-5 in the English edition (`ETAOINRSHLDCUMPFGBYWXVKQZJ`) and Figure 24.5 in
the Russian edition (`ОАЕИНТРСПМВЛКДЯЫБЗУГЬЧЙХЦЖЮЩФЭШЪ`).

| Puzzle | Letters right | Text positions right |
| --- | ---: | ---: |
| English | **4 / 26** | 91 / 650 |
| Russian | **6 / 32** | 169 / 738 |

```text
English: OMTSUHDOAHTIHRORANHIPTGREDGMTIAOHIELUNTPNOSREPSEIARRATUEOMCR...
Russian: ЕЯИНИЬОЛАСДИКУЬИИШРАЬЕДАГЛОБОСЛНЗРЫЖДТАВТОССНЫЖПЕВСЕНРАМРАГЛ...
```

The true texts begin `ACOMPILATIONISASTRINGOFSELFCONTAINED...` and
`ЕДИНИЦАКОМПИЛЯЦИИЭТОЦЕПОЧКАЗАМКНУТЫХ...`. In samples of this size, letters
with close probabilities, such as English A, O, I, N and R (.067–.077), swap
freely. The book expects only "some of the low-frequency letters" to be
misplaced. In practice most letters are, though a person could still finish
the job as an ordinary substitution puzzle.

## The Russian edition's alternative

### What the translator says

The note "Партия переводчика" (pp. 154–157) begins with the translator's
attempt to decrypt the English original before translating the puzzle. The
printed procedure failed, and the note explains why: the `R` statistic assumes
two columns differ only by a cyclic shift equal to the difference of their key
letters, which "will hold if the encryption method is changed slightly". This
is the same diagnosis as above: the shift exists, but not in alphabetical
order of the ciphertext letters. The note then replaces `R` with these steps,
for `n` letters with language frequencies `p_i`, `f(k, j)` occurrences of
cipher letter `y_j` in column `k`, and `N_k` letters in that column:

1. **Letter likelihoods.** If cipher letter `y_j` in column `k` stands for
   plaintext `x_i`, its count is binomial:
   `p_k(y_j | x_i) = C(N_k, f(k, j)) p_i^f(k, j) (1 − p_i)^(N_k − f(k, j))`.
2. **Letter posteriors.** With equal priors, Bayes' formula gives
   `p_k(x_i | y_j) = p_k(y_j | x_i) / Σ_m p_k(y_j | x_m)`.
3. **Shift probabilities.** Columns `k` and `l` have shift `r` if each cipher
   letter stands for a plaintext letter `r` places later in column `l` than in
   column `k`:
   `p~(k, l, r) = Π_j Σ_i p_k(x_i | y_j) · p_l(x_(i⊕r) | y_j)`, normalized
   over `r`. The note admits this ignores that different `y` must stand for
   different `x`.
4. **Consistent shifts.** Keep the 6–7 most probable shifts for each pair and
   pick values that satisfy `r(k, l) ⊕ r(l, m) = r(k, m)`. The note calls this
   easy by hand with at most 8 candidates per pair. If it fails to converge,
   re-examine the worst group with more candidates.
5. **Letters.** With shifts fixed, combine all columns:
   `p(x_i | y_j) ∝ Π_k p_k(y_j | x_(i⊕r(1, k)))`, take the most probable `x`
   for each `y`, and polish the result by reading.

The note prints the rank of the true shift for each column pair of the
English original, says it decrypted that original this way, and ends by
asking the reader to do the same with the Russian text.

### Why the statistic is correct

The translator's comparison runs in plaintext order, not ciphertext order.
Encryption is `c = B[p + s]`, so if the same cipher letter appears in columns
`k` and `l`, it stands for plaintext letters that differ by exactly
`s_k − s_l`. The plaintext alphabet's order is known, so this shift can be
measured without knowing `B`. That is the property the author's `R` lacks.

### Measurements

[`scripts/translator_method.py`](scripts/translator_method.py) implements the
formulas above with the frequency tables of the two editions. It runs on the
corrected English text, on two other versions of it described in
[the reconstruction audit](data/en/ENGLISH.md), and on the Russian puzzle.

| Ciphertext | Letters | True shift 1st, of 21 pairs | Worst rank | Best shift vector over all `n^6` | Letters right | Text right |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| English, corrected | 650 | 5 | 21 | **correct** | 24 / 26 | 601 / 650 |
| English, line restored, printed typos kept | 650 | 6 | 23 | **correct** | 23 / 26 | 587 / 650 |
| English, as printed (line missing) | 595 | 4 | 25 | wrong | 2 / 26 | 64 / 595 |
| Russian | 738 | 7 | 16 | **correct** | 25 / 32 | 582 / 738 |

The "best shift vector" column maximizes the sum of `log p~(k, l, r)` over
all 21 pairs, by exact branch and bound over every shift vector. The letter
columns use those recovered shifts, not the true ones, so they are end to
end. On the three complete texts the output is already readable:

```text
English: ACNMPILATIONISASTRINGOFSELFCONTAINEDPROGRAMSEGMEATSSTOOEACHS...
Russian: ЕПИНИЦАКОМЗИЛЯЦИИЯООЧЕПОЧКЕЗАМКНУТЫЧПРПГРАММНЧХСЗГМРНООВТОЧК...
```

The translator's claim that at about 700 letters most cipher letters take
their true value holds: 24 of 26 in English and 25 of 32 in Russian. The
argmax is not a permutation, though: it uses only 24 and 26 distinct
plaintext letters, so a few must be fixed by reading, as the note says.

The text as printed in the English edition fails because 55 letters are
missing. Since 55 mod 7 = 6, every letter after the gap is in the wrong key
column, and no shift vector fits both halves.

### The hand search is the weak part

Every text has at least one pair whose true shift ranks far down the list:
21st, 23rd, 25th or 16th. With 6, 7 or 8 candidates per pair, the consistency
search finds no vector at all on any of the four texts. The note expects
this and suggests re-examining the worst group with more candidates. The
script simulates that by allowing every shift for pairs touching one column,
with 8 candidates elsewhere:

- **Russian:** the two outlying pairs (4, 5) and (5, 7) share column 5.
  Opening column 5 gives the correct vector; opening columns 6 or 7 gives a
  wrong one.
- **English, corrected:** the two outlying pairs (3, 5) and (4, 6) share no
  column. No single column fixes both; three choices give a wrong vector and
  four give none.

So the probabilities are reliable in aggregate, while individual pairs are
not. Pruning on the top few candidates per pair throws away the information
the method needs. A program should instead maximize the total log
probability over all shift vectors, which takes well under a second here.

### The translator's rank table supports the reconstruction

The note's table of ranks (p. 155) can be compared cell by cell with the
script's output:

| English ciphertext | Cells matching the translator's table |
| --- | ---: |
| Corrected, 650 letters | **19 / 21** |
| Line restored, printed typos kept | 8 / 21 |
| As printed, line missing | 3 / 21 |

The two outliers, 21 at (3, 5) and 13 at (4, 6), appear in the same cells.
The note's text names r(4, 5) as the second exception, but its own table, and
the script, put it at (4, 6). The translator therefore worked from a complete
ciphertext with the right letters at most of the 15 positions this repository
corrects. Made decades earlier and independently, that table supports the
reconstruction in [ENGLISH.md](data/en/ENGLISH.md).

## How the method could be repaired

- **The translator's repair:** compare columns in plaintext order with the
  Bayesian shift probabilities above, but choose shifts by maximizing their
  total over all pairs rather than by pruning per pair.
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
