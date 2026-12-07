"""Test the decryption method printed in Wetherell's Chapter 24 on both puzzles.

Usage: python3 scripts/book_method.py

The script uses the known keys and mixed alphabets only as an oracle to check
each step of the book's procedure; it is not a solver. See BOOK-METHOD.md.
"""

from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PUZZLES = [
    {
        "name": "English",
        "file": "data/en/crypted-en.txt",
        "standard": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "mixed": "EXACRBTIONDFGWVYZHJKLMPQUS",
        "key": "COMPILE",
        # Figure 24-5: English letters in decreasing probability order.
        "ranking": "ETAOINRSHLDCUMPFGBYWXVKQZJ",
    },
    {
        "name": "Russian",
        "file": "data/ru/crypted-ru.txt",
        "standard": "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
        "mixed": "ЕХЭЦРБТИОНЪДФГЩЯВУЗШЬЖКЛМПЫЮСЙЧА",
        "key": "РЕДИСКА",
        # Figure 24.5 of the Russian edition.
        "ranking": "ОАЕИНТРСПМВЛКДЯЫБЗУГЬЧЙХЦЖЮЩФЭШЪ",
    },
]


def index_of_coincidence(column, alphabet):
    n = len(column)
    counts = Counter(column)
    return sum(counts[x] * (counts[x] - 1) for x in alphabet) / (n * (n - 1))


def column_frequencies(text, period, order):
    return [[text[g::period].count(letter) for letter in order] for g in range(period)]


def cross_product(f, g, shift):
    """The book's R statistic: sum over a of f[a] * g[a + shift]."""
    size = len(f)
    return sum(f[a] * g[(a + shift) % size] for a in range(size))


def pairwise_check(text, period, order, shifts):
    """For every column pair, where does the true relative shift rank under R?"""
    size = len(order)
    freqs = column_frequencies(text, period, order)
    ranks = []
    for i, j in combinations(range(period), 2):
        true = (shifts[j] - shifts[i]) % size
        values = [cross_product(freqs[i], freqs[j], r) for r in range(size)]
        ranking = sorted(range(size), key=lambda r: -values[r])
        ranks.append(ranking.index(true) + 1)
    return ranks


def book_greedy_merge(text, period, order):
    """Merge the best pair of (super)groups by R until one remains (p. 102)."""
    size = len(order)
    freqs = column_frequencies(text, period, order)
    groups: dict[tuple[int, ...], tuple[list[int], dict[int, int]]] = {
        (g,): (freqs[g], {g: 0}) for g in range(period)
    }
    while len(groups) > 1:
        best = None
        for (a, (fa, _)), (b, (fb, _)) in combinations(groups.items(), 2):
            for r in range(size):
                value = cross_product(fa, fb, r)
                if best is None or value > best[0]:
                    best = (value, a, b, r)
        assert best is not None
        _, a, b, r = best
        fa, offsets_a = groups.pop(a)
        fb, offsets_b = groups.pop(b)
        merged = [fa[x] + fb[(x + r) % size] for x in range(size)]
        offsets = {**offsets_a, **{g: (o - r) % size for g, o in offsets_b.items()}}
        groups[a + b] = (merged, offsets)
    ((_, (_, offsets)),) = groups.items()
    return [(offsets[g] - offsets[0]) % size for g in range(period)]


def frequency_rank_check(text, puzzle, shifts):
    """Give step 3 perfect shifts and alphabet, then match by frequency rank."""
    standard, mixed, ranking = puzzle["standard"], puzzle["mixed"], puzzle["ranking"]
    size, period = len(standard), len(shifts)
    plain = [(mixed.index(c) - shifts[i % period]) % size for i, c in enumerate(text)]
    counts = Counter(plain)
    by_frequency = sorted(range(size), key=lambda p: -counts[p])
    guess = {p: ranking[rank] for rank, p in enumerate(by_frequency)}
    letters = sum(guess[p] == standard[p] for p in range(size))
    positions = sum(guess[p] == standard[p] for p in plain)
    preview = "".join(guess[p] for p in plain[:60])
    return letters, positions, preview


def report(puzzle):
    standard = puzzle["standard"]
    raw = (ROOT / puzzle["file"]).read_text().upper()
    text = [c for c in raw if c in standard]
    period = len(puzzle["key"])
    shifts = [standard.index(c) for c in puzzle["key"]]
    size = len(standard)
    pairs = period * (period - 1) // 2

    print(f"== {puzzle['name']}: {puzzle['file']}, {len(text)} letters")
    ics = [
        sum(index_of_coincidence(text[g::p], standard) for g in range(p)) / p
        for p in range(1, 15)
    ]
    print("step 1, mean column IC for periods 1..14:")
    print("  " + " ".join(f"{p}:{ic:.3f}" for p, ic in enumerate(ics, 1)))

    for label, order in [
        ("A-Z order (book)", standard),
        ("mixed order", puzzle["mixed"]),
    ]:
        ranks = pairwise_check(text, period, order, shifts)
        hits = sum(r == 1 for r in ranks)
        print(f"step 2, R in {label}: true shift ranked 1st in {hits}/{pairs} pairs")
        print(f"  rank of true shift per pair (of {size}): {ranks}")

    true = [(s - shifts[0]) % size for s in shifts]
    print(
        f"step 2, book greedy merge shifts: {book_greedy_merge(text, period, standard)}"
    )
    print(f"        true shifts:              {true}")

    if puzzle["ranking"]:
        letters, positions, preview = frequency_rank_check(text, puzzle, shifts)
        print("step 3, with perfect shifts and alphabet:")
        print(f"  letters right {letters}/{size}, text right {positions}/{len(text)}")
        print(f"  {preview}...")
    print()


if __name__ == "__main__":
    for puzzle in PUZZLES:
        report(puzzle)
