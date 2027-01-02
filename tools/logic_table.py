# Writes symbloo/logic/reference.txt, from the top folder: the inputs in tools/logic_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/logic_table.py FOLDER
import pathlib, random, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p

def formula(names, depth):
    if depth == 0 or chance(.12): return pick(names) if chance(.7) else '!' + pick(names)
    f = lambda: formula(names, depth - 1)
    return pick([lambda: f'({f()}&&{f()})', lambda: f'({f()}||{f()})', lambda: f'({f()}&&{f()}&&{f()})', lambda: f'({f()}||{f()}||{f()})', lambda: f'!({f()})', lambda: f'Xor({f()},{f()})', lambda: f'Implies({f()},{f()})', lambda: f'Equivalent({f()},{f()})', lambda: f'Nand({f()},{f()})', lambda: f'Nor({f()},{f()})'])()
def letters(n): return list('pqrstu')[:n]
def forms():
    """Symja 3.2.0 counts wrongly where a letter does not occur, and its other normal forms are not as short as those of the newest version."""
    n = R.randint(2, 4); f = formula(letters(n), R.randint(1, 3)); v = '{' + ','.join(x for x in letters(n) if x in f) + '}'
    return pick([lambda: f'BooleanMinimize({f}{pick(["", "", ",\"CNF\""])})', lambda: f'TautologyQ({f})', lambda: f'SatisfiableQ({f})', lambda: f'BooleanTable({f},{v})', lambda: f'BooleanVariables({f})'])()
def connectives():
    some = lambda: ','.join(pick(['True', 'False', 'a', 'b', 'c', 'a', '!a', 'a&&b', 'x>1', '1<2']) for _ in range(R.randint(0, 5)))
    return pick([lambda: f'{pick(["Xor", "Nand", "Nor", "Equivalent", "Xor", "Equivalent"])}({some()})', lambda: f'Implies({pick(["True", "False", "a", "!a", "a||b"])},{pick(["True", "False", "a", "b", "Implies(b,c)"])})'])()
def functions():
    n = R.randint(1, 4); v = '{' + ','.join(letters(n)) + '}'; rows = lambda: '{' + ','.join('{' + ','.join(str(R.randint(0, 1)) for _ in range(n)) + '}' for _ in range(R.randint(1, 4))) + '}'
    return pick([lambda: f'BooleanFunction({R.randrange(2 ** 2 ** n)},{v})', lambda: f'BooleanMinterms({pick([R.randrange(2 ** n), rows(), rows()])},{v})', lambda: f'BooleanMaxterms({pick([R.randrange(2 ** n), rows(), rows()])},{v})', lambda: f'BooleanTable(BooleanFunction({R.randrange(2 ** 2 ** n)},{n}))'])()
def sets():
    some = lambda: '{' + ','.join(pick('1234ab') for _ in range(R.randint(0, 5))) + '}'
    return pick([lambda: f'{pick(["ContainsAll", "ContainsAny", "ContainsNone", "ContainsOnly", "ContainsExactly", "SubsetQ", "IntersectingQ", "DisjointQ"])}({some()},{some()})', lambda: f'{pick(["AllTrue", "AnyTrue", "NoneTrue"])}({some()},{pick(["EvenQ", "IntegerQ", "(#>2&)", "(#==a&)"])})', lambda: f'Between({pick(["2", "3", "Pi"])},{{{R.randint(-3, 4)},{R.randint(-3, 6)}}})', lambda: f'MinMax({some()}{pick(["", "", ",1", ",{1,2}"])})'])()
def sides():
    a, b = pick(['x', '2*x+1', 'a*x', 'x/3']), pick(['3', 'y', '5-x', '-1'])
    return f'{pick(["AddSides", "SubtractSides", "MultiplySides"])}({a}=={b},{pick(["2", "-3", "x", "a", "1/2"])})'

if __name__ == '__main__':
    given = [s.split('\n') for s in pathlib.Path('tools/logic_inputs.txt').read_text(encoding='utf-8').strip().split('\n\n')]
    made = [[f()] for f, n in ((forms, 1000), (connectives, 250), (functions, 250), (sets, 250), (sides, 60)) for _ in range(n)]
    # Symja 3.2.0 fails where a part of some logic is always true or never.
    write_table([x for lines in given + made for x in lines + ['']][:-1], 'symbloo/logic/reference.txt', sys.argv[1], leave_out=True)
