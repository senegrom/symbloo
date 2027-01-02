# Writes symbloo/matrices/reference.txt, from the top folder: the inputs in tools/matrices_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# Only what 3.2.0 knows is asked; what it does not know is proven in other ways. It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/matrices_table.py FOLDER
import pathlib, random, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p
def listed(xs): return '{' + ','.join(map(str, xs)) + '}'
def small(a=-4, b=4): return R.randint(a, b)
def fraction(): return pick([str(small()), str(small()), f'{small(-7, 7)}/{R.randint(2, 5)}'])
def letter(): return pick(['a', 'b', 'c', 'x', '0', '1', '2', '-1', 'a+1', '3'])
def complex_number(): return pick([str(small()), f'{small()}{pick("+-")}{R.randint(1, 3)}*I', 'I', '-I'])
def decimal(): return pick([f'{R.uniform(-5, 5):.1f}', f'{R.uniform(-5, 5):.1f}', str(small())])
KIND = [small, small, fraction, letter, letter, complex_number]
def rows(m, n, of): return [[str(of()) for _ in range(n)] for _ in range(m)]
def table(r): return listed(map(listed, r))
def matrix(m, n, of=None): return table(rows(m, n, of or pick(KIND)))
def vector(n, of=None): of = of or pick(KIND); return listed(of() for _ in range(n))
def square(of=None, most=3): n = R.randint(1, most); return matrix(n, n, of)

def like_itself(n, of, sign=''):
    """Symmetric, or antisymmetric with a minus."""
    r = rows(n, n, of)
    for i in range(n):
        for j in range(i): r[i][j] = f'-({r[j][i]})' if sign else r[j][i]
        if sign: r[i][i] = '0'
    return r
def questions():
    n = R.randint(1, 3)
    triangle = lambda up: [[v if (j >= i if up else j <= i) else '0' for j, v in enumerate(r)] for i, r in enumerate(rows(n, n, pick(KIND)))]
    m = pick([lambda: matrix(R.randint(1, 3), R.randint(1, 3)), lambda: table(like_itself(n, pick(KIND))), lambda: table(like_itself(n, pick(KIND), '-')), lambda: table(triangle(True)), lambda: table(triangle(False)), lambda: pick(['{{3/5,4/5},{-4/5,3/5}}', '{{0,1},{1,0}}', '{{1,I},{-I,1}}', '{{2,1+I},{1-I,3}}', '{{Cos(t),-Sin(t)},{Sin(t),Cos(t)}}', 'IdentityMatrix(3)', '{{0,I},{-I,0}}', '{{1,1},{1,-1}}/Sqrt(2)', '{{1.0,0.5},{0.5,1.0}}', 'HilbertMatrix(3)', '{1,2,3}', 'x', '{{1,2},{3}}'])])()
    return pick([lambda: f'{pick(["SquareMatrixQ", "SymmetricMatrixQ", "AntisymmetricMatrixQ", "HermitianMatrixQ", "AntihermitianMatrixQ", "NormalMatrixQ", "OrthogonalMatrixQ", "UnitaryMatrixQ"])}({m})', lambda: f'{pick(["UpperTriangularMatrixQ", "LowerTriangularMatrixQ", "DiagonalMatrixQ"])}({m}{pick(["", "", ",1", ",-1"])})', lambda: f'{pick(["PositiveDefiniteMatrixQ", "NegativeDefiniteMatrixQ", "PositiveSemidefiniteMatrixQ", "NegativeSemidefiniteMatrixQ"])}({pick([m, table(like_itself(n, small))])})',
                 lambda: f'ArrayQ({pick([m, vector(3), "{{{1,2},{3,4}},{{5,6},{7,8}}}", "{{1,2},{3}}"])}{pick(["", ",1", ",2", ",2,NumberQ", ",_,IntegerQ"])})'])()
def built():
    n = R.randint(1, 4)
    return pick([lambda: f'{pick(["UpperTriangularize", "LowerTriangularize"])}({matrix(R.randint(1, 4), R.randint(1, 4))}{pick(["", "", ",1", ",-1", ",2"])})', lambda: f'{pick(["HankelMatrix", "ToeplitzMatrix"])}({pick([str(n), vector(n), vector(3) + "," + vector(R.randint(1, 4))])})', lambda: f'Diagonal({matrix(R.randint(1, 4), R.randint(1, 4))}{pick(["", "", ",1", ",-1", ",2"])})', lambda: f'PauliMatrix({R.randint(0, 4)})', lambda: f'FourierMatrix({R.randint(1, 4)})',
                 lambda: f'ArrayFlatten({listed([listed([matrix(2, 2), pick(["0", "a", matrix(2, 2)])]), listed([pick(["0", "1", matrix(2, 2)]), matrix(2, 2)])])})', lambda: f'Cofactor({matrix(3, 3)},{{{R.randint(1, 3)},{R.randint(1, 3)}}})'])()
def products():
    m, n = R.randint(1, 3), R.randint(1, 3)
    return pick([lambda: f'KroneckerProduct({matrix(m, n)},{matrix(R.randint(1, 2), 2)})', lambda: f'KroneckerProduct({vector(m)},{vector(n)})', lambda: f'TensorProduct({pick([vector(m), matrix(m, n)])},{pick([vector(2), matrix(2, 2), "x", "3"])})', lambda: f'Projection({vector(n)},{vector(n, pick([small, fraction]))})', lambda: f'Orthogonalize({matrix(R.randint(1, 3), R.randint(2, 3), pick([small, small, fraction]))})', lambda: f'Adjugate({square()})'])()
def decompositions():
    n = R.randint(2, 3)
    low = lambda: f'{matrix(3, 2, small)}.{matrix(2, 3, small)}'
    return pick([lambda: f'QRDecomposition({pick([matrix(R.randint(1, 3), R.randint(1, 3), small), matrix(2, 2)])})', lambda: f'LUDecomposition({matrix(n, n, pick([small, fraction]))})', lambda: f'PseudoInverse({pick([matrix(R.randint(1, 3), R.randint(1, 3), pick([small, fraction])), low()])})', lambda: f'LeastSquares({matrix(3, 2, small)},{vector(3, small)})', lambda: f'MatrixMinimalPolynomial({pick([square(small), low()])},x)',
                 lambda: f'SingularValueList({pick([matrix(2, 2, small), matrix(R.randint(1, 3), 2, small)])})', lambda: f'Eigensystem({matrix(2, 2, pick([small, small, letter]))})', lambda: f'CholeskyDecomposition({pick(["{{2,1},{1,3}}", "{{4,2},{2,5}}", "{{2,1,0},{1,2,1},{0,1,2}}", "{{a,b},{b,c}}", "{{4,2.0},{2,5}}", "{{2,I},{-I,2}}"])})'])()
def decimals():
    n = R.randint(1, 3)
    return pick([lambda: f'{pick(["SingularValueList", "PseudoInverse"])}({matrix(R.randint(1, 3), R.randint(1, 3), decimal)})', lambda: f'LeastSquares({matrix(3, 2, decimal)},{vector(3, decimal)})', lambda: f'MatrixExp({matrix(n, n, decimal)})', lambda: f'{pick(["Adjugate", "Det", "Inverse"])}({matrix(n, n, decimal)})'])()
def functions():
    k = pick(['1', '2', '-1', 'a', '0', '1/2'])
    m = pick([lambda: f'{{{{{k},{small()}}},{{0,{k}}}}}', lambda: f'{{{{{small()},{small()}}},{{0,{small()}}}}}', lambda: '{{0,1},{-1,0}}', lambda: f'{{{{0,{k}}},{{{k},0}}}}', lambda: f'{{{{{k},1,0}},{{0,{k},1}},{{0,0,{k}}}}}', lambda: '{{1,2},{2,4}}'])()
    return pick([lambda: f'MatrixExp({m})', lambda: f'MatrixExp({m}*t)', lambda: f'MatrixPower({m},{pick(["2", "-1", "3"])})'])()
def cube(of=None): of = of or pick([small, letter]); return listed(matrix(2, 2, of) for _ in range(2))
def tensors():
    return pick([lambda: f'Symmetrize({pick([matrix(2, 2), cube()])}{pick(["", ",Antisymmetric({1,2})", ",Symmetric({1,2})"])})', lambda: f'TensorContract({pick([cube(), matrix(2, 2)])},{{{{1,2}}}})', lambda: f'TensorTranspose({cube()},{pick(["{2,1,3}", "{3,1,2}", "{1,3,2}", "{2,3,1}"])})', lambda: f'Transpose({cube()},{pick(["{2,1,3}", "{3,1,2}", "{1,3,2}", "{2,3,1}"])})', lambda: f'{pick(["TensorRank", "TensorDimensions"])}({pick([cube(), matrix(2, 3), vector(3), "a", "5"])})',
                 lambda: f'LeviCivitaTensor({R.randint(1, 3)}{pick([",List", ",List", ""])})', lambda: f'HodgeDual({pick([vector(3), table(like_itself(3, small, "-")), vector(2)])})', lambda: f'TensorSymmetry({pick([table(like_itself(3, small)), table(like_itself(3, small, "-")), matrix(2, 2)])})', lambda: f'ArrayReduce({pick(["Total", "f", "Max"])},{cube(small)},{R.randint(1, 3)})'])()
def maps():
    v = lambda n: vector(n, pick([small, small, letter]))
    f = pick([lambda: f'TranslationTransform({v(2)})', lambda: f'ScalingTransform({v(2)})', lambda: f'RotationTransform({pick(["t", "Pi/2", "Pi/3"])})', lambda: f'ShearingTransform({pick(["t", "Pi/4"])},{{1,0}},{{0,1}})'])
    return pick([lambda: f'RotationMatrix({pick(["t", "Pi/3", "Pi/2", "0.5"])})', f, f, lambda: f'{f()}[{v(2)}]', lambda: f'{f()}[{v(2)}]', lambda: f'{f()}.{f()}'])()
def windows():
    x = lambda: vector(R.randint(2, 6), pick([small, small, letter, decimal]))
    a = lambda: vector(R.randint(1, 3), pick([small, letter]))
    n = R.randint(3, 8)
    return pick([lambda: f'{pick(["ListCorrelate", "ListConvolve"])}({a()},{x()})', lambda: f'{pick(["ListCorrelate", "ListConvolve"])}({matrix(2, 2)},{matrix(3, 3)})', lambda: f'{pick(["MinFilter", "MaxFilter", "MeanFilter", "MedianFilter"])}({vector(R.randint(2, 7), pick([small, fraction]))},{R.randint(1, 3)})', lambda: f'ArrayReshape({x()},{pick(["{2,2}", "{2,3}", "{3}", "{1,2,2}"])}{pick(["", ",z"])})', lambda: f'Ordering({vector(n)}{pick(["", "", ",2", ",-2", ",All,Greater", ",All,Less"])})'])()
def places():
    v = lambda n: vector(n, pick([small, letter]))
    return pick([lambda: f'{pick(["ToPolarCoordinates", "ToSphericalCoordinates"])}({pick([v(2), v(3), v(3)])})', lambda: f'{pick(["FromPolarCoordinates", "FromSphericalCoordinates"])}({pick(["{r,t}", "{r,t,p}", "{2,Pi/3}", "{1,Pi/4,Pi/3}", "{{1,Pi/2},{2,0}}", "{3,-1}"])})'])()

KINDS = [(questions, 420), (built, 240), (products, 240), (decompositions, 320), (decimals, 120), (functions, 120), (tensors, 280), (maps, 160), (windows, 260), (places, 60)]

def inputs():
    lines = pathlib.Path('tools/matrices_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    known = set(lines)
    for kind, many in KINDS:
        seen = set()
        for _ in range(20 * many):
            x = kind()
            if x not in known and len(seen) < many: seen.add(x)
        lines += [''] + sorted(seen)
    return lines

if __name__ == '__main__': write_table(inputs(), 'symbloo/matrices/reference.txt', sys.argv[1])
