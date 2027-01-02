# Writes symbloo/structures/second.txt, from the top folder:   python tools/structures_second.py
# Random calls of functions that count, group, choose, find and pad in lists and associations, and behind each what a second implementation gives, which follows the descriptions of these functions and not their sources.
import math, pathlib, random
from fractions import Fraction
from itertools import combinations, permutations

R = random.Random(2027)
class Name(str): pass

def text(v):
    if isinstance(v, (bool, str)): return str(v)
    if isinstance(v, (list, tuple)): return '{' + ','.join(map(text, v)) + '}'
    if isinstance(v, dict): return '<|' + ','.join(f'{text(k)}->{text(a)}' for k, a in v.items()) + '|>'
    return str(v)
def numbers(least=0, most=8, low=-4, high=5): return [R.randint(low, high) for _ in range(R.randint(least, most))]
def association(most=5): return {k: R.randint(-3, 6) for k in R.sample('abcdefg', R.randint(0, most))}
def associations(least, most, size): return [association(size) for _ in range(R.randint(least, most))]
BY = {'EvenQ': lambda x: x % 2 == 0, 'Sign': lambda x: (x > 0) - (x < 0), 'Mod(#,3)&': lambda x: x % 3, 'Abs': abs, '(#^2)&': lambda x: x * x, 'Identity': lambda x: x}
def sort_key(x): return (1, int(x)) if isinstance(x, bool) else (0, x)
def each_once(l): return list(dict.fromkeys(l))
def grouped(l, f):
    groups = {}
    for x in l: groups.setdefault(f(x), []).append(x)
    return groups
def neighbours(l, same):
    runs = []
    for x in l:
        if runs and same(runs[-1][-1], x): runs[-1].append(x)
        else: runs.append([x])
    return runs

# For each pattern of a run its shortest and its longest length, and whether it fits.
RUNS = {
    '{x_,x_}': (2, 2, lambda s: s[0] == s[1]), '{a_,b_}/;a<b': (2, 2, lambda s: s[0] < s[1]), '{a_,_,a_}': (3, 3, lambda s: s[0] == s[2]), '{1,___,2}': (2, 99, lambda s: s[0] == 1 and s[-1] == 2),
    '{__Integer?Positive}': (1, 99, lambda s: all(x > 0 for x in s)), '{0..}': (1, 99, lambda s: not any(s)), '{x__,x__}': (2, 99, lambda s: len(s) % 2 == 0 and s[:len(s) // 2] == s[len(s) // 2:])}
def runs(l, pattern, overlaps):
    least, most, fits = RUNS[pattern]
    found, i = [], 0
    while i < len(l):
        ends = [j for j in range(len(l), i + least - 1, -1) if j - i <= most and fits(l[i:j])]
        found += [(i, j) for j in (ends if overlaps == 'All' else ends[:1])]
        i = ends[0] if ends and overlaps == 'False' else i + 1
    return found
def subsets(l, pattern, overlaps):
    size, _, fits = RUNS[pattern]
    used, found = set(), []
    for places in combinations(range(len(l)), size):
        if not overlaps and used & set(places): continue
        for order in permutations(places):
            if fits([l[i] for i in order]): found.append(order); used |= set(places); break
    return found
def beyond(row, i, how):
    n = len(row)
    if 0 <= i < n: return row[i]
    if how == '"Periodic"': return row[i % n]
    if how == '"Fixed"': return row[0 if i < 0 else -1]
    if how == '"Reversed"': i %= 2 * n; return row[i if i < n else 2 * n - 1 - i]
    if n == 1: return row[0]
    i %= 2 * n - 2
    return row[i if i < n else 2 * n - 2 - i]

def by_what_they_are():
    (name, f), l = R.choice(list(BY.items())), numbers()
    yield f'{{Counts({text(l)}),Tally({text(l)}),PositionIndex({text(l)})}}', [{x: l.count(x) for x in each_once(l)}, [[x, l.count(x)] for x in each_once(l)], grouped(range(1, len(l) + 1), lambda i: l[i - 1])]
    yield f'{{GroupBy({text(l)},{name}),GatherBy({text(l)},{name}),SplitBy({text(l)},{name})}}', [grouped(l, f), list(grouped(l, f).values()), neighbours(l, lambda a, b: f(a) == f(b))]
    yield f'{{Split({text(l)},Less),DeleteDuplicatesBy({text(l)},{name}),CountDistinctBy({text(l)},{name})}}', [neighbours(l, lambda a, b: a < b), [g[0] for g in grouped(l, f).values()], len(set(map(f, l)))]
    yield f'{{OrderingBy({text(l)},{name}),ReverseSort({text(l)})}}', [[i + 1 for i in sorted(range(len(l)), key=lambda i: (sort_key(f(l[i])), l[i]))], sorted(l, reverse=True)]
    lists = [numbers(0, 5, 0, 5) for _ in range(R.randint(1, 4))]
    yield f'SymmetricDifference({text(lists)[1:-1]})', sorted(x for x in range(6) if sum(x in l for l in lists) % 2)
    yield f'UniqueElements({text(lists)})', [each_once(x for x in l if sum(x in m for m in lists) == 1) for l in lists]

def by_size():
    (name, f), l = R.choice([b for b in BY.items() if b[0] != 'EvenQ']), numbers(1)
    n, place, up = R.randint(0, len(l)), R.choice([i for i in range(-len(l), len(l) + 1) if i]), sorted(l)
    yield f'{{TakeLargest({text(l)},{n}),TakeSmallest({text(l)},{n})}}', [up[::-1][:n], up[:n]]
    yield f'{{RankedMax({text(l)},{place}),RankedMin({text(l)},{place})}}', [up[::-1][place - (place > 0)], up[place - (place > 0)]]
    yield f'{{MaximalBy({text(l)},{name}),MinimalBy({text(l)},{name})}}', [[x for x in l if f(x) == max(map(f, l))], [x for x in l if f(x) == min(map(f, l))]]
    yield f'{{PositionLargest({text(l)}),PositionSmallest({text(l)})}}', [[i + 1 for i, x in enumerate(l) if x == max(l)], [i + 1 for i, x in enumerate(l) if x == min(l)]]
    often = sorted(each_once(l), key=lambda x: -l.count(x))
    yield f'{{Commonest({text(l)}),Commonest({text(l)},UpTo({n}))}}', [[x for x in often if l.count(x) == l.count(often[0])], often[:n]]
    y, r, many = Fraction(R.randint(-9, 11), 2), R.randint(0, 4), R.randint(1, 5)
    near = sorted(range(len(l)), key=lambda i: abs(y - l[i]))
    yield f'{{Nearest({text(l)},{y}),Nearest({text(l)}->"Index",{y},{{{many},{r}}})}}', [[x for x in l if abs(y - x) == abs(y - l[near[0]])], [i + 1 for i in near if abs(y - l[i]) <= r][:many]]
    yield f'Round(10^9*N(Entropy({text(l)})))', round(10 ** 9 * sum(l.count(x) / len(l) * math.log(len(l) / l.count(x)) for x in set(l)))

def by_their_keys():
    a, maps, wanted = association(), associations(1, 4, 4), R.choices('abcdefgh', k=R.randint(0, 4))
    yield f'{{KeySort({text(a)}),KeyValueMap(List,{text(a)}),Lookup({text(a)},{text(wanted)},0)}}', [dict(sorted(a.items())), [[k, v] for k, v in a.items()], [a.get(k, 0) for k in wanted]]
    keys = each_once(k for m in maps for k in m)
    yield f'Merge({text(maps)},Total)', {k: sum(m.get(k, 0) for m in maps) for k in keys}
    yield f'KeyUnion({text(maps)},0&)', [{k: m.get(k, 0) for k in keys} for m in maps]
    yield f'KeyIntersection({text(maps)})', [{k: m[k] for k in maps[0] if all(k in n for n in maps)} for m in maps]
    yield f'KeyComplement({text(maps)})', {k: v for k, v in maps[0].items() if not any(k in m for m in maps[1:])}
    left, right = ([{'k': R.randint(0, 3), name: i} for i in range(R.randint(1, 4))] for name in 'uv')
    for how in ('Inner', 'Left'):
        rows = [row for r in left for row in ([{**r, 'v': s['v']} for s in right if s['k'] == r['k']] or ([{**r, 'v': 'Missing(Unmatched)'}] if how == 'Left' else []))]
        yield f'JoinAcross({text(left)},{text(right)},k,"{how}")', rows

def in_runs():
    l, pattern, overlaps = numbers(0, 9, -1, 3), R.choice(list(RUNS)), R.choice(['False', 'True', 'All'])
    found, alone = runs(l, pattern, overlaps), runs(l, pattern, 'False')
    yield f'{{SequenceCases({text(l)},{pattern},Overlaps->{overlaps}),SequencePosition({text(l)},{pattern},Overlaps->{overlaps}),SequenceCount({text(l)},{pattern})}}', [[l[i:j] for i, j in found], [[i + 1, j] for i, j in found], len(alone)]
    between = [l[i:j] for i, j in zip([0] + [j for _, j in alone], [i for i, _ in alone] + [len(l)])]
    replaced = [x for part in between for x in ['z', *part]][1:]
    yield f'{{SequenceReplace({text(l)},({pattern})->z),SequenceSplit({text(l)},{pattern})}}', [replaced, [part for part in between if part] if l else [[]]]
    l, pattern = numbers(0, 7, 0, 3), R.choice(list(RUNS)[:3])
    for overlaps in (False, True):
        found = subsets(l, pattern, overlaps)
        yield f'{{SubsetCases({text(l)},{pattern},Overlaps->{overlaps}),SubsetPosition({text(l)},{pattern},Overlaps->{overlaps}),SubsetCount({text(l)},{pattern},Overlaps->{overlaps})}}', [[[l[i] for i in s] for s in found], [[i + 1 for i in s] for s in found], len(found)]
    l, a, b, step = numbers(0, 6), R.randint(0, 3), R.randint(0, 6), R.randint(1, 3)
    some = lambda lengths: [l[i:i + m] for m in lengths for i in (range(len(l) - m + 1) if m else [0])]
    yield f'{{Subsequences({text(l)}),Subsequences({text(l)},{{{a},{b},{step}}})}}', [some(range(len(l) + 1)), some(range(a, min(b, len(l)) + 1, step))]
    block = numbers(1, 3); l = block * R.randint(1, 4)
    yield f'FindRepeat({text(l)})', next(l[:p] for p in range(1, len(l) + 1) if all(x == l[i % p] for i, x in enumerate(l)))
    l = numbers(0, 4) + numbers(1, 3) * R.randint(2, 4); best = (len(l), 0)
    for p in range(1, len(l) // 2 + 1):
        times = 1
        while (times + 1) * p <= len(l) and l[len(l) - (times + 1) * p:][:p] == l[-p:]: times += 1
        if times > 1 and len(l) - times * p < best[0]: best = (len(l) - times * p, p)
    yield f'FindTransientRepeat({text(l)},2)', [l[:best[0]], l[best[0]:][:best[1]]]

def in_pieces():
    l, n, step = numbers(), R.randint(1, 4), R.randint(1, 3)
    yield f'{{BlockMap(Total,{text(l)},{n},{step}),TakeDrop({text(l)},{min(n, len(l))}),Downsample({text(l)},{n},{step})}}', [[sum(l[i:i + n]) for i in range(0, len(l) - n + 1, step)], [l[:n], l[n:]], l[step - 1::n]]
    i, j, asked, pieces = 0, len(l), [], []
    while len(asked) < 4:
        m, way = R.randint(0, j - i), R.randrange(4)
        if way == 1: asked.append(-m); pieces.append(l[j - m:j]); j -= m; continue
        asked.append([m, 0, f'UpTo({m + 2})', 'All'][way]); m = [m, 0, min(m + 2, j - i), j - i][way]; pieces.append(l[i:i + m]); i += m
    yield f'TakeList({text(l)},{text(asked)})', pieces
    marks, bound, most = [R.randint(0, 1) for _ in l], R.randint(-2, 3), R.randint(0, 3)
    long = next((i for i, x in enumerate(l) if x >= bound), len(l)); small = [i for i, x in enumerate(l) if x < bound][:most]
    yield f'{{Pick({text(l)},{text(marks)},1),TakeWhile({text(l)},(#<{bound})&),LengthWhile({text(l)},(#<{bound})&),Discard({text(l)},(#<{bound})&,{most})}}', [[x for x, m in zip(l, marks) if m], l[:long], long, [x for i, x in enumerate(l) if i not in small]]
    gone, left, kept = each_once(numbers(0, 3)), {}, []
    for x in l:
        left[x] = left.get(x, 0) + 1
        if x not in gone or left[x] > most: kept.append(x)
    yield f'{{DeleteElements({text(l)},{text(gone)}),DeleteElements({text(l)},{most}->{text(gone)})}}', [[x for x in l if x not in gone], kept]

def longer_and_anew():
    l, m, n, how = numbers(1, 6), R.randint(0, 5), R.randint(0, 5), R.choice(['"Periodic"', '"Reflected"', '"Reversed"', '"Fixed"'])
    around = lambda row: [beyond(row, i, how) for i in range(-m, len(row) + n)]
    wide = R.randint(1, 4); rows = [numbers(wide, wide) for _ in range(R.randint(1, 4))]
    yield f'ArrayPad({text(l)},{{{m},{n}}},{how})', around(l)
    yield f'ArrayPad({text(rows)},{{{m},{n}}},{how})', around([around(row) for row in rows])
    yield f'ArrayPad({text(rows)},{{{m},{n}}},x)', [['x'] * (m + wide + n)] * m + [['x'] * m + row + ['x'] * n for row in rows] + [['x'] * (m + wide + n)] * n
    before = R.randint(0, 3)
    yield f'{{MovingMap(Total,{text(l)},{before}),Upsample({text(l)},{before + 2},{before + 1})}}', [[sum(l[i - before:i + 1]) for i in range(before, len(l))], [y for x in l for y in [0] * before + [x, 0]]]
    a, b, n = R.randint(-5, 5), R.randint(-5, 5), R.randint(1, 6)
    yield f'Subdivide({a},{b},{n})', [a + Fraction(b - a, n) * i for i in range(n + 1)]
    a, b, q = Fraction(R.randint(1, 5), R.randint(1, 3)), Fraction(R.randint(1, 60), R.randint(1, 3)), R.choice([Fraction(2), Fraction(3), Fraction(1, 2), Fraction(3, 2), Fraction(-2)])
    steps = [a * q ** i for i in range(60)]
    yield f'PowerRange({a},{b},{q})', [x for x in steps if (abs(x) <= b if abs(q) > 1 else abs(x) >= b)]
    y, by = R.randint(0, 500), numbers(0, 5, 1, 9); rest, quotients = y, []
    for d in by: quotients.append(rest // d); rest %= d
    yield f'FoldPairList(QuotientRemainder,{y},{text(by)})', quotients
    into, x = {0: [0, 1], 1: [R.randint(0, 2)], 2: R.choice([[], [1, 2]])}, numbers(1, 3, 0, 2)
    rows = [x]
    for _ in range(R.randint(0, 5)): rows.append([y for x in rows[-1] for y in into[x]])
    yield f'SubstitutionSystem({text(into).replace("<|", "{").replace("|>", "}")},{text(x)},{len(rows) - 1})', rows

if __name__ == '__main__':
    kinds = [by_what_they_are, by_size, by_their_keys, in_runs, in_pieces, longer_and_anew]
    table = '\n\n'.join('\n'.join(f'{asked}\t{text(value)}' for kind in kinds for asked, value in kind()) for _ in range(25)) + '\n'
    pathlib.Path('symbloo/structures/second.txt').write_text(table, encoding='utf-8', newline='\n')
    print(sum(map(bool, table.split('\n'))), 'lines,', len(table) // 1024, 'KB')
