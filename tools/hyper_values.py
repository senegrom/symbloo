# Writes symbloo/hyper/values.txt, from the top folder: the values of hypergeometric functions and their relatives for fractions and complex ones, as mpmath 1.3 gives them with 60 digits: the expression, its real and its imaginary part.
# Where mpmath says something else with more digits, or needs longer than two seconds, there is no line.
import pathlib, random, sys, time
from mpmath import mp, mpf, mpc
import mpmath as m

R = random.Random(20270102)
pick = R.choice

def number(least, most, q=12):
    """A fraction between two numbers, as a text and as a number."""
    d = R.randint(1, q); n = R.randint(int(least * d), int(most * d))
    return (f'{n}/{d}' if n % d else str(n // d)), mpf(n) / d
def around(least, most, wide, q=7):
    """The same with an imaginary part."""
    (a, x), (b, y) = number(least, most, q), number(-wide, wide, q)
    return f'{a}+({b})*I', mpc(x, y)
def small(*all): n = pick(all); return str(n), mpf(n)
def half(most=9): n = R.randint(-most, most); return (f'{n}/2' if n % 2 else str(n // 2)), mpf(n) / 2
def power(least, most, *signs): k, a = R.randint(least, most), pick(signs); return f'{a}*10^{k}', mpf(a) * mpf(10) ** k
def one_of(*kinds): return lambda: pick(kinds)()
def beside_1():
    k, a, b = R.randint(1, 30), pick([-1, 1, 2, -3, 0]), pick([0, 0, 1, -1, 2])
    return f'1+({a}+{b}*I)/10^{k}', 1 + mpc(a, b) / mpf(10) ** k

near, above, unit, wide, large, below = (lambda: number(-3, 3)), (lambda: number(.1, 9)), (lambda: number(-.95, .95, 40)), (lambda: number(-15, 15)), (lambda: number(20, 400, 5)), (lambda: number(-9, -.05))
plane, few, circle = (lambda: around(-5, 5, 5)), (lambda: around(-3, 3, 3)), (lambda: around(-1.1, 1.1, 1.1, 20))
tiny, huge = (lambda: power(-40, -3, 1, -1, 3, -7)), (lambda: power(3, 12, 1, -1, 3, -7))
order, lower = one_of(near, near, half, lambda: small(*range(-3, 6)), few), one_of(above, above, half, lambda: small(1, 2, 3, 4, 5, 6), lambda: around(.5, 4, 3))
any_place, middle, real = one_of(unit, unit, wide, plane, large, lambda: around(-60, 60, 60, 3)), one_of(wide, plane, above), one_of(unit, wide, large)
whole = lambda: small(*range(-4, 7))

def is_pole(x): x = mpc(x); return abs(x - round(x.real)) < 1e-40 and x.real < .5
def series(p, q):
    """p numbers above the line, q below it, and the argument"""
    def f(*x):
        if any(is_pole(b) for b in x[p:p + q]): raise ValueError
        return m.hyper(list(x[:p]), list(x[p:p + q]), x[-1])
    return f
def regularized(p, q):
    def f(*x): return series(p, q)(*x) * m.fprod(m.rgamma(b) for b in x[p:p + q])
    return f
def meijer(n, p, k, q):
    """n and p numbers in the first two lists, k and q in the others"""
    def f(*x):
        if x[-1] == 0 or any(is_pole(1 - a + b) for a in x[:n] for b in x[n + p:n + p + k]): raise ValueError
        a, b = list(x[:n + p]), list(x[n + p:-1])
        return m.meijerg([a[:n], a[n:]], [b[:k], b[k:]], x[-1])
    return f
def marcum(n, a, b):
    y, s, t, k = a * a / 2, mpf(0), m.exp(-a * a / 2), 0
    while True:
        u = t * m.gammainc(n + k, b * b / 2, regularized=True); s += u; k += 1; t *= y / k
        if k > 2 * y + 20 and u < s * mpf(10) ** -90: return s
def owen(h, a): return m.quad(lambda x: m.exp(-h * h * (1 + x * x) / 2) / (1 + x * x), [0, a / 4, a / 2, a]) / (2 * m.pi)
def mittag_leffler(a, z): return m.nsum(lambda k: z ** k * m.rgamma(a * k + 1), [0, m.inf])
def beta_of_dirichlet(s): return (m.zeta(s, mpf(1) / 4) - m.zeta(s, mpf(3) / 4)) / mpf(4) ** s
def appell(a, b, d, c, x, y): return m.appellf1(a, b, d, c, x, y)
def row(n): return '{{' + ','.join(['{}'] * n) + '}}'
def lists(name, *sizes): return f'{name}({",".join(row(n) for n in sizes)},{{}})'
def pairs(n, p, k, q): return 'MeijerG({{' + row(n) + ',' + row(p) + '}},{{' + row(k) + ',' + row(q) + '}},{})'

# How it is written, the function, where its arguments come from, and how often.
KINDS = [
    ('Hypergeometric0F1({},{})', series(0, 1), [order, any_place], 16), ('Hypergeometric1F1({},{},{})', series(1, 1), [order, order, any_place], 24), ('Hypergeometric1F1({},{},{})', series(1, 1), [lambda: number(-60, 60, 3), lambda: number(-60, 60, 3), any_place], 10),
    ('Hypergeometric2F1({},{},{},{})', series(2, 1), [order, order, order, one_of(any_place, circle, circle, beside_1, tiny, huge)], 40), ('Hypergeometric2F1({},{},{},{})', series(2, 1), [lambda: number(-40, 40, 3), near, lambda: number(-40, 40, 3), one_of(unit, circle)], 10),
    (lists('HypergeometricPFQ', 3, 2), series(3, 2), [order, order, order, lower, lower, one_of(unit, circle, wide, beside_1)], 24), (lists('HypergeometricPFQ', 4, 3), series(4, 3), [above, near, order, order, lower, lower, lower, one_of(unit, circle)], 12), (lists('HypergeometricPFQ', 2, 2), series(2, 2), [order, order, lower, lower, middle], 12),
    (lists('HypergeometricPFQ', 1, 2), series(1, 2), [order, lower, lower, any_place], 12), (lists('HypergeometricPFQ', 2, 0), series(2, 0), [order, order, one_of(below, plane)], 10), (lists('HypergeometricPFQ', 3, 1), series(3, 1), [near, near, near, above, below], 6),
    ('Hypergeometric0F1Regularized({},{})', regularized(0, 1), [lower, any_place], 6), ('Hypergeometric1F1Regularized({},{},{})', regularized(1, 1), [order, lower, middle], 6), ('Hypergeometric2F1Regularized({},{},{},{})', regularized(2, 1), [order, order, lower, middle], 8),
    ('HypergeometricU({},{},{})', m.hyperu, [order, order, any_place], 24), ('WhittakerM({},{},{})', m.whitm, [near, above, middle], 10), ('WhittakerW({},{},{})', m.whitw, [near, near, middle], 12), ('ParabolicCylinderD({},{})', m.pcfd, [order, middle], 12), ('CoulombF({},{},{})', m.coulombf, [above, near, above], 10), ('CoulombG({},{},{})', m.coulombg, [above, near, above], 8),
    ('AiryAi({})', m.airyai, [any_place], 12), ('AiryBi({})', m.airybi, [any_place], 12), ('AiryAiPrime({})', lambda z: m.airyai(z, derivative=1), [any_place], 10), ('AiryBiPrime({})', lambda z: m.airybi(z, derivative=1), [any_place], 10), ('ScorerGi({})', m.scorergi, [one_of(unit, lambda: number(-15, 15), lambda: around(-3, 3, 3))], 8), ('ScorerHi({})', m.scorerhi, [middle], 8),
    ('HankelH1({},{})', m.hankel1, [order, one_of(any_place, tiny, huge)], 14), ('HankelH2({},{})', m.hankel2, [order, one_of(any_place, tiny, huge)], 14), ('StruveH({},{})', m.struveh, [one_of(order, whole), one_of(any_place, tiny, huge)], 20), ('StruveL({},{})', m.struvel, [one_of(order, whole), any_place], 16), ('AngerJ({},{})', m.angerj, [order, any_place], 12), ('WeberE({},{})', m.webere, [one_of(order, whole), any_place], 16),
    ('KelvinBer({},{})', m.ber, [half, middle], 8), ('KelvinBei({},{})', m.bei, [half, middle], 8), ('KelvinKer({},{})', m.ker, [half, middle], 8), ('KelvinKei({},{})', m.kei, [half, middle], 8), ('BesselJZero({},{})', m.besseljzero, [above, lambda: small(1, 2, 3, 7)], 8), ('BesselYZero({},{})', m.besselyzero, [above, lambda: small(1, 2, 3, 7)], 6), ('AiryAiZero({})', m.airyaizero, [lambda: small(*range(1, 30))], 4), ('AiryBiZero({})', m.airybizero, [lambda: small(*range(1, 30))], 4),
    ('HurwitzLerchPhi({},{},{})', m.lerchphi, [one_of(unit, circle), order, above], 14), ('PolyLog({},{})', m.polylog, [order, one_of(unit, circle, wide, plane)], 24), ('DirichletEta({})', m.altzeta, [one_of(wide, plane)], 8), ('DirichletBeta({})', beta_of_dirichlet, [one_of(wide, plane)], 8), ('MittagLefflerE({},{})', mittag_leffler, [lambda: number(.4, 4, 6), one_of(unit, plane)], 10),
    ('GammaRegularized({},{})', lambda a, z: m.gammainc(a, z, regularized=True), [one_of(above, near, few, lambda: number(20, 3000, 2)), one_of(above, plane, large, below, lambda: number(20, 3000, 2))], 24), ('BetaRegularized({},{},{})', lambda z, a, b: m.betainc(a, b, 0, z, regularized=True), [lambda: number(.01, .99, 50), one_of(above, lambda: number(20, 900, 2)), one_of(above, lambda: number(20, 900, 2))], 20),
    ('MarcumQ({},{},{})', marcum, [above, above, above], 10), ('OwenT({},{})', owen, [lambda: number(0, 5), near], 8), ('QPochhammer({},{})', m.qp, [one_of(near, plane), lambda: number(-.9, .9, 20)], 10), ('QPochhammer({},{},{})', m.qp, [near, near, lambda: small(1, 2, 5, 9)], 6), ('QGamma({},{})', m.qgamma, [one_of(above, near, few), lambda: number(.05, .9, 20)], 10), ('FactorialPower({},{})', m.ff, [wide, one_of(near, few)], 8),
    ('AppellF1({},{},{},{},{},{})', appell, [above, near, near, above, unit, unit], 8), (pairs(1, 0, 1, 0), meijer(1, 0, 1, 0), [near, near, one_of(below, plane)], 8), (pairs(1, 0, 2, 0), meijer(1, 0, 2, 0), [near, near, near, one_of(above, plane, below)], 10), (pairs(2, 0, 2, 0), meijer(2, 0, 2, 0), [near, near, near, near, one_of(above, plane, below, circle)], 12), (pairs(0, 0, 2, 0), meijer(0, 0, 2, 0), [near, near, one_of(above, plane, below)], 8),
    (pairs(1, 1, 1, 1), meijer(1, 1, 1, 1), [near, near, near, near, one_of(above, plane, below)], 10), (pairs(2, 1, 1, 1), meijer(2, 1, 1, 1), [near, near, near, near, near, one_of(above, plane, below)], 8),
]

class Late(Exception): pass
def in_time(f, x, seconds):
    end = time.time() + seconds
    def look(frame, event, arg):
        if time.time() > end: raise Late
        return look
    sys.settrace(look)
    try: return mpc(f(*x))
    finally: sys.settrace(None)

lines = {}
for form, f, args, many in KINDS:
    done = tries = 0
    while done < many and tries < 20 * many:
        tries += 1; mp.dps = 160
        given = [a() for a in args]
        text, x = form.format(*(t for t, _ in given)), [v for _, v in given]
        try: mp.dps = 75; y = in_time(f, x, 2); mp.dps = 100; z = in_time(f, x, 3)
        except (Late, ValueError, ZeroDivisionError, OverflowError, m.libmp.NoConvergence, NotImplementedError, AssertionError, TypeError): continue
        mp.dps = 80
        if text in lines or not m.isfinite(y) or not m.isfinite(z) or z == 0 or abs(z - y) > abs(z) * mpf(10) ** -62: continue
        part = lambda v: '0' if abs(v) < abs(z) * mpf(10) ** -60 else m.nstr(v, 60, min_fixed=0, max_fixed=0)
        lines[text] = f'{text}\t{part(z.real)}\t{part(z.imag)}'
        done += 1
    print(form, done, 'of', many, flush=True)
pathlib.Path('symbloo/hyper/values.txt').write_text('\n'.join(lines.values()) + '\n', encoding='utf-8', newline='\n')
