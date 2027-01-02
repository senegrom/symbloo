# Writes symbloo/decimals/reference.txt, from the top folder: the inputs in tools/decimals_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/decimals_table.py FOLDER
# Without a folder it writes symbloo/decimals/values.txt: values of `N`, how many digits are asked for, and both parts as mpmath has them, with more digits.
import pathlib, random, re, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p

def whole(most): return R.randint(1, 10 ** R.randint(1, most))
def rational(): p, q = whole(6), pick([1, 2, 3, 4, 5, 7, 8, 9, 11, 12, 16, 30, 37, 64, 81, 99, 125, 640]); return ('-' if chance(.3) else '') + (f'{p}/{q}' if q > 1 else str(p))
def decimal(): return ('-' if chance(.3) else '') + pick([lambda: f'{R.uniform(0, 100):.{R.randint(1, 9)}f}', lambda: f'{R.uniform(1, 10):.{R.randint(1, 6)}f}*^{R.randint(-40, 40)}'])()
def constant(): return pick(['Pi', 'E', 'Sqrt(2)', 'Sqrt(17)', 'Log(3)', 'GoldenRatio', 'EulerGamma', 'Sin(1)', 'E^5', 'Pi^20', '(1/Pi^9)', 'Exp(-20)', '10^12*Pi', '2^(1/3)', 'ArcTan(2)', '(Sqrt(3)-1)', 'Zeta(3)', 'Gamma(1/3)'])
def base(): return pick([2, 2, 3, 8, 10, 10, 10, 16, 36])
def real(): return pick([rational, rational, decimal, constant])()
def digits():
    x, b = real(), base()
    if re.search('[a-zA-Z]', x) or chance(.5): return f'RealDigits({x},{b},{R.randint(1, 30)}' + (f',{R.randint(-12, 12)})' if chance(.5) else ')')
    return f'RealDigits({x})' if b == 10 else f'RealDigits({x},{b})'
def digit(): return f'NumberDigit({real()},{R.randint(-9, 9)}' + (')' if chance(.6) else f',{base()})')
def mantissa(): return f'MantissaExponent({pick([rational, rational, decimal, constant])()}' + pick([')', ')', ',2)', ',3)', ',16)', ',E)'])
def compared(): return f'N({constant()},{R.randint(17, 40)}){pick(["<", ">", "=="])}{pick([constant(), rational()])}'
def rounded(): return f'{pick(["Floor", "Round", "Ceiling", "IntegerPart"])}(N({constant()}*{whole(12)},40))'
def about(): return f'{pick(["Precision", "Accuracy"])}({pick([rational, decimal])()})'

KINDS = [(digits, 900), (digit, 200), (mantissa, 300), (compared, 120), (rounded, 120), (about, 40)]
def inputs():
    lines = pathlib.Path('tools/decimals_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    seen = set(lines)
    for kind, many in KINDS:
        left = many
        while left:
            x = kind()
            if x not in seen: seen.add(x); lines.append(x); left -= 1
    return lines

def value_rows(many):
    """Expressions without letters, and what mpmath says they are worth."""
    import mpmath as mp
    mp.mp.dps = 200
    Q = random.Random(20270103)
    constants = [('Pi', mp.pi), ('E', mp.e), ('GoldenRatio', mp.phi), ('EulerGamma', mp.euler), ('Catalan', mp.catalan), ('Sqrt(2)', mp.sqrt(2)), ('Log(3)', mp.log(3)), ('2^(1/3)', mp.cbrt(2)), ('I', mp.mpc(0, 1)), ('Zeta(3)', mp.zeta(3)), ('10^(-25)', mp.mpf(10) ** -25)]
    functions = [('Sin', mp.sin), ('Cos', mp.cos), ('Tan', mp.tan), ('Exp', mp.exp), ('Log', mp.log), ('Sqrt', mp.sqrt), ('ArcTan', mp.atan), ('Sinh', mp.sinh), ('Tanh', mp.tanh), ('ArcSinh', mp.asinh), ('Gamma', mp.gamma), ('Erf', mp.erf), ('Abs', abs)]
    def number():
        p, q = Q.randint(1, 99), Q.choice([1, 2, 3, 7, 10, 64, 1000]); return (f'({p}/{q})' if q > 1 else str(p)), mp.mpf(p) / q
    def tree(depth):
        if depth == 0: return number() if Q.random() < .5 else (lambda c: (c[0], +c[1]))(Q.choice(constants))
        (a, x), kind = tree(depth - 1), Q.random()
        if kind < .45: n, f = Q.choice(functions); return f'{n}({a})', f(x)
        b, y = tree(depth - 1)
        if kind < .65: return f'({a}+{b})', x + y
        if kind < .75: return f'({a}-{b})', x - y
        if kind < .9: return f'({a}*{b})', x * y
        return f'({a}/{b})', x / y
    rows = {}
    while len(rows) < many:
        try: text, z = tree(Q.choice([1, 2, 2, 3]))
        except (ZeroDivisionError, ValueError, OverflowError): continue
        z = mp.mpc(z); size = abs(z); d = Q.choice([5, 17, 20, 30, 40, 60, 100])
        # What is 0 has no digits, and neither has a part that is only there because of rounding.
        if not mp.isfinite(size) or not 1e-80 < size < 1e80 or any(0 < abs(p) < size * mp.mpf(10) ** -110 for p in (z.real, z.imag)): continue
        rows[f'N({text},{d})'] = (d, mp.nstr(z.real, 125), mp.nstr(z.imag, 125))
    return [f'{t}\t{d}\t{re}\t{im}' for t, (d, re, im) in rows.items()]

if __name__ == '__main__' and len(sys.argv) < 2:
    pathlib.Path('symbloo/decimals/values.txt').write_text('\n'.join(value_rows(700)) + '\n', encoding='utf-8', newline='\n')
elif __name__ == '__main__':
    write_table(inputs(), 'symbloo/decimals/reference.txt', sys.argv[1])
    # Where Symja breaks a long line it leaves a blank.
    table = pathlib.Path('symbloo/decimals/reference.txt')
    table.write_text(re.sub(r' +(?=[^\t\n]*$)', '', table.read_text(encoding='utf-8'), flags=re.M), encoding='utf-8', newline='\n')
