# Writes symbloo/assume/reference.txt, from the top folder: the inputs in tools/assume_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it.
# What it needs too long for is left out. It needs Java and a folder with the jars of Symja, see forms_table.py:   python tools/assume_table.py FOLDER
import pathlib, random, sys
from forms_table import Symja

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p
REALS, WHOLES = ['x', 'y', 'a', 'b'], ['n', 'm', 'k']

def number(most=4): return pick([str(R.randint(-most, most)), str(R.randint(-most, most)), f'{pick(["", "-"])}{R.randint(1, 5)}/{R.randint(2, 3)}'])
def between(x):
    low = R.randint(-3, 2)
    return f'{low}{pick(["<", "<="])}{x}{pick(["<", "<="])}{low + R.randint(1, 3)}'
def about(x):
    """Something that is assumed about a letter."""
    if x in WHOLES: return pick([f'Element({x},Integers)', f'Element({x},Integers)', f'Element({x},Integers)&&{x}>0', f'Element({x}/2,Integers)', f'Element(({x}-1)/2,Integers)', f'Element(({x}+1)/2,Integers)'])
    return pick([f'{x}>0', f'{x}>0', f'{x}<0', f'{x}>=0', f'{x}<=0', f'{x}>{R.randint(1, 3)}', f'{x}<{-R.randint(1, 3)}', between(x), between(x), f'Element({x},Reals)', f'Element({x},Reals)&&{x}!=0', f'{x}=={number()}'])
def assumed(letters):
    parts = [about(x) for x in letters]
    if len(letters) > 1 and letters[1] in REALS and chance(.3): parts.append(pick([f'{letters[0]}>{letters[1]}', f'{letters[0]}+{letters[1]}>0', f'{letters[0]}*{letters[1]}>0']))
    return '&&'.join(parts)
def some(letters, most=2): return R.sample(letters, R.randint(1, most))
def signed(parts): return '+'.join(parts).replace('+-', '-')
def linear(x): return pick([x, x, f'-{x}', f'2*{x}', f'{x}+{R.randint(1, 3)}', f'{x}-{R.randint(1, 3)}', f'{R.randint(1, 3)}-{x}', f'2*{x}-1'])
def polynomial(ls): return pick([lambda: linear(pick(ls)), lambda: linear(pick(ls)), lambda: '*'.join(ls), lambda: signed([pick(['', '2*', '-']) + x for x in ls]), lambda: f'{pick(ls)}^{R.randint(2, 4)}', lambda: f'{pick(ls)}^2{pick(["-1", "+1", "-4"])}', lambda: f'{pick(ls)}/{pick(ls)}^2'])()
def call(head, inside): return f'{pick(head.split())}({inside})'

def sizes():
    ls = some(REALS)
    u = lambda: polynomial(ls)
    t = lambda: pick([lambda: call('Abs Abs Sign Arg', u()), lambda: f'Sqrt(({u()})^2)', lambda: call('UnitStep Re Im Conjugate', u()), lambda: f'Max({u()},{number()})', lambda: f'Min({u()},{u()})', lambda: call('Floor Ceiling Round', linear(pick(ls))), lambda: f'(({u()})^2)^(1/4)', lambda: f'Sqrt({pick(ls)}^2*({u()}))', lambda: f'Log(Abs({u()}))'])()
    return f'Refine({pick([t, t, lambda: t() + "+" + t(), lambda: t() + "*" + t()])()},{assumed(ls)})'
def orders():
    ls = some(REALS)
    return f'Refine({polynomial(ls)}{pick([">", "<", ">=", "<=", "==", "!="])}{pick([number(), "0", "0", linear(pick(ls))])},{assumed(ls)})'
def roots():
    ls = some(REALS, 3)
    x, product = ls[0], '*'.join(ls)
    return f'Refine({pick([f"Sqrt({product})", f"({product})^(1/3)", f"Log({product})", f"Sqrt({x}^2*{ls[-1]})", f"({x}^{R.randint(2, 4)})^(1/{R.randint(2, 4)})", f"Log({x}^{R.randint(2, 3)})", f"({x}^{R.randint(2, 3)})^c", f"Sqrt({x})*Sqrt({ls[-1]})"])},{assumed(ls)})'
def angles():
    ls = some(WHOLES)
    turn = signed([f'{pick(["", "", "2*", "3*", "-", "1/2*"])}{n}*Pi' for n in ls] + ([pick(['x', '-x', 'Pi/2', 'Pi', 'Pi/4'])] if chance(.7) else []))
    return f'Refine({pick([lambda: call("Sin Cos Sin Cos Tan Cot Sec", turn), lambda: call("Sin Cos", turn), lambda: f"(-1)^({signed([pick(["", "2*", "3*"]) + n for n in ls])})", lambda: f"E^(I*({turn}))"])()},{assumed(ls)})'
def wholes():
    ls = some(WHOLES)
    u = pick([signed([pick(['', '2*', '3*', '-']) + n for n in ls] + [pick(['1', '2', '1/2', '0'])]), '*'.join(ls), f'{ls[0]}^2', f'({"+".join(ls)})/2', f'{ls[0]}*({ls[0]}+1)/2'])
    return f'Refine({pick([f"Mod({u},2)", f"Mod({u},2)", f"Element({u},Integers)", f"Element({u},Integers)", f"Floor({u}+1/3)", f"Element(({u})/3,Rationals)", f"Element({u}+Sqrt(2),{pick(["Reals", "Algebraics", "Integers"])})"])},{assumed(ls)})'
def elements():
    c = pick(['2', '-3', '0', '1/2', 'Pi', 'E', 'I', 'Sqrt(2)', '2.5', '1+I', '2^(1/3)', 'GoldenRatio', 'Pi/2', 'E^2', 'Log(2)', 'Sqrt(2)+Sqrt(3)', 'Sqrt(3+2*Sqrt(2))-Sqrt(2)', 'I^2', '(-8)^(1/3)', 'Infinity', 'Sin(1)', '7', '(-1)^(1/4)', 'Pi+1'])
    return f'{pick(["Element", "Element", "NotElement"])}({pick([c, c, c + "|" + pick(["x", "3", "1/3"])])},{pick(["Integers", "Rationals", "Reals", "Complexes", "Algebraics", "Primes", "Booleans"])})'
def pieces():
    x = pick(['x', 'x', 'y'])
    u = lambda: pick([x, x, f'{x}-1', f'1-{x}', f'2*{x}', f'{x}+2', f'{x}^2'])
    value = lambda: pick([x, f'{x}^2', '1', '0', f'2*{x}', f'-{x}', 'a', f'{x}-1', '3'])
    case = lambda: pick([f'{x}<{R.randint(-2, 2)}', f'{x}>{R.randint(-2, 2)}', f'{x}<={R.randint(-2, 2)}', between(x), f'{x}=={R.randint(-2, 2)}'])
    piece = lambda: f'Piecewise({{{",".join(f"{{{value()},{case()}}}" for _ in range(R.randint(1, 2)))}}}{pick(["", f",{value()}"])})'
    f = lambda: pick([lambda: call('UnitStep Ramp UnitBox UnitTriangle RealAbs RealSign Unitize', u()), lambda: f'Max({u()},{u()})', lambda: f'Min({u()},{number()})', piece, piece, lambda: f'Boole({case()})', lambda: f'If({case()},{value()},{value()})', lambda: f'Clip({u()})'])()
    whole = pick([f, f, lambda: f() + '+' + f(), lambda: f() + '*' + value(), lambda: f'({f()})^2'])
    return pick([lambda: f'PiecewiseExpand({whole()})', lambda: f'PiecewiseExpand({whole()})', lambda: f'D({whole()},{x})', lambda: f'Integrate({f()},{{{x},{R.randint(-3, -1)},{R.randint(1, 3)}}})', lambda: f'Limit({piece()},{x}->{R.randint(-2, 2)}{pick([",Direction->1", ",Direction->-1"])})', lambda: f'({f()})/.{x}->{number()}', piece])()
def expanded():
    z = pick(['z', 'z', 'x+1', '2*z'])
    n = R.randint(1, 4)
    half = pick(['1/2', '3/2', '-1/2'])
    return 'FunctionExpand(' + pick([f'Gamma({z}+{n})/Gamma({z})', f'Gamma({n}/2)', f'{n + 1}!', f'Binomial({z},{n})', f'Pochhammer({z},{n})', f'Beta({z},{n})', f'Beta({n},{z}+1)', f'HarmonicNumber({z}+{n})', f'PolyGamma(0,{n}/{pick("234")})', f'PolyGamma({n},1/2)', f'BesselJ({half},{z})', f'BesselI({half},{z})', f'BesselK({half},{z})', f'LegendreP({half},{z})', f'Sin({n}*Pi/{pick(["5", "8", "10", "12", "16"])})', f'Cos({n}*Pi/{pick(["5", "8", "10", "12", "24"])})', f'Sin({n + 1}*ArcSin(x))', f'Cos({n + 1}*ArcCos(x))', f'Zeta({2 * n})', f'PolyLog({n},-1)', f'PolyLog({-n},{z})', f'ChebyshevT({n},{z})', f'Hypergeometric2F1(1,{n},{n + 1},{z})', f'Hypergeometric0F1({half},{z})', f'Gamma({n},{z})', f'Gamma({half},{z})', f'Factorial2({2 * n + 1})', f'Factorial2({z})', f'CatalanNumber({z})', f'Subfactorial({z})', f'Haversine({z})', f'Sinc({z})', f'Erf({z},{n})', f'Fibonacci({z})', f'Log({z}*{n + 1})', f'Sqrt({n + 1}*{z}^2)']) + ')'
def function_of(x, depth=1):
    u = function_of(x, depth - 1) if depth > 1 else pick([x, x, f'2*{x}', f'{x}-1', f'{x}+2', f'1-{x}', f'{x}^2', f'{x}^2-1', f'4-{x}^2'])
    return pick([lambda: call('Sqrt Log Abs Sin Cos Tan ArcSin ArcCos ArcTan Floor Ceiling Sign UnitStep', u), lambda: f'E^({u})', lambda: f'1/({u})', lambda: f'({u})^(1/3)', lambda: f'({u})^{R.randint(2, 3)}', lambda: f'({u})^(-{R.randint(1, 2)})', lambda: f'Sqrt({u})'])()
def where():
    f = pick([lambda: function_of('x'), lambda: function_of('x'), lambda: function_of('x', 2), lambda: function_of('x') + '+' + function_of('x'), lambda: function_of('x') + '*' + function_of('x'), lambda: f'({pick(["x", "1", "x+1"])})/({pick(["x^2-4", "x^2+1", "x^2-x", "x-3"])})'])()
    return pick([f'FunctionDomain({f},x)', f'FunctionDomain({f},x)', f'FunctionDomain({f},x,Complexes)', f'FunctionContinuous({f},x)', f'FunctionContinuous({{{f},x>{R.randint(0, 2)}}},x)', f'FunctionDiscontinuities({f},x)', f'FunctionSingularities({f},x)', f'FunctionMonotonicity({f},x)', f'FunctionRange({f},x,y)', f'FunctionRange({f},x,y)', f'FunctionPeriod({f},x)', f'FunctionConvexity({f},x)'])

KINDS = [(sizes, 420), (orders, 420), (roots, 220), (angles, 200), (wholes, 160), (elements, 160), (pieces, 420), (expanded, 260), (where, 420)]

def inputs():
    lines = pathlib.Path('tools/assume_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    for kind, many in KINDS:
        seen = set()
        while len(seen) < many: seen.add(kind())
        lines += sorted(seen)
    return list(dict.fromkeys(lines))

if __name__ == '__main__':
    asked, rows, symja = inputs(), [], Symja(sys.argv[1])
    for x in asked:
        try: answer = symja.ask(x, 4)
        except TimeoutError: symja = Symja(sys.argv[1]); continue
        if answer != '!': rows.append(f'{x}\t{answer.replace("}, {", "},{")}\n')
    symja.process.kill()
    pathlib.Path('symbloo/assume/reference.txt').write_text(''.join(rows), encoding='utf-8', newline='\n')
    print(len(rows), 'of', len(asked), 'lines,', sum(map(len, rows)) // 1024, 'KB')
