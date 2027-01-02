# Writes symbloo/matrices/values.txt, from the top folder: random matrices, and behind each call the numbers that mpmath 1.3 and SymPy 1.14 have for it, with 40 digits.   python tools/matrices_values.py
import pathlib, random
import mpmath as mp
import sympy as sp

R = random.Random(20270103)
mp.mp.dps = 60
pick, chance = R.choice, lambda p: R.random() < p

def text(v):
    """As it is typed."""
    if isinstance(v, (list, tuple)): return '{' + ','.join(map(text, v)) + '}'
    if isinstance(v, sp.MatrixBase): return text(v.tolist())
    return str(v).replace('sqrt', 'Sqrt').replace('**', '^').replace(' ', '')
def number(z):
    """A number with 40 digits, in two parts if it is complex."""
    z = mp.mpmathify(sp.N(z, 60) if isinstance(z, sp.Basic) else z)
    re, im = (mp.nstr(v, 40, strip_zeros=True, min_fixed=-mp.inf, max_fixed=mp.inf) for v in (z.real, z.imag))
    return f'{re} {im}' if z.imag else re
def numbers(rows): return ' , '.join(number(v) for r in rows for v in r)
def near(m): return mp.matrix([[mp.mpmathify(sp.N(v, 60)) for v in r] for r in m.tolist()])
def rows_of(a): return [[a[i, j] for j in range(a.cols)] for i in range(a.rows)]

def whole(): return sp.Integer(R.randint(-5, 5))
def fraction(): return sp.Rational(R.randint(-9, 9), R.randint(1, 6))
def gaussian(): return R.randint(-3, 3) + R.randint(-3, 3) * sp.I
def matrix(m, n, of, rank=None):
    """A random one, or one in which only so many rows do not follow from the others."""
    if rank is None or rank >= min(m, n): return sp.Matrix(m, n, lambda i, j: of())
    return sp.Matrix(m, rank, lambda i, j: of()) * sp.Matrix(rank, n, lambda i, j: of())

def lines():
    for _ in range(40):
        m, n = R.randint(1, 4), R.randint(1, 4)
        a = matrix(m, n, pick([whole, fraction, gaussian]), pick([None, None, 1, 2]))
        s = mp.svd_c(near(a), compute_uv=False)
        most = max(s)
        kept = [v for v in s if v > most * mp.mpf(10) ** -40]
        if kept: yield f'SingularValueList(N({text(a)},40))', [kept]
    for _ in range(40):
        n = R.randint(1, 4)
        a = matrix(n, n, pick([whole, fraction, gaussian])) / 3
        yield f'MatrixExp(N({text(a)},40))', rows_of(mp.expm(near(a), method='taylor'))
        if n < 3: yield f'N(MatrixExp({text(a)}),40)', rows_of(mp.expm(near(a), method='taylor'))
        if chance(.5): yield f'MatrixFunction(Cos,N({text(a)},40))', rows_of(mp.cosm(near(a)))
    for _ in range(30):
        # With eigenvalues above 0, for a logarithm jumps below.
        n = R.randint(1, 3)
        a = matrix(n, n, whole)
        a = a * a.T + sp.eye(n) / 2
        yield f'MatrixLog(N({text(a)},40))', rows_of(mp.logm(near(a)))
        yield f'MatrixPower(N({text(a)},40),1/2)', rows_of(mp.sqrtm(near(a)))
        yield f'CholeskyDecomposition({text(a)})', a.cholesky().T.tolist()
    for _ in range(40):
        a = matrix(R.randint(1, 3), R.randint(1, 4), pick([whole, fraction]), pick([None, None, 1, 2]))
        yield f'PseudoInverse({text(a)})', a.pinv().tolist()
        b = matrix(R.randint(3, 4), R.randint(1, 3), whole)
        if b.rank() == b.cols: yield f'Last(QRDecomposition({text(b)}))', b.QRdecomposition()[1].tolist()
    for _ in range(40):
        n = R.randint(1, 5)
        a, b = matrix(n, n, pick([whole, fraction, gaussian])), matrix(2, 2, whole)
        yield f'{{{{Permanent({text(a)})}}}}', [[sp.expand(a.per())]]
        yield f'Adjugate({text(a)})', a.adjugate().applyfunc(sp.expand).tolist()
        yield f'KroneckerProduct({text(a)},{text(b)})', sp.kronecker_product(a, b).applyfunc(sp.expand).tolist()
    for _ in range(25):
        # A turn about an axis is the exponential of the cross product with it.
        w, t = [R.randint(-4, 4) for _ in range(3)], sp.Rational(R.randint(-20, 20), 7)
        if not any(w): continue
        x, y, z = w
        yield f'N(RotationMatrix({text(t)},{text(w)}),40)', rows_of(mp.expm(near(sp.Matrix([[0, -z, y], [z, 0, -x], [-y, x, 0]])) * mp.mpf(t.p) / t.q / mp.sqrt(x * x + y * y + z * z), method='taylor'))
    for _ in range(25):
        r, s = R.randint(0, 6), pick([sp.Rational(R.randint(1, 60), 10), sp.Integer(R.randint(1, 400))])
        t = mp.mpf(s.p) ** 2 / s.q ** 2
        bell = [mp.besseli(k, t) * mp.exp(-t) for k in range(-r, r + 1)]
        yield f'GaussianMatrix({{{{{r}}},{text(s)}}})', [[v / mp.fsum(bell) for v in bell]]

if __name__ == '__main__':
    rows = [f'{call}\t{numbers(value)}\n' for call, value in lines()]
    pathlib.Path('symbloo/matrices/values.txt').write_text(''.join(rows), encoding='utf-8', newline='\n')
    print(len(rows), 'lines,', sum(map(len, rows)) // 1024, 'KB')
