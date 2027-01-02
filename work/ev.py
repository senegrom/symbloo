# ev.py: reads expressions as FullForm shows them, and works them out with numbers, by mpmath and fractions, knowing nothing of the library.
# A value is a Fraction, an mpmath number, True or False, ('inf', direction or None), a list, or None for what has no value or what nobody can tell.
import sys; pass; import capped
import re
from fractions import Fraction as Q
import mpmath as mp
mp.mp.dps = 40
TINY = mp.mpf(10) ** -25

TOKEN = re.compile(r'\s*(?:("(?:[^"\\]|\\.)*")|(\d+\.?\d*(?:`[\d.]*)?(?:\*\^-?\d+)?(?:e-?\d+)?)|([A-Za-z$][A-Za-z0-9$]*)|(.))')
def read(s):
    toks = [(m.lastindex, m.group(m.lastindex)) for m in TOKEN.finditer(s) if m.lastindex]; i = 0
    def peek(): return toks[i] if i < len(toks) else (0, '')
    def term():
        nonlocal i
        kind, t = peek(); i += 1
        if kind == 1: out = ('str', t[1:-1])
        elif kind == 2: out = number(t)
        elif kind == 3: out = t
        elif t == '-':
            u = term(); out = -u if isinstance(u, (Q, int)) else -u if not isinstance(u, (tuple, str)) else ('Times', Q(-1), u)
            return out
        elif t == '#': # a slot
            kind2, n = peek(); i += 1 if kind2 == 2 else 0; out = ('Slot', number(n) if kind2 == 2 else Q(1))
        else: raise ValueError(f'{t} in {s[:80]}')
        while peek()[1] in ('(', '['):
            close = ')' if peek()[1] == '(' else ']'; i += 1; args = []
            while peek()[1] != close:
                args.append(term())
                if peek()[1] == ',': i += 1
                elif peek()[1] != close: raise ValueError(f'{peek()} in {s[:80]}')
            i += 1; out = (out, *args)
        return out
    def number(t):
        m = re.fullmatch(r'(\d+\.?\d*)(`[\d.]*)?(?:\*\^(-?\d+))?(?:e(-?\d+))?', t); e = int(m[3] or m[4] or 0)
        if '.' in m[1] or m[2] is not None: return mp.mpf(m[1]) * mp.mpf(10) ** e
        return Q(int(m[1])) * Q(10) ** e
    t = term()
    if i != len(toks): raise ValueError(f'rest {toks[i:i + 3]} in {s[:80]}')
    return t

def is_num(x): return isinstance(x, (Q, mp.mpf, mp.mpc)) and not isinstance(x, bool)
def num(x): return mp.mpf(x.numerator) / x.denominator if isinstance(x, Q) else x
def clean(z):
    """What rounding has left of a part that is 0 goes."""
    if isinstance(z, mp.mpc):
        size = abs(z)
        if not mp.isfinite(size): return None
        if abs(z.imag) <= TINY * max(1, size): return +z.real
        if abs(z.real) <= TINY * max(1, size): return mp.mpc(0, z.imag)
        return z
    if isinstance(z, mp.mpf): return z if mp.isfinite(z) else None
    return z
def real(x): return isinstance(x, (Q, mp.mpf))
def zero(x): return x == 0 if isinstance(x, Q) else abs(x) < TINY
def blurred(x):
    """Too near to 0 to say whether it is 0."""
    return not isinstance(x, Q) and abs(x) < TINY
def near_whole(x):
    """The whole number that a real x is, or nothing."""
    if isinstance(x, Q): return int(x) if x.denominator == 1 else None
    n = mp.nint(x); return int(n) if abs(x - n) < TINY * max(1, abs(x)) else None
def floor(x):
    if isinstance(x, Q): return Q(x.numerator // x.denominator)
    n = near_whole(x)
    return Q(n) if n is not None else Q(int(mp.floor(x)))
def sgn(x): return 0 if zero(x) else 1 if num(x) > 0 else -1
def cmp(a, b): return sgn(a - b if isinstance(a, Q) and isinstance(b, Q) else num(a) - num(b))

def add(xs):
    infinite = [x for x in xs if isinstance(x, tuple)]
    if infinite:
        if len(infinite) > 1 and len({str(x) for x in infinite}) > 1 or any(x[1] is None for x in infinite) and len(infinite) > 1: return None
        return infinite[0]
    if all(isinstance(x, Q) for x in xs): return sum(xs, Q(0))
    s, size = mp.mpf(0), mp.mpf(1)
    for x in xs: s = s + num(x); size = max(size, abs(num(x)))
    z = mp.mpc(s)
    if abs(z) < TINY * size: return Q(0)
    return clean(z)
def mul(xs):
    infinite = [x for x in xs if isinstance(x, tuple)]
    if infinite:
        d = mp.mpf(1)
        for x in xs:
            if isinstance(x, tuple):
                if x[1] is None: d = None if d is not None else None
                elif d is not None: d = d * x[1]
            else:
                if zero(x): return None
                if d is not None: d = d * num(x) / abs(num(x))
        return ('inf', clean(mp.mpc(d)) if d is not None else None)
    if all(isinstance(x, Q) for x in xs):
        p = Q(1)
        for x in xs: p *= x
        return p
    if any(isinstance(x, Q) and x == 0 for x in xs): return Q(0)
    p = mp.mpc(1)
    for x in xs: p = p * num(x)
    return clean(p)
def power(a, b):
    if isinstance(a, tuple) or isinstance(b, tuple):
        if isinstance(b, tuple) and is_num(a) and real(a) and b[1] is not None and real(b[1]):
            s = cmp(abs(a), Q(1))
            if a == 0: return Q(0) if b[1] > 0 else None
            if s == 0: return None
            return Q(0) if (s < 0) == (b[1] > 0) else ('inf', mp.mpf(1)) if num(a) > 0 else None
        if isinstance(a, tuple) and is_num(b) and real(b):
            if zero(b): return None
            if b < 0: return Q(0)
            return ('inf', clean(mp.mpc(a[1]) ** num(b)) if a[1] is not None else None)
        return None
    if blurred(a): return None
    if zero(a):
        if real(b) or isinstance(b, mp.mpc):
            r = b.real if isinstance(b, mp.mpc) else b
            return None if zero(r) else Q(0) if r > 0 else ('inf', None)
    if isinstance(b, Q) and b.denominator == 1 and abs(b) < 2000 and isinstance(a, Q): return a ** int(b)
    if isinstance(b, Q) and b.denominator == 1 and abs(b) < 10 ** 6: return clean(mp.mpc(num(a)) ** int(b))
    try: z = mp.exp(num(b) * mp.log(mp.mpc(num(a))))
    except (OverflowError, ValueError): return None
    if a == -1 and isinstance(b, Q): z = mp.expjpi(num(b))
    return clean(mp.mpc(z))

def one(f):
    def g(x):
        if isinstance(x, tuple): return None
        try: y = clean(mp.mpc(f(num(x)))); return None if y is not None and abs(y) > mp.mpf(10) ** 30 else y
        except (ValueError, ZeroDivisionError, OverflowError, mp.libmp.NoConvergence, TypeError): return None
    return g
def inv(f):
    def g(x):
        if isinstance(x, tuple): return f(Q(0))
        if blurred(x): return None
        if zero(x): return f(('inf', None))
        return f(1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
    return g
def log(x):
    if isinstance(x, tuple): return ('inf', mp.mpf(1))
    if blurred(x): return None
    return ('inf', mp.mpf(-1)) if zero(x) else clean(mp.log(mp.mpc(num(x)))) if x != 1 else Q(0)
def tan_(x): c = mp.cos(num(x)); return ('inf', None) if abs(c) < TINY else clean(mp.mpc(mp.sin(num(x)) / c))
def cot_(x): s = mp.sin(num(x)); return ('inf', None) if abs(s) < TINY else clean(mp.mpc(mp.cos(num(x)) / s))
def rec(f):
    def g(x):
        if isinstance(x, tuple): return None
        v = f(num(x))
        if abs(v) > mp.mpf(10) ** 25: return None
        return ('inf', None) if abs(v) < TINY else clean(mp.mpc(1) / v)
    return g
def atan(x):
    if isinstance(x, tuple): return clean(mp.mpc(x[1] * mp.pi / 2)) if x[1] is not None and real(x[1]) else None
    return None if isinstance(x, mp.mpc) and zero(abs(x.real)) and zero(abs(abs(x.imag) - 1)) else clean(mp.mpc(mp.atan(num(x))))
def acot(x):
    if isinstance(x, tuple): return Q(0)
    return mp.pi / 2 if zero(x) else atan(1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def asin(x):
    if isinstance(x, tuple): return None
    return clean(mp.mpc(mp.asin(mp.mpc(num(x)) if not (real(x) and abs(x) <= 1) else num(x))))
def acos(x):
    if isinstance(x, tuple): return mp.pi / 2 if x[1] is None else None
    return clean(mp.mpc(mp.acos(mp.mpc(num(x)) if not (real(x) and abs(x) <= 1) else num(x))))
def asec(x): return ('inf', None) if not isinstance(x, tuple) and zero(x) else acos(Q(0) if isinstance(x, tuple) else 1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def acsc(x): return ('inf', None) if not isinstance(x, tuple) and zero(x) else asin(Q(0) if isinstance(x, tuple) else 1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def atanh(x):
    if isinstance(x, tuple): return None
    if real(x) and zero(abs(x) - 1): return ('inf', mp.mpf(sgn(x))) if isinstance(x, Q) else None
    return clean(mp.mpc(mp.atanh(mp.mpc(num(x)) if not (real(x) and abs(x) < 1) else num(x))))
def acoth(x): return None if not isinstance(x, tuple) and zero(x) else atanh(Q(0) if isinstance(x, tuple) else 1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def acosh(x): return None if isinstance(x, tuple) else clean(mp.mpc(mp.acosh(mp.mpc(num(x)) if not (real(x) and x >= 1) else num(x))))
def asech(x): return ('inf', mp.mpf(1)) if not isinstance(x, tuple) and zero(x) else acosh(Q(0) if isinstance(x, tuple) else 1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def asinh(x): return None if isinstance(x, tuple) else clean(mp.mpc(mp.asinh(num(x))))
def acsch(x): return ('inf', None) if not isinstance(x, tuple) and zero(x) else asinh(Q(0) if isinstance(x, tuple) else 1 / x if isinstance(x, Q) else clean(mp.mpc(1) / x))
def sin_(x):
    if isinstance(x, tuple): return None
    return Q(0) if zero(x) else clean(mp.mpc(mp.sin(num(x))))
def whole_gamma(x):
    if isinstance(x, tuple): return None
    if real(x) and near_whole(x) is not None and near_whole(x) <= 0: return ('inf', None)
    if isinstance(x, Q) and x.denominator == 1 and x < 300: return Q(int(mp.factorial(int(x) - 1)))
    return clean(mp.mpc(mp.gamma(num(x))))
def polygamma(n, x):
    if not (is_num(n) and real(n) and near_whole(n) is not None and near_whole(n) >= 0 and is_num(x)): return None
    if real(x) and near_whole(x) is not None and near_whole(x) <= 0: return ('inf', None)
    return clean(mp.mpc(mp.polygamma(near_whole(n), num(x))))
def round_(x):
    if isinstance(x, Q):
        f = floor(x); d = x - f
        return f + (1 if d > Q(1, 2) or d == Q(1, 2) and f % 2 else 0)
    f = floor(x); d = x - int(f)
    if abs(d - mp.mpf(1) / 2) < TINY: return f + int(f) % 2
    return f + (1 if d > 0.5 else 0)
def parts(f):
    def g(x):
        if isinstance(x, tuple): return x if x[1] is not None else None
        if isinstance(x, mp.mpc): a, b = f(x.real), f(x.imag); return None if a is None or b is None else a if b == 0 else mp.mpc(num(a), num(b))
        return f(x)
    return g
def prime(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True
DOMAINS = {'Integers': (1, 0), 'Rationals': (2, 0), 'Reals': (3, 0), 'Algebraics': (4, 0), 'Complexes': (5, 0), 'Primes': (0, 0), 'Booleans': (6, 0)}
for s_, v_ in (('Positive', 1), ('Negative', -1), ('NonNegative', 2), ('NonPositive', -2)):
    for d_, n_ in (('Integers', 1), ('Rationals', 2), ('Reals', 3)): DOMAINS[s_ + d_] = (n_, v_)
def element(x, d):
    if d not in DOMAINS: return None
    kind, sign = DOMAINS[d]
    if kind == 6: return isinstance(x, bool)
    if isinstance(x, bool) or isinstance(x, tuple): return False
    if x is None: return None
    if sign and not (real(x) and {1: sgn(x) > 0, -1: sgn(x) < 0, 2: sgn(x) >= 0, -2: sgn(x) <= 0}[sign]): return False
    if kind == 5: return True
    if kind == 3: return real(x)
    n = near_whole(x) if real(x) else None
    if kind == 1: return n is not None
    if kind == 0: return n is not None and prime(n)
    if isinstance(x, Q) or n is not None: return True
    return False if kind == 2 and not real(x) else None
def relation(name, a, b):
    if a is None or b is None: return None
    if isinstance(a, bool) or isinstance(b, bool): return {'Equal': a is b, 'Unequal': a is not b}.get(name) if isinstance(a, bool) and isinstance(b, bool) else None
    if isinstance(a, list) or isinstance(b, list): return None
    if name in ('Equal', 'Unequal'):
        if isinstance(a, tuple) or isinstance(b, tuple): same = isinstance(a, tuple) and isinstance(b, tuple) and a[1] is not None and b[1] is not None and zero(a[1] - b[1]); return None if not same and isinstance(a, tuple) and isinstance(b, tuple) and (a[1] is None or b[1] is None) else same == (name == 'Equal')
        d = add([a, mul([Q(-1), b])]); return (d is not None and zero(d)) == (name == 'Equal')
    def line(x): return (None if x[1] is None or not real(x[1]) else ('far', 1 if x[1] > 0 else -1)) if isinstance(x, tuple) else x if real(x) else None
    p, q = line(a), line(b)
    if p is None or q is None: return None
    if isinstance(p, tuple) or isinstance(q, tuple): c = (p[1] if isinstance(p, tuple) else 0) - (q[1] if isinstance(q, tuple) else 0); c = (c > 0) - (c < 0)
    else: c = cmp(p, q)
    return {'Less': c < 0, 'LessEqual': c <= 0, 'Greater': c > 0, 'GreaterEqual': c >= 0}[name]
ORDERS = ('Equal', 'Unequal', 'Less', 'LessEqual', 'Greater', 'GreaterEqual')
def all_of(xs): return False if any(x is False for x in xs) else True if all(x is True for x in xs) else None

ONE = {
    'Sin': sin_, 'Cos': one(mp.cos), 'Tan': lambda x: None if isinstance(x, tuple) else tan_(x), 'Cot': lambda x: None if isinstance(x, tuple) else cot_(x), 'Sec': rec(mp.cos), 'Csc': rec(mp.sin), 'Sinh': one(mp.sinh), 'Cosh': one(mp.cosh), 'Tanh': lambda x: None if isinstance(x, tuple) else None if abs(mp.cosh(num(x))) < TINY else clean(mp.mpc(mp.tanh(num(x)))),
    'Coth': lambda x: None if isinstance(x, tuple) else ('inf', None) if zero(mp.sinh(num(x))) else clean(mp.mpc(1) / mp.tanh(num(x))) if abs(mp.cosh(num(x))) > TINY else Q(0), 'Sech': rec(mp.cosh), 'Csch': rec(mp.sinh), 'ArcSin': asin, 'ArcCos': acos, 'ArcCot': acot, 'ArcSec': asec, 'ArcCsc': acsc, 'ArcSinh': asinh, 'ArcCosh': acosh, 'ArcTanh': atanh, 'ArcCoth': acoth, 'ArcSech': asech, 'ArcCsch': acsch,
    'Erf': one(mp.erf), 'Erfc': one(mp.erfc), 'Erfi': one(mp.erfi), 'Gamma': whole_gamma, 'Factorial': lambda x: None if isinstance(x, tuple) else whole_gamma(x + 1), 'ExpIntegralEi': one(mp.ei), 'LogIntegral': one(mp.li), 'SinIntegral': one(mp.si), 'CosIntegral': one(mp.ci), 'SinhIntegral': one(mp.shi), 'CoshIntegral': one(mp.chi),
    'Sinc': lambda x: None if isinstance(x, tuple) else Q(1) if zero(x) else clean(mp.mpc(mp.sin(num(x)) / num(x))), 'Haversine': one(lambda x: (1 - mp.cos(x)) / 2), 'InverseHaversine': one(lambda x: 2 * mp.asin(mp.sqrt(mp.mpc(x)))), 'Gudermannian': one(lambda x: 2 * mp.atan(mp.tanh(x / 2))), 'LogisticSigmoid': one(lambda x: 1 / (1 + mp.exp(-x))),
    'Zeta': one(mp.zeta), 'DirichletEta': one(mp.altzeta), 'LogGamma': one(mp.loggamma), 'Fibonacci': one(mp.fib), 'ProductLog': one(mp.lambertw), 'EllipticK': one(mp.ellipk), 'EllipticE': one(mp.ellipe), 'DawsonF': one(lambda z: mp.sqrt(mp.pi) / 2 * mp.exp(-z * z) * mp.erfi(z)),
    'CatalanNumber': one(lambda n: mp.gamma(2 * n + 1) / mp.gamma(n + 1) / mp.gamma(n + 2)), 'Subfactorial': one(lambda n: mp.gammainc(n + 1, -1) / mp.e), 'Factorial2': one(mp.fac2),
    'Exp': lambda x: power(mp.e, x),
}
def call(name, a):
    """A function of values."""
    n = len(a)
    if name == 'List': return list(a)
    if name in ('And', 'Or', 'Not', 'Xor', 'Implies', 'Equivalent', 'Nand', 'Nor'):
        if any(not isinstance(x, bool) and x is not None for x in a): return None
        if name == 'And': return all_of(a)
        if name == 'Or': return True if any(x is True for x in a) else False if all(x is False for x in a) else None
        if None in a: return None
        return {'Not': lambda: not a[0], 'Xor': lambda: sum(a) % 2 == 1, 'Implies': lambda: not a[0] or a[1], 'Equivalent': lambda: len(set(a)) < 2, 'Nand': lambda: not all(a), 'Nor': lambda: not any(a)}[name]()
    if name in ORDERS:
        if name == 'Unequal': return all_of([relation(name, a[i], a[j]) for i in range(n) for j in range(i)])
        return all_of([relation(name, a[i], a[i + 1]) for i in range(n - 1)])
    if name in ('Max', 'Min'):
        if any(x is None or isinstance(x, (bool, list)) for x in a): return None
        far = [x for x in a if isinstance(x, tuple)]
        if any(x[1] is None or not real(x[1]) for x in far) or any(not real(x) for x in a if not isinstance(x, tuple)): return None
        want = 1 if name == 'Max' else -1
        if any((x[1] > 0) == (want > 0) for x in far): return ('inf', mp.mpf(want))
        best = None
        for x in a:
            if not isinstance(x, tuple) and (best is None or cmp(x, best) == want): best = x
        return best if best is not None else far[0] if far else ('inf', mp.mpf(-want))
    if any(x is None or isinstance(x, (bool, list)) for x in a): return None
    if name == 'Plus': return add(a)
    if name == 'Times': return mul(a)
    if name == 'Power' and n == 2: return power(a[0], a[1])
    if name == 'Rational' and n == 2: return Q(a[0], a[1])
    if name == 'Complex' and n == 2: return clean(mp.mpc(num(a[0]), num(a[1])))
    if name == 'DirectedInfinity':
        if n == 0: return ('inf', None)
        return None if isinstance(a[0], tuple) or zero(a[0]) else ('inf', clean(mp.mpc(num(a[0]) / abs(num(a[0])))))
    if name == 'Abs' and n == 1: return ('inf', mp.mpf(1)) if isinstance(a[0], tuple) else abs(a[0])
    if name == 'Sign' and n == 1: return (a[0][1] if isinstance(a[0], tuple) else Q(sgn(a[0])) if real(a[0]) else clean(a[0] / abs(a[0])))
    if name == 'Log' and n == 2: p, q = log(a[1]), log(a[0]); return None if isinstance(p, tuple) or isinstance(q, tuple) or p is None or q is None or zero(q) else clean(mp.mpc(num(p)) / num(q))
    if name == 'Log' and n == 1: return log(a[0])
    if name == 'ArcTan' and n == 1: return atan(a[0])
    if name == 'ArcTan' and n == 2:
        x, y = a
        if isinstance(x, tuple) or isinstance(y, tuple) or not (real(x) and real(y)) or zero(x) and zero(y): return None
        return clean(mp.mpc(mp.atan2(num(y) if not zero(y) else mp.mpf(0), num(x) if not zero(x) else mp.mpf(0))))
    if name in ONE and n == 1: return ONE[name](a[0])
    if any(isinstance(x, tuple) for x in a): return None
    x = a[0] if a else None
    if n == 1:
        if name == 'Arg': return Q(0) if zero(x) else clean(mp.mpc(mp.arg(mp.mpc(num(x))))) if not real(x) else Q(0) if x > 0 else +mp.pi
        if name == 'Re': return x.real if isinstance(x, mp.mpc) else x
        if name == 'Im': return x.imag if isinstance(x, mp.mpc) else Q(0)
        if name == 'Conjugate': return mp.conj(x) if isinstance(x, mp.mpc) else x
        if name == 'Floor': return parts(floor)(x)
        if name == 'Ceiling': return parts(lambda u: -floor(-u))(x)
        if name == 'Round': return parts(round_)(x)
        if name == 'IntegerPart': return parts(lambda u: floor(u) if sgn(u) >= 0 else -floor(-u))(x)
        if name == 'FractionalPart': w = call('IntegerPart', a); return add([x, mul([Q(-1), w])])
        if name == 'KroneckerDelta': return Q(1 if zero(x) else 0)
        if name == 'Unitize': return Q(0 if zero(x) else 1)
        if name in ('Positive', 'Negative', 'NonNegative', 'NonPositive'): return None if not real(x) else {'Positive': sgn(x) > 0, 'Negative': sgn(x) < 0, 'NonNegative': sgn(x) >= 0, 'NonPositive': sgn(x) <= 0}[name]
        if name in ('RealAbs', 'RealSign', 'Ramp', 'CubeRoot', 'SquareWave', 'TriangleWave', 'SawtoothWave', 'MoebiusMu', 'EulerPhi') and not real(x): return None
        if name == 'RealAbs': return abs(x)
        if name == 'RealSign': return Q(sgn(x))
        if name == 'Ramp': return x if sgn(x) > 0 else Q(0)
        if name == 'CubeRoot': return call('Surd', [x, Q(3)])
        if name == 'SawtoothWave': return add([x, -floor(x)])
        if name == 'SquareWave': return Q(1) if sgn(add([x, -floor(x), Q(-1, 2)])) < 0 else Q(-1)
        if name == 'TriangleWave': u = add([x, Q(1, 4)]); v = add([u, -floor(u), Q(-1, 2)]); return add([Q(1), mul([Q(-4), abs(v)])])
        if name == 'EulerPhi':
            m = near_whole(x)
            if m is None or abs(m) > 10 ** 6: return None
            m = abs(m); return Q(sum(1 for i in range(1, m + 1) if __import__('math').gcd(i, m) == 1)) if m else Q(0)
        if name == 'MoebiusMu':
            m = near_whole(x)
            if m is None or m == 0: return Q(0) if m == 0 else None
            m, s, d = abs(m), 1, 2
            while m > 1:
                if m % d == 0:
                    m //= d; s = -s
                    if m % d == 0: return Q(0)
                d += 1
            return Q(s)
    if name in ('UnitStep', 'HeavisideTheta', 'DiracDelta', 'DiscreteDelta', 'UnitBox', 'UnitTriangle', 'HeavisidePi', 'HeavisideLambda', 'RampAll'):
        if name == 'DiscreteDelta': return Q(1 if all(zero(x) for x in a) else 0)
        if any(not real(x) for x in a): return None
        if name == 'UnitStep': return Q(1 if all(sgn(x) >= 0 for x in a) else 0)
        if name == 'HeavisideTheta': return Q(0) if any(sgn(x) < 0 for x in a) else None if any(zero(x) for x in a) else Q(1)
        if name == 'DiracDelta': return Q(0) if any(not zero(x) for x in a) else None
        half = Q(1, 2)
        if name in ('UnitBox', 'HeavisidePi'):
            c = [cmp(abs(x), half) for x in a]
            return Q(0) if any(s > 0 for s in c) else None if name == 'HeavisidePi' and 0 in c else Q(1)
        return mul([Q(0) if cmp(abs(x), Q(1)) >= 0 else add([Q(1), mul([Q(-1), abs(x)])]) for x in a])
    if name == 'KroneckerDelta': return Q(1 if all(zero(add([x, mul([Q(-1), y])])) for y in a[1:]) else 0)
    if name == 'Unitize' and n == 2: return None if not real(a[1]) else Q(0 if cmp(abs(x), a[1]) < 0 else 1)
    if name == 'Mod' and n in (2, 3):
        if not (real(x) and real(a[1])) or zero(a[1]) or n == 3 and not real(a[2]): return None
        d = a[2] if n == 3 else Q(0); q = mul([add([x, mul([Q(-1), d])]), power(a[1], Q(-1))]); return add([x, mul([Q(-1), a[1], floor(q)])])
    if name == 'Quotient' and n in (2, 3):
        if not (real(x) and real(a[1])) or zero(a[1]) or n == 3 and not real(a[2]): return None
        d = a[2] if n == 3 else Q(0); return floor(mul([add([x, mul([Q(-1), d])]), power(a[1], Q(-1))]))
    if name == 'Surd' and n == 2:
        m = near_whole(a[1]) if real(a[1]) else None
        if m is None or m == 0 or not real(x) or sgn(x) < 0 and m % 2 == 0: return None
        if zero(x): return Q(0) if m > 0 else ('inf', None)
        return clean(mp.mpc(sgn(x) * mp.mpf(abs(num(x))) ** (mp.mpf(1) / m)))
    if name == 'Clip':
        lo, hi = Q(-1), Q(1)
        return None if n != 1 or not real(x) else lo if cmp(x, lo) < 0 else hi if cmp(x, hi) > 0 else x
    try:
        v = [num(x) for x in a]
        if name == 'Binomial' and n == 2:
            if all(isinstance(x, Q) and x.denominator == 1 for x in a): return Q(int(mp.nint(mp.binomial(int(a[0]), int(a[1]))))) if not (a[0] < 0 and a[1] < 0) else Q((-1) ** int(a[0] - a[1]) * int(mp.nint(mp.binomial(-int(a[1]) - 1, -int(a[0]) - 1)))) if a[0] >= a[1] else Q(0)
            return clean(mp.mpc(mp.binomial(*v)))
        if name == 'Beta' and n == 2: return clean(mp.mpc(mp.beta(*v)))
        if name == 'Beta' and n == 3: return clean(mp.mpc(mp.betainc(v[1], v[2], 0, v[0])))
        if name == 'BetaRegularized' and n == 3: return clean(mp.mpc(mp.betainc(v[1], v[2], 0, v[0], regularized=True)))
        if name == 'Gamma' and n == 2: return clean(mp.mpc(mp.gammainc(*v)))
        if name == 'GammaRegularized' and n == 2: return clean(mp.mpc(mp.gammainc(*v) / mp.gamma(v[0])))
        if name == 'Pochhammer' and n == 2: return clean(mp.mpc(mp.rf(*v)))
        if name == 'FactorialPower' and n == 2: return clean(mp.mpc(mp.ff(*v)))
        if name == 'PolyGamma' and n == 2: return polygamma(a[0], a[1])
        if name == 'PolyGamma' and n == 1: return polygamma(Q(0), a[0])
        if name == 'HarmonicNumber' and n == 1: return clean(mp.mpc(mp.harmonic(v[0])))
        if name == 'HarmonicNumber' and n == 2: return clean(mp.mpc(mp.zeta(v[1]) - mp.zeta(v[1], v[0] + 1))) if v[1] != 1 else clean(mp.mpc(mp.harmonic(v[0])))
        if name in ('HurwitzZeta', 'Zeta') and n == 2: return clean(mp.mpc(mp.zeta(*v)))
        if name == 'PolyLog' and n == 2: return clean(mp.mpc(mp.polylog(*v)))
        if name == 'BesselJ' and n == 2: return clean(mp.mpc(mp.besselj(*v)))
        if name == 'BesselY' and n == 2: return clean(mp.mpc(mp.bessely(*v)))
        if name == 'BesselI' and n == 2: return clean(mp.mpc(mp.besseli(*v)))
        if name == 'BesselK' and n == 2: return clean(mp.mpc(mp.besselk(*v)))
        if name == 'Hypergeometric0F1' and n == 2: return clean(mp.mpc(mp.hyp0f1(*v)))
        if name == 'Hypergeometric1F1' and n == 3: return clean(mp.mpc(mp.hyp1f1(*v)))
        if name == 'Hypergeometric2F1' and n == 4: return clean(mp.mpc(mp.hyp2f1(*v)))
        if name == 'HypergeometricU' and n == 3: return clean(mp.mpc(mp.hyperu(*v)))
        if name == 'ChebyshevT' and n == 2: return clean(mp.mpc(mp.chebyt(*v)))
        if name == 'ChebyshevU' and n == 2: return clean(mp.mpc(mp.chebyu(*v)))
        if name == 'LegendreP' and n == 2: return clean(mp.mpc(mp.legendre(*v)))
        if name == 'LegendreP' and n == 3: return clean(mp.mpc(mp.legenp(*v, type=2)))
        if name == 'LegendreP' and n == 4 and v[2] in (2, 3): return clean(mp.mpc(mp.legenp(v[0], v[1], v[3], type=int(v[2]))))
        if name == 'LegendreQ' and n == 2: return clean(mp.mpc(mp.legenq(v[0], 0, v[1], type=2)))
        if name == 'GegenbauerC' and n == 3: return clean(mp.mpc(mp.gegenbauer(*v)))
        if name == 'HermiteH' and n == 2: return clean(mp.mpc(mp.hermite(*v)))
        if name == 'LaguerreL' and n == 2: return clean(mp.mpc(mp.laguerre(v[0], 0, v[1])))
        if name == 'LaguerreL' and n == 3: return clean(mp.mpc(mp.laguerre(*v)))
        if name == 'JacobiP' and n == 4: return clean(mp.mpc(mp.jacobi(*v)))
        if name == 'Erf' and n == 2: return clean(mp.mpc(mp.erf(v[1]) - mp.erf(v[0])))
        if name == 'ExpIntegralE' and n == 2: return clean(mp.mpc(mp.expint(*v)))
        if name == 'Hypergeometric1F1Regularized' and n == 3: return clean(mp.mpc(mp.hyp1f1(*v) * mp.rgamma(v[1])))
        if name == 'Hypergeometric2F1Regularized' and n == 4: return clean(mp.mpc(mp.hyp2f1(*v) * mp.rgamma(v[2])))
        if name == 'Hypergeometric0F1Regularized' and n == 2: return clean(mp.mpc(mp.hyp0f1(*v) * mp.rgamma(v[0])))
        if name == 'StruveH' and n == 2: return clean(mp.mpc(mp.struveh(*v)))
        if name == 'StruveL' and n == 2: return clean(mp.mpc(mp.struvel(*v)))
        if name == 'CarlsonRC' and n == 2: return clean(mp.mpc(mp.elliprc(*v)))
        if name == 'Multinomial': s = mp.gamma(1 + sum(v)); [s := s / mp.gamma(1 + x) for x in v]; return clean(mp.mpc(s))
        if name == 'LerchPhi' and n == 3: return clean(mp.mpc(mp.lerchphi(*v)))
        if name == 'JacobiSN': return clean(mp.mpc(mp.ellipfun('sn', v[0], m=v[1])))
        if name == 'JacobiCN': return clean(mp.mpc(mp.ellipfun('cn', v[0], m=v[1])))
        if name == 'JacobiDN': return clean(mp.mpc(mp.ellipfun('dn', v[0], m=v[1])))
        if name in ('JacobiCD', 'JacobiCS', 'JacobiDC', 'JacobiDS', 'JacobiNC', 'JacobiND', 'JacobiNS', 'JacobiSC', 'JacobiSD'): return clean(mp.mpc(mp.ellipfun(name[6:].lower(), v[0], m=v[1])))
        if name == 'Cyclotomic': return None
    except (ValueError, ZeroDivisionError, OverflowError, mp.libmp.NoConvergence, TypeError, AssertionError): return None
    raise Unknown(name)
class Unknown(Exception): pass
CONSTANTS = {'Pi': mp.pi, 'E': mp.e, 'I': mp.mpc(0, 1), 'True': True, 'False': False, 'Infinity': ('inf', mp.mpf(1)), 'ComplexInfinity': ('inf', None), 'Indeterminate': None, 'Undefined': None, 'GoldenRatio': mp.phi, 'EulerGamma': mp.euler, 'Catalan': mp.catalan, 'Glaisher': mp.glaisher, 'Null': None, 'Degree': mp.pi / 180}
def value(t, env):
    """What t is for these letters."""
    if isinstance(t, str):
        if t in env: return env[t]
        if t in CONSTANTS: c = CONSTANTS[t]; return +c if isinstance(c, mp.ctx_mp_python._constant) else c
        raise Unknown(t)
    if not isinstance(t, tuple): return t
    h = t[0]
    if h == 'str': return None
    if isinstance(h, tuple):
        if h[0] == ('Derivative', Q(1)) and h[1] == 'Abs' and len(t) == 2: x = value(t[1], env); return Q(sgn(x)) if is_num(x) and real(x) and not zero(x) else None
        raise Unknown(str(h)[:40])
    if h in ('Element', 'NotElement'):
        xs = t[1][1:] if isinstance(t[1], tuple) and t[1][0] in ('Alternatives', 'List') else [t[1]]
        v = all_of([element(value(x, env), t[2]) for x in xs]); return v if h == 'Element' or v is None else not v
    if h == 'Inequality': return all_of([relation(t[i + 1], value(t[i], env), value(t[i + 2], env)) for i in range(1, len(t) - 2, 2)])
    if h == 'Piecewise':
        for row in t[1][1:]:
            c = value(row[2], env)
            if c is True: return value(row[1], env)
            if c is None: return None
        return value(t[2], env) if len(t) > 2 else Q(0)
    if h == 'If': c = value(t[1], env); return None if c is None else value(t[2], env) if c else value(t[3], env) if len(t) > 3 else None
    if h == 'Which':
        for i in range(1, len(t) - 1, 2):
            c = value(t[i], env)
            if c is not False: return value(t[i + 1], env) if c else None
        return None
    if h == 'Boole': c = value(t[1], env); return None if c is None else Q(1 if c else 0)
    if h == 'ConditionalExpression': return value(t[1], env) if value(t[2], env) is True else None
    if h == 'Hold': return value(t[1], env)
    if not isinstance(h, str): raise Unknown(str(h))
    return call(h, [value(a, env) for a in t[1:]])
def names(t, out=None):
    out = set() if out is None else out
    if isinstance(t, tuple):
        for a in t[1:]: names(a, out)
    elif isinstance(t, str): out.add(t)
    return out
def differ(u, v):
    """Whether two values surely differ. What has no value on the left side says nothing."""
    if u is None: return False
    if isinstance(u, tuple) and u[1] is None: return False
    if v is None: return True
    if isinstance(u, list) or isinstance(v, list):
        if not (isinstance(u, list) and isinstance(v, list) and len(u) == len(v)): return True
        return any(differ(a, b) for a, b in zip(u, v))
    if isinstance(u, bool) or isinstance(v, bool): return u is not v
    if isinstance(u, tuple) or isinstance(v, tuple):
        if not (isinstance(u, tuple) and isinstance(v, tuple)): return True
        return v[1] is not None and abs(num(u[1]) - num(v[1])) > 1e-9
    return abs(num(u) - num(v)) > mp.mpf(10) ** -12 * (1 + abs(num(u)))
def show(v): return 'none' if v is None else '{' + ','.join(show(x) for x in v) + '}' if isinstance(v, list) else str(v) if isinstance(v, (bool, Q)) else f'Infinity*{v[1] and mp.nstr(v[1], 5)}' if isinstance(v, tuple) else mp.nstr(v, 15)
if __name__ == '__main__':
    for s in ['Plus(Times(Complex(0,-2), n), Power(n, 2))', 'Piecewise(List(List(x, Less(x, 0))), Rational(1,2))', 'Derivative(1)[Abs][x]', 'Times(-1, Power(Times(-1, Power(-1, Rational(1,3))), Rational(3,4)), x)', '0.33334`', '1.5`20']:
        t = read(s); print(s, t, show(value(t, {'n': Q(3), 'x': Q(-1)})))
