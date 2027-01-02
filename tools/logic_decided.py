"""Writes symbloo/logic/decided.txt: questions about real and whole numbers with quantifiers, and what z3 says, which decides them by methods of its own.

    pip install z3-solver==5.5.0.0
    python3 tools/logic_decided.py

A line is the question, a tab, and True or False. Where a letter is free in it the question is for one value of it: what `Resolve` says of the letter has to hold for that value, or not. The random numbers are fixed.
"""
import pathlib, random
import z3

R = random.Random(20270102)
OUT = pathlib.Path(__file__).parent.parent / 'symbloo/logic/decided.txt'
# Curves and surfaces with corners, double points, and lines on which a coefficient is 0
PLANE = ['x^2+y^2-1', 'x*y-1', 'y^2-x^3', 'y^2-x^3-x^2', 'y^2-x^3+x^2', 'x^2+y^2', 'x^2-2*y^2', 'x^3+y^3-3*x*y', 'y-x^2', 'x^2*y^2-1', 'x^2*y-y+1', 'x*y^2-x-1', 'x^4+y^4-1', 'x-y^3', 'x^2*y^2+y^2-2*x*y', 'y^3-3*y-x', 'x^3-y^2+1']
SPACE = ['x*z-y', 'x*z^2+y*z-x', 'x^2+y^2+z^2-1', 'x*y*z-1', 'z^2-x*y', 'x*z+y*z-x*y', 'z^2-x^2-y^2', 'x^2*z-y^2', 'x^2*z+y^2*z-x*y', 'x^2*z+y^2*z-z+x-y', 'z^3-x*z-y', 'x*z^2-y', 'x^2+y^2*z', 'z^2+x*z+y']


def term(letters, degree):
    """A number and some letters."""
    return [R.choice([-3, -2, -1, 1, 2, 3]), *(R.choice(letters) for _ in range(R.randint(0, degree)))]


def known(text, letters):
    """One of the polynomials above with its letters in another order, as such terms."""
    to, terms = dict(zip('xyz', R.sample(letters, len(letters)))), []
    for part in text.replace('-', '+-').split('+'):
        number, rest = -1 if part.startswith('-') else 1, []
        for factor in part.lstrip('-').split('*'):
            base, _, power = factor.partition('^')
            if base.isdigit(): number *= int(base)
            else: rest += [to[base]] * int(power or 1)
        terms.append([number, *rest])
    return terms


def real(letters, degree):
    """Two sides, and how they are compared."""
    some = PLANE if len(letters) == 2 else SPACE
    terms = known(R.choice(some), letters) if len(letters) > 1 and R.random() < 0.5 else [term(letters, degree) for _ in range(R.randint(1, 4))]
    return 'compare', terms, 0, R.choice(['<', '<=', '>', '>=', '==', '!=']), R.choice([0, 0, 0, 1, -1, 2])


def whole(letters):
    terms = [[R.randint(-5, 5), x] for x in letters if R.random() < 0.75] + [[R.randint(-9, 9)]]
    by = R.randint(2, 7) if R.random() < 0.4 else 0
    return 'compare', terms, by, R.choice(['<', '<=', '>', '>=', '==', '!=']), R.randint(0, by - 1) if by else R.randint(-5, 5)


def logic(atom, n):
    if n == 1: return ('not', atom()) if R.random() < 0.1 else atom()
    m = R.randint(1, n - 1)
    return R.choice(['and', 'and', 'and', 'or', 'or', 'implies', 'same']), logic(atom, m), logic(atom, n - m)


def asked(letters, body):
    """Each of the letters asked for, for one value or for all."""
    for x in R.sample(letters, len(letters)): body = (R.choice(['exists', 'for all']), x, body)
    return body


def text(t, at):
    """As it is typed. `at` has numbers for letters."""
    kind, *a = t
    if kind == 'compare':
        terms, by, how, c = a
        s = '+'.join('*'.join([f'({n})', *(at.get(x, x) for x in rest)]) for n, *rest in terms)
        return f'{f"Mod({s},{by})" if by else s}{how}({c})'
    if kind in ('exists', 'for all'): return f'{"Exists" if kind == "exists" else "ForAll"}({a[0]},{text(a[1], at)})'
    a = [text(b, at) for b in a]
    return {'not': '!({0})', 'and': '({0}&&{1})', 'or': '({0}||{1})', 'implies': 'Implies({0},{1})', 'same': 'Equivalent({0},{1})'}[kind].format(*a)


def meant(t, letters, new):
    """The same for z3. `new` makes a letter."""
    kind, *a = t
    if kind == 'compare':
        terms, by, how, c = a
        s = z3.Sum([z3.Product([z3.IntVal(n) if new is z3.Int else z3.RealVal(n), *(letters[x] for x in rest)]) for n, *rest in terms])
        s = s % by if by else s
        return {'<': s < c, '<=': s <= c, '>': s > c, '>=': s >= c, '==': s == c, '!=': s != c}[how]
    if kind in ('exists', 'for all'):
        x = new(f'{a[0]}{len(letters)}')
        return (z3.Exists if kind == 'exists' else z3.ForAll)([x], meant(a[1], letters | {a[0]: x}, new))
    a = [meant(b, letters, new) for b in a]
    return {'not': z3.Not, 'and': z3.And, 'or': z3.Or, 'implies': z3.Implies, 'same': lambda x, y: x == y}[kind](*a)


def decided(t, letters, new):
    s = z3.Solver()
    s.set('timeout', 3000)
    s.add(meant(t, letters, new))
    return {'sat': 'True', 'unsat': 'False'}.get(str(s.check()))


def main():
    lines = []
    def add(question, answer):
        if answer: lines.append(f'{question}\t{answer}')
    for _ in range(600):
        letters = R.choice([['x'], ['x', 'y'], ['x', 'y'], ['x', 'y', 'z']])
        t = asked(letters, logic(lambda: real(letters, 5 - len(letters)), R.randint(1, 4)))
        add(f'Resolve({text(t, {})},Reals)', decided(t, {}, z3.Real))
    for _ in range(500):
        letters = ['x', 'y', 'z'][:R.randint(1, 3)]
        t = asked(letters, logic(lambda: whole(letters), R.randint(1, 4)))
        add(f'Resolve({text(t, {})},Integers)', decided(t, {}, z3.Int))
    for i in range(300):
        over, new = ('Reals', z3.Real) if i % 2 else ('Integers', z3.Int)
        letters = ['x', 'y', 'z'][:R.randint(2, 3) if i % 2 else 2]
        t = asked(letters[1:], logic((lambda: real(letters, 2)) if i % 2 else (lambda: whole(letters)), R.randint(1, 3)))
        for n in R.sample(range(-6, 7), 2):
            add(f'Resolve({text(t, {})},{over})/.x->({n})', decided(t, {'x': z3.RealVal(n) if i % 2 else z3.IntVal(n)}, new))
    OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(len(lines), 'questions')


if __name__ == '__main__': main()
