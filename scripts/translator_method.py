"""Test the translator's alternative method from the Russian edition of Chapter 24.

Usage: python3 scripts/translator_method.py

The Russian edition (Уэзерелл Ч. Этюды для программистов. М.: Мир, 1982,
pp. 154-157) adds a translator's note that replaces the author's R statistic
with Bayesian probabilities. The known keys and alphabets are used only to
score each step; the method itself sees only ciphertext and letter
frequencies. See BOOK-METHOD.md.
"""

from collections import Counter
from itertools import combinations
from math import exp, log
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Figure 24-5 of the English edition.
ENGLISH = dict(
    zip(
        "ETAOINRSHLDCUMPFGBYWXVKQZJ",
        [
            0.12016, 0.09546, 0.07666, 0.07440, 0.07371, 0.06755, 0.06745,
            0.06208, 0.04191, 0.04089, 0.03788, 0.03664, 0.03374, 0.02783,
            0.02482, 0.02275, 0.02027, 0.01837, 0.01523, 0.01224, 0.00880,
            0.00859, 0.00486, 0.00343, 0.00306, 0.00125,
        ],
    )
)  # fmt: skip

# Figure 24.5 of the Russian edition.
RUSSIAN = dict(
    zip(
        "ОАЕИНТРСПМВЛКДЯЫБЗУГЬЧЙХЦЖЮЩФЭШЪ",
        [
            0.0940, 0.0896, 0.0856, 0.0739, 0.0662, 0.0611, 0.0561, 0.0554,
            0.0421, 0.0417, 0.0400, 0.0358, 0.0322, 0.0280, 0.0243, 0.0225,
            0.0197, 0.0193, 0.0179, 0.0153, 0.0125, 0.0118, 0.0094, 0.0093,
            0.0087, 0.0064, 0.0063, 0.0048, 0.0034, 0.0033, 0.0032, 0.0002,
        ],
    )
)  # fmt: skip

EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RU = "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

PUZZLES = [
    ("English, corrected", "data/en/crypted-en.txt", EN, ENGLISH,
     "EXACRBTIONDFGWVYZHJKLMPQUS", "COMPILE"),
    ("English, as printed", "data/en/crypted-en-book.txt", EN, ENGLISH,
     "EXACRBTIONDFGWVYZHJKLMPQUS", "COMPILE"),
    ("English, line restored, typos kept", "data/en/crypted-en-restored.txt", EN,
     ENGLISH, "EXACRBTIONDFGWVYZHJKLMPQUS", "COMPILE"),
    ("Russian", "data/ru/crypted-ru.txt", RU, RUSSIAN,
     "ЕХЭЦРБТИОНЪДФГЩЯВУЗШЬЖКЛМПЫЮСЙЧА", "РЕДИСКА"),
]  # fmt: skip


def letter_posteriors(column, alphabet, freq):
    """p_k(x_i | y_j): plaintext i given the count of cipher letter j (p. 155).

    The binomial likelihood C(N, f) p^f (1-p)^(N-f) is used with equal priors;
    C(N, f) does not depend on i and cancels in the normalization.
    """
    n, counts = len(column), Counter(column)
    p = [freq[x] for x in alphabet]
    posteriors = []
    for y in alphabet:
        f = counts[y]
        logs = [f * log(p[i]) + (n - f) * log(1 - p[i]) for i in range(len(p))]
        top = max(logs)
        weights = [exp(v - top) for v in logs]
        total = sum(weights)
        posteriors.append([w / total for w in weights])
    return posteriors  # posteriors[j][i]


def shift_log_scores(pk, pl):
    """log p~_{k,l,r} = sum_j log sum_i p_k(x_i|y_j) p_l(x_{i+r}|y_j)."""
    size = len(pk)
    return [
        sum(
            log(sum(pk[j][i] * pl[j][(i + r) % size] for i in range(size)) + 1e-300)
            for j in range(size)
        )
        for r in range(size)
    ]


def consistent_solutions(scores, period, size, limit, relaxed=None):
    """Translator's search: shift vectors r(1,k) whose pairwise differences
    are all among the top `limit` candidates of every pair, each with its
    total log score, best first. Pairs touching column `relaxed` accept any
    shift: the fallback of re-examining the worst group with more candidates."""
    tops = {
        pair: set(
            range(size)
            if relaxed in pair
            else sorted(range(size), key=lambda r: -s[r])[:limit]
        )
        for pair, s in scores.items()
    }
    found = []

    def extend(chosen):
        k = len(chosen)
        if k == period:
            found.append((total_score(scores, chosen, size), chosen))
            return
        for r in tops[(0, k)]:
            if all((r - chosen[a]) % size in tops[(a, k)] for a in range(1, k)):
                extend(chosen + [r])

    extend([0])
    return sorted(found, reverse=True)


def total_score(scores, shifts, size):
    return sum(
        scores[(a, b)][(shifts[b] - shifts[a]) % size]
        for a, b in combinations(range(len(shifts)), 2)
    )


def best_vector(scores, period, size):
    """Exact maximum of the total pair score over every shift vector, by
    branch and bound: unassigned pairs are bounded by their best score."""
    peak = {pair: max(s) for pair, s in scores.items()}
    best = [float("-inf"), None]

    def extend(chosen, current):
        k = len(chosen)
        if k == period:
            if current > best[0]:
                best[:] = [current, list(chosen)]
            return
        bound = current + sum(v for (a, b), v in peak.items() if b >= k)
        if bound <= best[0]:
            return
        options = []
        for r in range(size):
            gain = sum(scores[(a, k)][(r - chosen[a]) % size] for a in range(k))
            options.append((gain, r))
        for gain, r in sorted(options, reverse=True):
            rest = sum(v for (a, b), v in peak.items() if b > k)
            if current + gain + rest <= best[0]:
                break
            extend(chosen + [r], current + gain)

    extend([0], 0.0)
    return best[0], best[1]


def report(name, path, alphabet, freq, mixed, key):
    size, period = len(alphabet), len(key)
    text = [c for c in (ROOT / path).read_text().upper() if c in alphabet]
    s = [alphabet.index(c) for c in key]
    # Same cipher letter: plaintext in column l = plaintext in column k + r,
    # with r = s_k - s_l. Shifts below are r(1, k) = s_1 - s_k.
    true = [(s[0] - s[k]) % size for k in range(period)]
    columns = [text[k::period] for k in range(period)]
    post = [letter_posteriors(col, alphabet, freq) for col in columns]

    print(f"== {name}: {path}, {len(text)} letters")
    scores, ranks = {}, {}
    for k, l in combinations(range(period), 2):
        scores[(k, l)] = shift_log_scores(post[k], post[l])
        order = sorted(range(size), key=lambda r: -scores[(k, l)][r])
        ranks[(k, l)] = order.index((s[k] - s[l]) % size) + 1
    print("rank of true shift by p_{k,l,r} (rows k, columns l = 2..7):")
    for k in range(period - 1):
        cells = [f"{ranks[(k, l)]:>3}" for l in range(k + 1, period)]
        print(f"  {k + 1}: " + "    " * k + " ".join(cells))
    first = sum(r == 1 for r in ranks.values())
    print(
        f"  ranked 1st in {first}/{len(ranks)} pairs, worst rank {max(ranks.values())}"
    )

    # Pair (k, l) scores shift r = s_k - s_l; in r(1, k) terms that is
    # r(1, l) - r(1, k), which is what consistent_solutions checks.
    print(f"true shifts r(1,k): {true}")
    # The translator suggests 6-8 candidates per pair.
    for limit in (6, 7, 8):
        solutions = consistent_solutions(scores, period, size, limit)
        if solutions:
            found = solutions[0][1]
            verdict = "correct" if found == true else "wrong"
            print(
                f"consistency search, top-{limit}: {len(solutions)} consistent, "
                f"best {found} ({verdict})"
            )
        else:
            print(f"consistency search, top-{limit}: no consistent vector")
    # Fallback: open up one column at a time with 8 candidates elsewhere.
    outcomes = []
    for column in range(period):
        solutions = consistent_solutions(scores, period, size, 8, relaxed=column)
        if not solutions:
            outcomes.append(f"{column + 1}:none")
        else:
            mark = "ok" if solutions[0][1] == true else "wrong"
            outcomes.append(f"{column + 1}:{mark}")
    print("  fallback, top-8 with one column relaxed: " + " ".join(outcomes))
    best_total, best = best_vector(scores, period, size)
    verdict = "correct" if best == true else "wrong"
    print(f"global best by total log p (all {size}^{period - 1}): {best} ({verdict})")
    print(
        f"  total log score: truth {total_score(scores, true, size):.1f}, best {best_total:.1f}"
    )

    # Letter identification with the recovered shifts (p. 156).
    shifts = best
    right = 0
    guess = {}
    for j, y in enumerate(alphabet):
        logs = [
            sum(log(post[k][j][(i + shifts[k]) % size] + 1e-300) for k in range(period))
            for i in range(size)
        ]
        best = max(range(size), key=lambda i: logs[i])
        guess[y] = best
        right += best == (mixed.index(y) - s[0]) % size
    plain = [
        (mixed.index(c) - s[0] + (s[0] - s[i % period])) % size
        for i, c in enumerate(text)
    ]
    decoded = [(guess[c] + shifts[i % period]) % size for i, c in enumerate(text)]
    hits = sum(a == b for a, b in zip(plain, decoded))
    used = len(set(guess.values()))
    print(
        f"letter step, argmax p(x|y) with recovered shifts: {right}/{size} cipher letters right"
    )
    print(
        f"  {used} distinct plaintext letters assigned; text right {hits}/{len(text)}"
    )
    print("  " + "".join(alphabet[p] for p in decoded[:60]) + "...")
    print()


if __name__ == "__main__":
    for puzzle in PUZZLES:
        report(*puzzle)
