# Writes symbloo/structures/reference.txt, from the top folder: the inputs in tools/structures_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/structures_table.py FOLDER
import pathlib, random, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p

def atom(): return pick(['1', '2', '3', '4', '5', '-1', '0', 'a', 'b', 'c', 'x', '1/2', '2', '3', '"s"', '-2'])
def number(): return pick([str(R.randint(-9, 9)), str(R.randint(0, 5)), f'{R.randint(-9, 9)}/{R.randint(2, 5)}'])
def listed(xs): return '{' + ','.join(map(str, xs)) + '}'
def flat(low=0, high=7, of=atom): return listed(of() for _ in range(R.randint(low, high)))
def array(m, n, of=atom): return listed(listed(of() for _ in range(n)) for _ in range(m))
def key(): return pick(['a', 'b', 'c', 'd', '1', '2', '3', '"k"', '"m"', 'x'])
def small(a=-4, b=5): return R.randint(a, b)
def rules(low=0, high=5, of=atom, keys=key, signs=('->', '->', '->', '->', ':>')): return [f'{k}{pick(signs)}{of()}' for k in dict.fromkeys(keys() for _ in range(R.randint(low, high)))]
def assoc(low=0, high=5, of=atom, signs=('->', '->', '->', '->', ':>')): return '<|' + ','.join(rules(low, high, of, signs=signs)) + '|>'
def plain(low=0, high=5, of=atom): return assoc(low, high, of, ['->'])
def nested(): return plain(1, 3, lambda: pick([atom, lambda: flat(1, 3), lambda: plain(1, 2)])())
def alike():
    """Two associations with the same keys: what a key has that is only in one of them is lost in the Merge of Symja 3.2.0."""
    keys = list(dict.fromkeys(key() for _ in range(3)))
    return listed('<|' + ','.join(f'{k}->{atom()}' for k in keys) + '|>' for _ in range(2))
def test(): return pick(['EvenQ', 'OddQ', 'IntegerQ', '(#>1&)', '(#<3&)', 'Positive', 'PrimeQ', '(#==2&)'])
def function(): return pick(['f', 'f', '(#^2&)', '(#+1&)', '({#}&)', 'Head', 'Abs'])

def associations():
    a = lambda: assoc()
    return pick([
        lambda: f'{pick(["Keys", "Values", "Normal", "Length", "KeySort", "AssociationQ", "Reverse", "First", "Last", "Rest", "Most"])}({assoc(1)})', lambda: f'{a()}[{key()}]', lambda: f'{nested()}[[{pick([small(1, 3), "Key(" + key() + ")", key(), chr(34) + "k" + chr(34)])}]]',
        lambda: f'Lookup({a()},{pick([key(), listed([key(), key()])])}{pick(["", ",0", ",z"])})', lambda: f'{pick(["KeyExistsQ", "KeyTake", "KeyDrop"])}({a()},{key()})', lambda: f'{pick(["KeyTake", "KeyDrop"])}({a()},{listed([key(), key()])})', lambda: f'KeySelect({a()},{pick(["IntegerQ", "(#>1&)", "StringQ"])})',
        lambda: f'Merge({alike()},{pick(["Identity", "f", "First", "Length"])})', lambda: f'Join({a()},{a()})', lambda: f'{pick(["Append", "Prepend"])}({assoc(0, 3)},{pick(["y->" + atom(), "{y->" + atom() + ",z->" + atom() + "}"])})', lambda: f'Map({function()},{plain()})',
        lambda: f'Select({assoc(of=number)},{test()})', lambda: f'Sort({a()}{pick(["", "", ",Greater", ",Less"])})' if chance(.5) else f'Sort({assoc(of=number)}{pick(["", ",Greater", ",Less"])})', lambda: f'Total({assoc(1, of=number)})', lambda: f'{pick(["Take", "Drop"])}({assoc(2)},{pick([1, -1, 2, "{1}", "{1,2}", "{-1}"])})',
        lambda: f'{pick(["Cases", "Count"])}({a()},{pick(["_Integer", "_Symbol", "2", "a", "_"])})', lambda: f'Position({nested()},{pick(["_Integer", "2", "a", "1"])})', lambda: f'AssociationMap({function()},{flat(0, 4, key)})', lambda: f'AssociationThread({flat(3, 3, key)},{flat(3, 3)})',
        lambda: f'KeySort(GroupBy({flat(1, 7, number)},{pick(["EvenQ", "Abs", "Sign", "(Mod(#,3)&)"])}{pick(["", "", ",Total", ",Length"])}))', lambda: f'KeySort(GroupBy({array(R.randint(1, 5), 2)},{pick(["First", "Last", "First->Last"])}))', lambda: f'KeySort(Counts({flat(0, 8)}))', lambda: f'{assoc(1, of=number)}+{pick([number(), "x"])}',
        lambda: f'Delete({plain(1, 4)},{pick([1, "Key(" + key() + ")", -1])})', lambda: f'Insert({assoc(1, 4)},z->{atom()},1)', lambda: f'MapAt(f,{nested()},{pick([1, -1, "Key(" + key() + ")"])})', lambda: f'Level({nested()},{pick(["{1}", "{-1}"])})'])()
def sessions():
    s, new = pick('pqrs') + str(R.randint(10 ** 5, 10 ** 6)), list('tuvwyz')
    lines = [f'{s}={assoc(0, 3)};']
    for _ in range(R.randint(1, 4)):
        k = key()
        lines.append(pick([lambda: f'{s}[{k}]={atom()};', lambda: f'AssociateTo({s},{k}->{atom()});', lambda: f'{pick(["AppendTo", "PrependTo"])}({s},{new.pop()}->{atom()});', lambda: f'{s}[{k}]'])())
    return lines + [s]

def position(sizes): return listed(R.randint(1, n) for n in sizes)
def kept(of):
    """Something else than 0: Symja 3.2.0 loses its way in an array that is told to keep a 0."""
    while True:
        x = of()
        if x.split('/')[0] != '0': return x
def sparse(sizes, many=None, of=number):
    usual = pick(['', '', '', '', f',{number()}'])
    return f'SparseArray({listed(f"{position(sizes)}->{kept(of)}" for _ in range(R.randint(1, 5) if many is None else many))},{listed(sizes)}{usual})'
def sparse_arrays():
    m, n, p = (R.randint(1, 4) for _ in range(3))
    of = pick([number, number, atom])
    s = lambda *z: sparse(z or (m, n), of=of)
    part = lambda k: pick([R.randint(1, k), R.randint(1, k), 'All', f'1;;{R.randint(1, k)}', f'{{{R.randint(1, k)},{R.randint(1, k)}}}', -1])
    return pick([
        lambda: f'Normal({s()})', lambda: f'ArrayRules({s()})', lambda: f'{pick(["Dimensions", "Length"])}({s()})', s, lambda: f'Normal({s()}[[{part(m)}]])', lambda: f'Normal({s()}[[{part(m)},{part(n)}]])', lambda: f'Normal({s()}+{s()})', lambda: f'Normal({pick([2, -1, "x", "1/2"])}*{s()})',
        lambda: f'Normal({s()}*{s()})', lambda: f'Normal({sparse((m, n))}.{sparse((n, p))})', lambda: f'Normal({sparse((m, n))}.{sparse((n,))})', lambda: f'Normal(Transpose({s()}))', lambda: f'Normal(Total({s()}))', lambda: f'Normal(SparseArray({array(m, n, of)}))', lambda: f'ArrayRules({array(m, n, lambda: pick(["0", "0", of()]))})',
        lambda: f'Normal(SparseArray({{{{i_,i_}}->{kept(number)},{{i_,j_}}/;j==i+1->{kept(number)}}},{{{m + 1},{n + 1}}}))', lambda: f'Normal(SparseArray({listed(f"{R.randint(1, 8)}->{kept(of)}" for _ in range(3))}))', lambda: f'Normal({s()}+{number()})',
        lambda: f'Normal({pick(["Rest", "Most"])}({sparse((m + 1, n))}))', lambda: f'Normal({pick(["First", "Last"])}({s()}))', lambda: f'Normal({pick(["Take", "Drop"])}({sparse((m + 1, n))},1))', lambda: f'{s(5)}', lambda: f'Normal(Abs({sparse((m, n))}))'])()

def splitting():
    n = lambda low=1, high=8: flat(low, high, lambda: pick(['1', '2', '3', 'a', 'b', '4', '-1', '2', '3']))
    w = lambda low=1, high=8: flat(low, high, lambda: str(small(-5, 6)))
    return pick([
        lambda: f'{pick(["Gather", "Split", "CountDistinct", "DuplicateFreeQ", "Commonest", "ReverseSort", "NumericalSort"])}({n(0)})', lambda: f'Gather({w()},(Abs(#1-#2)<2&))', lambda: f'Split({w()},{pick(["Less", "Greater", "(#1==#2+1&)", "LessEqual"])})', lambda: f'{pick(["GatherBy", "SplitBy"])}({w()},{pick(["EvenQ", "Abs", "Sign", "{EvenQ,Abs}"])})',
        lambda: f'Pick({n(4, 4)},{flat(4, 4, lambda: pick(["True", "False"]))})', lambda: f'Pick({n(5, 5)},{flat(5, 5, lambda: pick("0123"))},{pick(["1", "0|2", "_?EvenQ", "Except(1)"])})', lambda: f'Pick({array(2, 3)},{array(2, 3, lambda: pick("01"))},1)', lambda: f'SelectFirst({w()},{test()}{pick(["", ",z"])})', lambda: f'{pick(["TakeWhile", "LengthWhile"])}({w()},{test()})',
        lambda: f'{pick(["TakeLargest", "TakeSmallest"])}({w(3, 8)},{R.randint(1, 3)})', lambda: f'{pick(["TakeLargestBy", "TakeSmallestBy"])}({flat(3, 8, lambda: str(R.randint(1, 30)))},{pick(["(Mod(#,7)&)", "Identity", "Minus"])},{R.randint(1, 3)})',
        lambda: f'{pick(["RankedMax", "RankedMin"])}({flat(3, 7, number)},{pick([1, 2, 3, -1, -2])})', lambda: f'DeleteDuplicatesBy({w()},{pick(["Abs", "EvenQ", "Sign"])})', lambda: f'TakeList({n(5, 8)},{pick(["{2,3}", "{1,-2}", "{2,All}", "{UpTo(3),All}", "{1,1,1}"])})', lambda: f'Catenate({listed([n(0, 3), n(0, 3)])})', lambda: f'Commonest({n()},{R.randint(1, 3)})',
        lambda: f'{pick(["FirstCase", "FirstPosition"])}({n()},{pick(["_Integer", "2", "a", "_Symbol"])}{pick(["", ",z"])})', lambda: f'FlattenAt({flat(3, 5, lambda: pick([atom(), flat(0, 3), "f(a,b)"]))},{pick([1, 2, -1, "{{1},{2}}"])})', lambda: f'Entropy({pick(["", "2,"])}{n()})', lambda: f'NumericalOrder({number()},{number()})', lambda: f'DeleteMissing({flat(2, 5, lambda: pick([atom(), "Missing()"]))})'])()
def runs():
    n = lambda low=2, high=9: flat(low, high, lambda: pick(['1', '2', '3', 'a', 'b', '2', 'a']))
    p = lambda: pick(['{a,_}', '{1,2}', '{_Integer,_Integer}', '{x_,x_}', '{a}', '{2}', '{__Symbol}', '{_,_,_}', '{x_,y_}/;x===y'])
    r = lambda: pick(['{a,x_}:>x', '{2}->q', '{x_,x_}:>{x}', '{__Integer}->w', '{a,b}->c'])
    return pick([lambda: f'SequenceCases({n()},{pick([p(), p(), r()])}{pick(["", ",Overlaps->True"])})', lambda: f'SequencePosition({n()},{p()}{pick(["", ",Overlaps->False"])})', lambda: f'SequenceCount({n()},{p()})', lambda: f'SequenceReplace({n()},{r()}{pick(["", ",1"])})', lambda: f'SequenceSplit({n()},{pick([p(), r()])})',
                 lambda: f'SubsetReplace({n(2, 5)},{pick(["{1,2}->q", "{a,x_Integer}:>g(x)", "{2}->z"])})'])()
def shapes():
    return pick([lambda: f'Subdivide({pick([number(), number() + "," + number() + ",", "a,b,"]).rstrip(",")},{R.randint(1, 5)})', lambda: f'PowerRange({pick([1, 2, 3, "1/2"])},{R.randint(5, 300)},{pick([2, 3, 10, "3/2"])})',
                 lambda: f'Groupings({pick([2, 3, 4, "{a,b,c}", "{a,b,c,d}"])},{pick([2, 3])})'])()

KINDS = [(associations, 600), (sparse_arrays, 460), (splitting, 600), (runs, 300), (shapes, 120)]

# Symja 3.2.0 has no answer to these two, but an exception.
FAILING = ['Normal(Drop(SparseArray({{1,1}->4,{5,2}->-1,{3,2}->-6/2,{1,2}->5,{4,1}->5},{5,2},4),1))', 'Normal(x*SparseArray({{3,2}->2,{3,3}->5,{2,2}->1},{3,4},2))']

def inputs():
    lines = pathlib.Path('tools/structures_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    known = set(lines)
    for kind, many in KINDS:
        seen = set()
        while len(seen) < many:
            x = kind()
            if x not in known: seen.add(x)
        lines += [''] + sorted(seen.difference(FAILING))
    for _ in range(80): lines += [''] + sessions()
    return lines

if __name__ == '__main__': write_table(inputs(), 'symbloo/structures/reference.txt', sys.argv[1])
