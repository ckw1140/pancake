"""Cross-check the three finite programs, the exception data and their uses."""

from collections import Counter
import csv
from io import StringIO
from itertools import permutations, product
from math import comb, factorial
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if not __debug__:
    raise SystemExit("Assertions are required. Remove -O and PYTHONOPTIMIZE.")


def records(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def turn(word):
    return word[::-1].swapcase()


def plans(units, paths):
    """Choose the two slots of each interior letter, then walk open rows."""
    predecessor = {v: u for unit in units for u, v in zip(unit, unit[1:])}
    choices = []
    for path in paths:
        start, *middle, end = path
        variants = []
        for signs in product((False, True), repeat=len(middle)):
            slots = [start]
            for x, reverse in zip(middle, signs):
                pair = [x, predecessor[x].upper()]
                slots.extend(pair[::-1] if reverse else pair)
            slots.append(end)
            variants.append(slots)
        choices.append(variants)

    for chosen in product(*choices):
        contact = {}
        for slots in chosen:
            for x, y in zip(slots[::2], slots[1::2]):
                assert x != y and x not in contact and y not in contact
                contact[x], contact[y] = y, x

        remaining = set("".join(paths))
        rows = []
        for letter in sorted(remaining):
            if letter not in remaining:
                continue
            for free in (letter.upper(), letter):
                if free in contact:
                    continue
                row = ""
                current = free
                while current is not None:
                    out = turn(current)
                    remaining.remove(out.lower())
                    row += out
                    current = contact.get(out)
                rows.append(row)
                break
        if remaining:  # A closed component has no starting slot.
            continue
        for order in permutations(rows):
            yield from product(*[(row, turn(row)) for row in order])


def check_contacts(units, paths, plan):
    """Check letters at the physical slots, independently of row traversal."""
    letters = "".join(units)
    actual = {x: x for x in letters}
    actual.update({x.upper(): y for unit in units for x, y in zip(unit, unit[1:])})
    target = Counter(tuple(sorted(edge)) for path in paths for edge in zip(path, path[1:]))
    got = Counter()
    assert sorted("".join(plan).lower()) == sorted(letters)
    for row in plan:
        assert 1 <= len(row) <= 5
        for x, y in zip(row, row[1:]):
            got[tuple(sorted((actual[x], actual[turn(y)])))] += 1
    assert got == target


def after(word, x):
    return (word + "|")[word.index(x) + 1]


def check_b3_encoding(failed):
    # The SMT proof must use the actual failed words and their successors.
    source = (ROOT / "formal" / "02_b3.smt2").read_text()
    entries = re.findall(r"\(pair (\w+) (\w+)\)\s*; ([a-z|]+)", source)
    assert sorted(w for _, _, w in entries) == sorted(failed)
    for first, second, word in entries:
        expected = tuple(after(word, x).upper().replace("|", "END") for x in "ra")
        assert (first, second) == expected


def check_consequences(name, failed):
    if name == "F":
        for word in failed:
            assert ("xcya" in word or "yaxc" in word or
                    word in {"xcdbeya", "yadbexc"})
    elif name == "A":
        assert {w for w in failed if after(w, "r") == "|"} == {"u|wbcar", "wbucar"}
        for word in failed:
            assert after(word, "r") in "ucw" or after(word, "c") in "aw"
    elif name == "B12":
        pairs = {(after(w, "r"), after(w, "t")) for w in failed}
        assert pairs == {("w", "f"), ("f", "v"), ("f", "w"), ("a", "f"), ("c", "f")}
        for word in failed:
            if (after(word, "r"), after(word, "t")) == ("f", "w"):
                assert "vrfutwb" in word
    elif name == "B3":
        check_b3_encoding(failed)
        # Discard rw BEFORE claiming that a is followed by c or w.
        survivors = {w for w in failed if "rw" not in w}
        assert survivors == {"uac|vr|wb", "uac|wbvr", "uawbvrc", "wbvruac"}
        assert all(after(w, "a") in "cw" for w in survivors)
        assert {w for w in survivors if "rc" not in w and "ru" not in w} == {
            "uac|vr|wb", "uac|wbvr"
        }
    else:
        assert not failed


def four_centers():
    triples = list(permutations(range(3)))
    count = both = one_side = one_window = 0
    for alpha, beta, p, order in product(triples, triples, range(3), permutations(range(4))):
        def blocked(skip, phase):
            residues = [alpha[(p + i - 1) % 3] for i in order if i != skip]
            return (beta[(residues[0] - 1) % 3] == phase,
                    beta[(residues[-1] + 1) % 3] == phase)

        count += 1
        first = blocked(3, p)
        second = blocked(0, (p + 1) % 3)
        inverse = beta[alpha[(p - 1) % 3]] == (p - 1) % 3
        if all(first) and all(second):
            both += 1
            assert inverse
        # Negative controls: either omission admits false inverse conclusions.
        if not inverse and first[0] and second[0]:
            one_side += 1
        if not inverse and all(first):
            one_window += 1
    assert (count, both, one_side, one_window) == (2592, 36, 72, 288)
    print(f"Four centers: {count} choices, {both} with both triples blocked.")
    print(f"False conclusions with one side: {one_side}, one window: {one_window}.")


def state_counts(m):
    """Count families, maximal states and all states without visiting a plan."""
    families = maximal = states = 0
    for r in range(1, m + 1):
        # Unsigned Lah number, then choose j disjoint unordered pairs of lists.
        lists = factorial(m) * comb(m - 1, r - 1) // factorial(r)
        matchings = [factorial(r) // (2**j * factorial(j) * factorial(r - 2*j))
                     for j in range(r // 2 + 1)]
        families += lists
        maximal += lists * matchings[-1]
        states += lists * sum(matchings)
    return families, maximal, states


def check_table(cases, counts):
    """Compare the displayed table, including its totals, with the computation."""
    source = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    table = source.split(r"\label{tab:tests}", 1)[1].split(r"\end{tabular}", 1)[0]
    _, body, footer = table.split(r"\midrule")

    def fields(line):
        line = line.strip()
        assert line.endswith(r"\\")
        return [re.sub(r"\\texttt\{([^}]*)\}", r"\1", col.strip()).replace(",", "")
                for col in line[:-2].split("&")]

    rows = [fields(line) for line in body.splitlines() if line.strip()]
    assert len(rows) == len(cases) == len(counts)
    for row, case, (name, plans, families, _, failures) in zip(rows, cases, counts):
        assert row == [name, case["units"], case["paths"], str(plans),
                       str(families), str(failures)], (name, row)
    sums = [sum(row[i] for row in counts) for i in (1, 2, 4)]
    assert fields(footer.split(r"\bottomrule")[0]) == ["Total", "", "", *map(str, sums)]
    print("All 17 manuscript rows and the totals agree with the enumeration.")


def check_signed(program, cases, counts):
    output = subprocess.check_output([program], input=(HERE / "cases.tsv").read_bytes())
    stats, header, words = output.partition(b"case\tfamily\n")
    assert header and header + words == (HERE / "exceptions.tsv").read_bytes(), \
        "Signed replay did not reproduce the exact exception archive"
    rows = list(csv.DictReader(StringIO(stats.decode("ascii")), delimiter="\t"))
    total = rows.pop()
    assert total["case"] == "total" and len(rows) == len(counts)
    for row, case, expected in zip(rows, cases, counts):
        fields = ("plans", "families", "states", "failures")
        assert (row["case"], *(int(row[k]) for k in fields)) == expected, row
        confirmed = int(row["confirmed_states"])
        assert confirmed + int(row["states_in_failed_families"]) == int(row["states"])
        companion = any(len(path) == 2 for path in case["paths"].split())
        assert int(row["quartet_replays"]) == (confirmed if companion else 0)
        profile = ("empty_fail", "linked_fail", "adaptive_only")
        assert int(row["failures"]) == sum(int(row[k]) for k in profile)
        assert 1 <= int(row["max_row"]) <= 5
        expanded = int(row["max_expanded_row"])
        assert expanded in (range(1, 8) if companion else (0,))

    expected_totals = dict(plans=5046, families=415201, states=1950056, failures=134,
                           confirmed_states=1949804, quartet_replays=1923466,
                           states_in_failed_families=252, max_row=5, max_expanded_row=7,
                           empty_fail=121, linked_fail=11, adaptive_only=2)
    for key, value in expected_totals.items():
        combine = max if key.startswith("max_") else sum
        assert int(total[key]) == combine(int(row[key]) for row in rows) == value, key
    print("Signed replay: 1,949,804 confirmed states, 1,923,466 quartet replays.")
    print("Failures: 121 infeasible with no links, 11 blocked by nonempty matchings.")
    print("Two B3 failures admit matching-dependent plans only (best fixed coverage 3/4).")


def compile_cpp(directory, stem):
    target = Path(directory) / stem
    subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-O3", "-Wall",
                    "-Wextra", "-pedantic", str(HERE / (stem + ".cpp")), "-o", str(target)],
                   check=True)
    return target


def run(program, payload):
    return subprocess.check_output([program], input=payload, text=True).splitlines()


def main():
    for script in ("boundary.py", "catalogue.py"):
        subprocess.run([sys.executable, "-B", HERE / script], check=True)
    four_centers()
    cases = records("cases.tsv")
    assert len(cases) == len({c["case"] for c in cases}) == 17
    expected = records("exceptions.tsv")
    actual = []
    counts = []
    totals = [0] * 4
    with tempfile.TemporaryDirectory() as directory:
        forward = compile_cpp(directory, "forward")
        inverse = compile_cpp(directory, "inverse")
        payload = "".join(f"{c['case']}\n{c['units']}\n{c['paths']}\n" for c in cases)
        other = run(inverse, payload)
        assert len(other) == len(cases)
        print("case    plans   families    maximal        all   failures")
        for c, line in zip(cases, other):
            name, units, paths = c["case"], c["units"].split(), c["paths"].split()
            alphabet = "".join(units)
            assert re.fullmatch("[a-z]+", alphabet) and len(set(alphabet)) == len(alphabet)
            assert sorted(alphabet) == sorted("".join(paths)) and 1 <= len(units) <= 8
            candidates = list(plans(units, paths))
            for plan in candidates:
                check_contacts(units, paths, plan)
            payload = c["units"] + "\n" + "".join(" ".join(p) + "\n" for p in candidates)
            failed = run(forward, payload)
            families, maximal, nbad = map(int, failed.pop().split())
            label, nplans, nfamilies, nstates, nfailed, *others = line.split()
            assert name == label and len(candidates) == int(nplans)
            assert families == int(nfamilies)
            assert (families, maximal, int(nstates)) == state_counts(len(units)), name
            counts.append((name, len(candidates), families, int(nstates), nbad))
            assert nbad == int(c["failures"]) == int(nfailed) == len(set(failed)) == len(failed)
            assert sorted(failed) == sorted(others)
            check_consequences(name, failed)
            actual.extend({"case": name, "family": w} for w in sorted(failed))
            row = [families, maximal, int(nstates), nbad]
            totals = [a + b for a, b in zip(totals, row)]
            print(f"{name:>4} {len(candidates):8} " + " ".join(f"{x:10}" for x in row))
        assert totals == [415201, 1019451, 1950056, 134]
        assert actual == expected
        check_table(cases, counts)
        check_signed(compile_cpp(directory, "signed"), cases, counts)
    print("Totals        " + " ".join(f"{x:10}" for x in totals))
    print("All three classifiers agree with the archive and all exception checks passed.")


if __name__ == "__main__":
    main()
