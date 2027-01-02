# Writes two tables, from the top folder:
#   python tools/intervals_table.py FOLDER   symbloo/intervals/reference.txt, the inputs in tools/intervals_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. It needs Java and a folder with the jars of Symja, see eval_table.py.
#   python tools/intervals_table.py          symbloo/intervals/values.txt, random functions of intervals and from where to where their values go, by the interval arithmetic of mpmath 1.3 with 60 digits.
import pathlib, random, sys

R = random.Random(20270103)
pick, chance = R.choice, lambda p: R.random() < p
def listed(xs): return '{' + ','.join(map(str, xs)) + '}'

# For Symja
def number(): return pick([str(R.randint(-9, 9)), str(R.randint(-9, 9)), str(R.randint(0, 6)), f'{R.randint(-9, 9)}/{R.randint(2, 5)}', f'{R.uniform(-5, 5):.1f}'])
def constant(): return pick([number, number, number, lambda: pick(['Pi', 'E', 'Sqrt(2)', '-Pi', '2*Pi', 'Pi/2', '-Pi/3', '3/4*Pi'])])()
def size(text): return float(eval(text, {'Pi': 3.141592653589793, 'E': 2.718281828459045, 'Sqrt': lambda x: x ** .5, 'Infinity': float('inf')}))
def part(endless=.1, of=constant):
    a, b = sorted([of(), of()], key=size)
    if chance(endless): a, b = pick([('-Infinity', b), (a, 'Infinity')])
    return a, b
def interval(many=(1, 1, 1, 2, 3), endless=.1, of=constant): return 'Interval(' + ','.join(listed(part(endless, of)) for _ in range(pick(many))) + ')'
def data(many=(1, 1, 1, 2), endless=.1, of=constant):
    sign = lambda: pick(['Less', 'LessEqual'])
    return 'IntervalData(' + ','.join(listed([a, 'Less' if 'Inf' in a else sign(), 'Less' if 'Inf' in b else sign(), b]) for a, b in (part(endless, of) for _ in range(pick(many)))) + ')'
def either(): return pick([interval, data])
def reckoning():
    x = either()
    return pick([lambda: f'{x()}+{x()}', lambda: f'{x()}-{x()}', lambda: f'{x()}*{x()}', lambda: f'({number()})*{x()}', lambda: f'{constant()}+{x()}', lambda: f'1/{x()}', lambda: f'{x()}/({number()})',
                 lambda: f'{x()}^{pick([2, 3, 4, 5, -1, -2, -3])}', lambda: f'{pick(["2", "1/2", "3", "E"])}^{x()}', lambda: f'Sqrt({x()})', lambda: f'{x()}*y+{x()}*y', lambda: f'{x()}+y'])()
def function():
    return f'{pick(["Sin", "Cos", "Tan", "Cot", "Sec", "Csc", "Sinh", "Cosh", "Tanh", "Coth", "Sech", "Csch", "ArcSin", "ArcCos", "ArcTan", "ArcCot", "ArcSinh", "ArcCosh", "ArcTanh", "Log", "Exp"])}({either()([1, 1, 1, 2])})'
def unit(): return f'{pick(["ArcSin", "ArcCos", "ArcTanh"])}({either()([1], 0, lambda: pick(["-1", "1", "0", "1/2", "-1/3", "0.3", "-0.7"]))})'
def parts_of_numbers(): return f'{pick(["Abs", "Sign", "Re", "Im", "Conjugate", "Floor", "Ceiling", "Round", "IntegerPart", "Max", "Min"])}({interval([1, 1, 1, 2])})'
def sets():
    x = either()
    return pick([lambda: f'IntervalUnion({x()},{x()})', lambda: f'IntervalIntersection({x()},{x()})', lambda: f'IntervalUnion({x()},{x()},{x()})', lambda: f'IntervalIntersection({x([2, 3])},{x([2, 3])})', lambda: f'IntervalComplement({data()},{data()})',
                 lambda: f'IntervalMemberQ({x()},{constant()})', lambda: f'IntervalMemberQ({x()},{x([1])})', x, lambda: x([2, 3, 4])])()
def comparisons():
    x, y = interval([1]), interval([1])
    return pick([lambda: f'{x}{pick(["<", "<=", ">", ">="])}{constant()}', lambda: f'{x}{pick(["<", "<=", ">", ">=", "=="])}{y}', lambda: f'Max({x},{y})', lambda: f'Min({x},{constant()})'])()
KINDS = [(reckoning, 420), (function, 420), (unit, 40), (parts_of_numbers, 120), (sets, 260), (comparisons, 120)]

def inputs():
    lines = pathlib.Path('tools/intervals_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    for kind, many in KINDS:
        seen = set()
        while len(seen) < many: seen.add(kind())
        lines += [''] + sorted(seen)
    return lines

# For mpmath: a function in which the interval stands once, as text and as what mpmath does.
def values():
    from mpmath import iv, mp
    iv.dps = mp.dps = 60
    def through(f):
        """Of a function that only goes up or down."""
        def g(x): a, b = sorted([f(mp.mpf(x.a)), f(mp.mpf(x.b))]); return iv.mpf([a, b])
        return g
    cube = lambda x: iv.mpf([x.a * x.a * x.a, x.b * x.b * x.b])
    ways = [('Sin', iv.sin), ('Cos', iv.cos), ('Exp', iv.exp), ('Sinh', through(mp.sinh)), ('Tanh', through(mp.tanh)), ('ArcTan', through(mp.atan)), ('ArcSinh', through(mp.asinh)), ('Erf', through(mp.erf)), ('Erfc', through(mp.erfc)), ('Abs', abs)]
    near = [('Log', iv.ln, 0), ('Sqrt', iv.sqrt, 0), ('ArcCosh', through(mp.acosh), 1), ('ArcSec', through(mp.asec), 1), ('ArcCsch', through(mp.acsch), 0), ('Coth', through(mp.coth), 0), ('Gamma', through(mp.gamma), 2)]
    lines = set()
    while len(lines) < 420:
        ends = sorted([R.choice([f'{R.uniform(-3, 3):.3f}', str(R.randint(-5, 5)), f'{R.randint(-9, 9)}/{R.randint(2, 7)}', repr(R.uniform(-2, 2))]) for _ in range(2)], key=lambda t: eval(t))
        if eval(ends[0]) == eval(ends[1]): continue
        # A decimal is the double that it is, and a fraction is exact.
        exact = lambda t: mp.mpf(int(t.split('/')[0])) / int(t.split('/')[1]) if '/' in t else mp.mpf(float(t)) if '.' in t else mp.mpf(int(t))
        text, x = f'Interval({listed(ends)})', iv.mpf([exact(ends[0]), exact(ends[1])])
        for _ in range(pick([1, 1, 2, 2, 3])):
            k = R.random()
            if k < .4: name, f = pick(ways); text, x = f'{name}({text})', f(x)
            elif k < .6:
                name, f, least = pick(near)
                if x.a <= least + .001: break
                text, x = f'{name}({text})', f(x)
            elif k < .8: c = R.randint(-5, 5) or 7; text, x = pick([(f'({c}+{text})', c + x), (f'({c})*({text})', c * x), (f'({c}-{text})', c - x)])
            elif k < .9: text, x = f'({text})^2', x ** 2
            elif k < .95: text, x = f'({text})^3', cube(x)
            elif x.a > .001 or x.b < -.001: text, x = f'1/({text})', 1 / x
            if max(abs(x.a), abs(x.b)) > 10 ** 6: break
        else: lines.add(f'{text}\t{mp.nstr(mp.mpf(x.a), 40)}\t{mp.nstr(mp.mpf(x.b), 40)}')
    pathlib.Path('symbloo/intervals/values.txt').write_text('\n'.join(sorted(lines)) + '\n', encoding='utf-8', newline='\n')

if __name__ == '__main__':
    if len(sys.argv) > 1:
        from eval_table import write_table
        write_table(inputs(), 'symbloo/intervals/reference.txt', sys.argv[1])
    else: values()
