# Writes symbloo/eval/reference.txt, from the top folder: the inputs in tools/eval_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# It needs Java 21 or newer, and a folder with the jars of org.matheclipse:matheclipse-core:3.2.0 and of all that it rests on:   python tools/eval_table.py FOLDER
import pathlib, random, re, subprocess, sys

R = random.Random(20261229)
pick, chance = R.choice, lambda p: R.random() < p
LETTERS = ['a', 'b', 'c', 'x', 'y', 'z']

def number(most=12, zero=False):
    n = R.randint(0 if zero else 1, most)
    return -n if chance(.3) else n
def rational(most=12):
    return f'{number(most)}/{R.randint(2, most)}' if chance(.4) else str(number(most))
def complex_number():
    return f'({number(5, True)}{R.choice("+-")}{R.randint(1, 5)}*I{pick(["", "/2", "/3"])})'
def fraction():
    q = pick([2, 2, 2, 3, 3, 4, 5, 6])
    p = pick([p for p in range(-2 * q, 2 * q + 1) if p % q])
    return f'({p}/{q})'
def in_brackets(t): return t if t.lstrip('-').isalnum() and t[0] != '-' else f'({t})'

def root():
    """A root of a rational number."""
    return f'{in_brackets(rational(30))}^{fraction()}'
def product_of_roots():
    parts = [root() for _ in range(R.randint(1, 3))]
    if chance(.6): parts.append(in_brackets(pick([rational(40), rational(40), 'I', complex_number()])))
    R.shuffle(parts)
    return pick(['*', '*', '/']).join(parts)
def sum_of_roots():
    return '+'.join(product_of_roots() for _ in range(R.randint(2, 4)))
def constant():
    return pick(['Pi', 'E', 'Sqrt(2)', '(1+Sqrt(2))', '(Pi-4)', '(2-Sqrt(5))', '2', '3', '5/7', 'Sqrt(3)', 'EulerGamma'])
def product_of_constants():
    parts = [f'{constant()}^{fraction()}' if chance(.6) else constant() for _ in range(R.randint(2, 4))]
    return '*'.join(p if '/' not in p.split('^')[0] else '(' + p.split('^')[0] + ')' + (('^' + p.split('^', 1)[1]) if '^' in p else '') for p in parts)

def monomial():
    parts = [pick(LETTERS) + pick(['', '', '^2', '^3', '^(-1)', '^(1/2)', '^(-2)', '^a', '^(a+1)', '^(-a)']) for _ in range(R.randint(1, 4))]
    if chance(.7): parts.insert(0, in_brackets(rational()))
    return '*'.join(parts)
def polynomial(): return '+'.join(monomial() for _ in range(R.randint(2, 5)))
def like_terms():
    """A sum in which many terms can be put together."""
    kinds = [pick(['x', 'y', 'x*y', 'x^2', 'Pi', 'Sqrt(2)', 'x*Sqrt(3)', 'f(x)', '(a+b)', 'I', 'I*x', '1']) for _ in range(3)]
    return '+'.join(f'{in_brackets(rational())}*{pick(kinds)}' for _ in range(R.randint(3, 7)))
def quotient(): return f'({polynomial()})/({monomial()})' if chance(.5) else f'({monomial()})/({monomial()})'
def power_of_product():
    parts = [pick(['x', 'y', 'x^2', 'y^3', '2', '3', '-1', '-2', '4', '1/4', '2/3', 'Pi', 'I', 'x^a', 'Sqrt(2)', 'x^(1/2)', '(a+b)']) for _ in range(R.randint(1, 4))]
    e = pick(['2', '3', '-1', '-2', '(1/2)', '(-1/2)', '(1/3)', '(2/3)', '(3/2)', 'a', '(a+1)', '(2*a)'])
    return '(' + '*'.join(in_brackets(p) if '/' in p or p[0] == '-' else p for p in parts) + ')^' + e
def exponentials():
    base = lambda: pick(['2', '3', '4', '6', '12', '(1/2)', '(2/3)', '(3/2)', 'E', 'Pi', '5'])
    e = lambda: pick(['x', 'x', 'x', '(-x)', '(x+1)', '(x-1)', '(2*x)', 'y', '(1/2)', '2'])
    parts = [base() + '^' + e() for _ in range(R.randint(2, 3))]
    if chance(.5): parts.insert(0, in_brackets(rational()))
    return '*'.join(parts)
def with_decimals():
    x = lambda: pick(['0.5', '1.5', '2.25', '-0.75', '3.0', '0.1'])
    return pick([lambda: f'{x()}*{constant()}+{pick(LETTERS)}', lambda: f'{x()}+{like_terms()}', lambda: f'({x()})^{pick(["2", "3", "(-1)", "(1/2)", "(1/3)", "x", "2.5"])}', lambda: f'{x()}*{monomial()}+{rational()}', lambda: f'{constant()}^({x()})', lambda: f'({x()}+{x()}*I)*({x()}-I)'])()
def infinite():
    x = lambda: pick(['Infinity', '(-Infinity)', 'ComplexInfinity', 'x', '2', '(-3)', 'Pi', '(1-Pi)', '0', '(1/2)', 'I'])
    return x() + pick(['+', '*', '^', '-', '/']) + x() + (pick(['+', '*']) + x() if chance(.4) else '')

def comparison():
    value = lambda: pick(['Pi', 'E', 'Sqrt(2)', 'Sqrt(3)+Sqrt(2)', '22/7', '3', '3.14', '2^(1/3)', 'E^Pi', '1/3', '0', '-1', 'Sqrt(2)*Sqrt(3)', 'Sqrt(6)', '1.5', 'Infinity', 'x', 'y', '2*x', '2*x+1', '-x', 'x/3-1'])
    sign = lambda: pick(['==', '!=', '<', '<=', '>', '>='])
    s = sign()
    return value() + s + value() + ((s if chance(.7) else sign()) + value() if chance(.3) else '')
def logic(depth=2):
    if depth == 0 or chance(.2): return pick(['True', 'False', 'p', 'q', 'x==x', '1<2', 'x>1', '2>3'])
    a, b, c = logic(depth - 1), logic(depth - 1), logic(depth - 1)
    return pick([f'({a}&&{b})', f'({a}||{b})', f'(!({a}))', f'({a}&&{b}&&{c})', f'({a}||{b}||{c})', f'If({a},{b},{c})', f'If({a},{b},{c},u)', f'Which({a},1,{b},2)', f'TrueQ({a})', f'Switch({a},True,{b},False,{c},_,w)'])

def tree(depth=3):
    """A name or a number, or a head with parts."""
    if depth == 0 or chance(.2): return pick(['1', '2', '3', 'a', 'b', 'x', '1/2', 'c', '2.5', '1', 'a'])
    return (pick(['f', 'f', 'g', '{}', '+', '*', '^']), [tree(depth - 1) for _ in range(R.randint(1, 3))])
def show(t):
    if isinstance(t, str): return t
    head, parts = t[0], [show(p) for p in t[1]]
    if head == '{}': return '{' + ','.join(parts) + '}'
    if head == '^': return f'({parts[0]})^{pick(["2", "3", "x"]) if len(parts) == 1 else "(" + parts[1] + ")"}'
    if head in '+*': return '(' + head.join(parts) + ')'
    return head + '(' + ','.join(parts) + ')'
def generalized(t, names):
    """The same with some parts replaced by patterns that they have the form of, now and then of another one."""
    if chance(.3) or isinstance(t, str) and chance(.6):
        name = names.setdefault(str(t), pick('uvwrs')) if chance(.8) else pick('uvwrs')
        kinds = ['_', '_', '_'] + (['_Integer', '_?NumberQ', '_?(#>1&)'] if isinstance(t, str) and t.isdigit() else ['_Symbol'] if isinstance(t, str) and t.isalpha() else [])
        return pick([name + pick(kinds), name + pick(kinds), '_', f'({name}:{show(t)}|x)' if isinstance(t, str) else name + '_'])
    if isinstance(t, str): return t
    parts = [generalized(p, names) for p in t[1]]
    # No name for several arguments occurs twice, for Symja 3.2.0 forgets that both have to be the same then.
    if t[0] in 'fg' and chance(.35) and len(names.setdefault('', 'kmn')) > 0: parts[-1 if chance(.7) else 0] = names[''][0] + pick(['__', '___']); names[''] = names[''][1:]
    return (t[0], parts)
def matching():
    t = tree()
    while isinstance(t, str): t = tree()
    names = {}
    p = show(generalized(t, names))
    right = '{' + ','.join(sorted({n for t, n in names.items() if t}) + ['k', 'm']) + '}'
    return pick([lambda: f'MatchQ({show(t)},{p})', lambda: f'{show(t)}/.{p}->{right}', lambda: f'{show(t)}/.{p}->{right}', lambda: f'Cases({{{show(t)},{show(tree())},{show(t)},{show(tree(2))}}},{p})', lambda: f'Cases({{{show(t)},{show(tree(2))}}},{p}:>{right})', lambda: f'FreeQ({show(t)},{pick(["a", "x", "2", "_Integer", "f"])})'])()
def for_sums(): return pick([lambda: f'{like_terms()}/.{pick(["x->2", "x->y", "x^n_->n", "a_*x->a", "a_.*x->k(a)", "u_+v_->{u,v}", "n_Integer->n+1", "x+y->t", "Sqrt(u_)->u"])}', lambda: f'{monomial()}/.{pick(["x->2", "u_*v_->{u,v}", "u_^n_.->{u,n}", "a->0", "x*y->t"])}'])()
def of_lists():
    xs = lambda: '{' + ','.join(pick(['1', '2', '3', '-1', 'a', 'b', 'c', '1/2', 'Pi', '{1,2}', 'f(x)', 'x+y', '2.5']) for _ in range(R.randint(1, 6))) + '}'
    i = lambda: R.randint(-3, 3)
    return pick([
        lambda: f'{xs()}[[{i()}]]', lambda: f'{xs()}[[{{{i()},{i()}}}]]', lambda: f'Length({xs()})', lambda: f'First({xs()})', lambda: f'Last({xs()})', lambda: f'Map(f,{xs()})', lambda: f'Apply(Plus,{xs()})', lambda: f'Apply(f,{xs()})',
        lambda: f'Join({xs()},{xs()})', lambda: f'Append({xs()},{i()})', lambda: f'Sort({xs()})', lambda: f'Sort({{3,1,2,{i()},{i()}}},Greater)', lambda: f'Range({i()},{R.randint(0, 6)},{pick(["1", "2", "1/2", "0.5"])})', lambda: f'Range({R.randint(0, 6)})',
        lambda: f'Table({pick(["i^2", "f(i)", "i*x", "x^i", "{i,1}"])},{{i,{i()},{R.randint(0, 5)}}})', lambda: f'Table(i+j,{{i,{R.randint(1, 3)}}},{{j,{pick(["i", "2", "1,i"])}}})', lambda: f'{xs()}+{xs()}', lambda: f'2*{xs()}', lambda: f'{xs()}^2', lambda: f'Map(#^2&,{xs()})'])()

# The kinds from here on are sessions of their own, or have what the ones before do not have.
def pattern(names, deep=True):
    """A pattern for one argument of a call"""
    n = names.pop() if names else 'z'
    simple = [n + '_', n + '_', n + '_', n + '_Integer', n + '_Symbol', '0', '1', 'a', n + '__', n + '___', n + '__Integer', n + '_:7', f'{n}_?{pick(["IntegerQ", "EvenQ", "NumberQ", "Positive"])}', f'{n}_/;{n}{pick([">0", "<2", "==1", "!=0"])}', f'{n}:({pick(["0", "a", "_Integer"])}|{pick(["1", "b", "_Symbol"])})', 'Except(0)', 'a|2']
    if not deep or chance(.75): return pick(simple)
    two = lambda: ','.join(pattern(names, False) for _ in range(R.randint(0, 2)))
    return pick([lambda: f'g({two()})', lambda: f'{{{two()}}}', lambda: f'{n}_^{names.pop() if names else "w"}_', lambda: f'{n}_*{names.pop() if names else "w"}_', lambda: f'a*{n}_', lambda: f'{n}_.+{names.pop() if names else "w"}_'])()
def argument(deep=True):
    simple = ['0', '1', '2', '3', '-1', 'a', 'b', 'c', '1/2', '2.5']
    if not deep or chance(.7): return pick(simple)
    two = ','.join(argument(False) for _ in range(R.randint(0, 2)))
    return pick([f'g({two})', f'{{{two}}}', f'{pick("abc")}^{pick("23b")}', f'{pick("23ac")}*{pick("bxy")}', f'{pick("12ac")}+{pick("bxy")}'])
COUNT = iter(range(1, 10 ** 6))  # so that no session asks what another one has asked
def definitions():
    """Some rules for one name, and calls"""
    lines, f = [], f'f{next(COUNT)}'
    for i in range(R.randint(2, 4)):
        names = list('srqpvu')
        left = ','.join(pattern(names) for _ in range(R.randint(1, 3)))
        used = sorted(set(re.findall(r'\b([p-w])(?=_|:\()', left)))
        condition = f'/;{pick(used)}{pick([">0", "==1", "!=2"])}' if used and chance(.15) else ''
        lines.append(f'{f}({left}){condition}{pick([":=", ":=", "="])}{{{",".join([str(i)] + used)}}}')
    return lines + [f'{f}({",".join(argument() for _ in range(R.randint(0 if chance(.2) else 1, 4)))})' for _ in range(5)]
def program():
    """Names that change, and what looks at them"""
    v = lambda: pick('xyzin')
    x = lambda d=2: pick(['1', '2', '3', 'x', 'y', 'z', 'i', 'n', '0', '-1', '1/2']) if d == 0 or chance(.25) else pick([lambda: f'{x(d-1)}+{x(d-1)}', lambda: f'({x(d-1)})*({x(d-1)})', lambda: f'({x(d-1)})^2', lambda: f'h({x(d-1)})', lambda: f'({x(d-1)}-{x(d-1)})', lambda: f'{{{x(d-1)},{x(d-1)}}}'])()
    c = lambda: pick([lambda: f'{x(0)}>{x(0)}', lambda: f'{x(1)}=={x(1)}', lambda: f'IntegerQ({x(1)})', lambda: f'{x(0)}=!={x(0)}', lambda: f'x<{x(0)}&&y>{x(0)}'])()
    def do(d=2):
        small = [lambda: f'{v()}={x()}', lambda: f'{v()}={x()}', lambda: f'{v()}+={x(1)}', lambda: f'{v()}*={x(1)}', lambda: f'{v()}++', lambda: f'--{v()}', lambda: f'{v()}-={x(1)}', x]
        large = [lambda: f'If({c()},{do(d-1)},{do(d-1)})', lambda: f'Module({{{v()}={x(1)}}},{do(d-1)};{x()})', lambda: f'Block({{{v()}={x(1)}}},{do(d-1)};{x()})', lambda: f'With({{{v()}={x(1)}}},{x()})', lambda: f'Table({x(1)},{{{v()},{R.randint(1, 3)}}})', lambda: f'({do(d-1)};{do(d-1)})', lambda: f'Function({{{v()}}},{x()})[{x(1)}]',
                 lambda: f'Which({c()},{x(1)},{c()},{x(1)},True,{x(1)})', lambda: f'Map(Function({v()},{x(1)}),{{1,2}})', lambda: f'{{{do(d-1)},{do(d-1)}}}', lambda: f'Switch({x(1)},1,{x(1)},_Integer,{x(1)},_,{x(1)})', lambda: f'{x(1)}+({do(d-1)})', lambda: f'({v()}->{x(1)};{v()}+1/.{v()}->{x(1)})']
        return pick(small + large if d else small)()
    return ['{x,y,z,i,n}={2,3,1/2,1,0};'] + [do() for _ in range(5)] + [f'{{{next(COUNT)},x,y,z,i,n}}']
def part():
    """Parts and levels"""
    row = lambda d: pick('123abc') if d == 0 else '{' + ','.join(row(d - 1) if chance(.6) else row(0) for _ in range(R.randint(1, 4))) + '}'
    which = lambda: pick([str(pick([-3, -2, -1, 1, 1, 2, 2, 3])), 'All', '{' + ','.join(str(pick([1, 2, 3, -1])) for _ in range(R.randint(0, 3))) + '}', f'{R.randint(1, 3)};;{R.randint(1, 4)}', f'{pick(["1", "-1", "3"])};;{pick(["All", "-1", "1", "2"])};;{pick(["1", "2", "-1", "-2"])}', ';;2', ';;', ';;;;-1'])
    level = lambda: pick([str(R.randint(0, 3)), f'{{{R.randint(-2, 2)}}}', f'{{{R.randint(0, 2)},{R.randint(-2, 3)}}}', '-1', '-2', 'Infinity', '{1,Infinity}'])
    x = row(3)
    return pick([lambda: f'{x}[[{which()}]]', lambda: f'{x}[[{which()},{which()}]]', lambda: f'Map(f,{x},{level()})', lambda: f'Apply(f,{x},{level()})', lambda: f'Cases({x},{pick(["_Integer", "a", "_Symbol", "{__}", "{_,_}", "_", "u_Integer:>u+1", "{u_,v___}:>v"])},{level()})', lambda: f'Replace({x},{pick(["1->9", "a->b", "u_Integer:>u+1", "{u_,v_}:>{v,u}", "{u_}->u"])},{level()})', lambda: f'{x}+{x}', lambda: f'{x}/.{{1->2,2->1}}', lambda: f'{x}/.{{{{1->2}},{{2->1}}}}', lambda: f'{x}//.{{{{u_}}->u,1->2}}'])()
def many_factors():
    f = lambda: pick(['a', 'b', 'c', 'x', 'y', 'Sqrt(2)', 'Sqrt(3)', '2^(1/3)', 'Pi', 'Sqrt(Pi)', '2', '3', '(1/2)', '(-1)', 'I', 'a^2', 'a^(-1)', 'b^(1/2)', '(a+b)', '(1+Sqrt(2))', '2^x', '3^x', '(-1)^(1/3)', 'E^x', 'x^a', '(a-b)', '(b-a)', 'Sqrt(2/3)', 'f(x)', 'E', '(-2)^(1/3)', '(1+I)', 'Sqrt(1+I)', 'Sqrt(2+2*Pi)', 'Sqrt(1+Pi)', 'Sqrt(1-Sqrt(2))'])
    return '*'.join(f() for _ in range(R.randint(4, 12))) if chance(.5) else '+'.join('*'.join(f() for _ in range(R.randint(1, 4))) for _ in range(R.randint(3, 6)))
def decimals_in_brackets():
    x = lambda d: pick(['0.5', '1.5', '2.0', 'x', 'y', 'Pi', 'Sqrt(2)', '3', '1/2', 'x']) if d == 0 else f'({x(d-1)}{pick("+*")}{x(d-1)})' + pick(['', '', '', '^2'])
    return x(3)
def order():
    """Something with letters beside something without them"""
    c = lambda: pick(['2', '3', '-1', '1/2', '-2/3', 'Pi', 'E', '-Pi', 'Sqrt(2)', '(1-Pi)', '(Sqrt(2)-1)', '2.5', 'I', 'E^2'])
    side = lambda: pick([lambda: f'{c()}*x', lambda: f'{c()}+x', lambda: f'{c()}*x+{c()}', lambda: f'{c()}*{c()}*x+{c()}', lambda: f'x^2-{c()}', lambda: 'x'])()
    s = pick(['<', '<=', '>', '>=', '==', '!='])
    return pick([lambda: side() + s + c(), lambda: c() + s + side(), lambda: c() + s + side() + s + c(), lambda: side() + s + side(), lambda: c() + s + c() + s + side()])()
def parts_of_flat():
    """Rules for some of the arguments of a flat function"""
    f = f'f{next(COUNT)}'
    lines = [f'SetAttributes({f},{pick(["{Flat,OneIdentity}", "{Flat,Orderless,OneIdentity}"])})']
    for _ in range(4):
        xs = [pick(['1', '2', '1', '2', '3', 'a', 'b', 'c', 'x+y', 'g(1)']) for _ in range(R.randint(2, 6))]
        names = 'uvw'[:R.randint(1, 3)]
        # `u_` alone stands for all of them here, and for the first one there.
        ps = [pick([pick(xs), pick(xs), n + '_Integer', n + '_Symbol', n + '_?NumberQ', n + '__Integer'] + ([n + '_', n + '_', n + '__', n + '___'] if len(names) > 1 else [])) for n in names]
        lines.append(f'{f}({",".join(xs)})/.{f}({",".join(ps)})->h({",".join("{" + p[0] + "}" for p in ps if p[1:2] == "_")})')
    return lines

KINDS = [(product_of_roots, 420), (sum_of_roots, 120), (product_of_constants, 160), (polynomial, 160), (like_terms, 200), (quotient, 140), (power_of_product, 260), (exponentials, 160), (with_decimals, 120), (infinite, 160), (comparison, 260), (logic, 160), (matching, 420), (for_sums, 200), (of_lists, 260),
         (definitions, 160), (program, 160), (part, 260), (many_factors, 200), (decimals_in_brackets, 100), (order, 220), (parts_of_flat, 60)]

def inputs():
    lines = pathlib.Path('tools/eval_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    for kind, many in KINDS:
        seen = set()
        while len(seen) < many: x = kind(); seen.add(x if isinstance(x, str) else tuple(x))
        for i, x in enumerate(sorted(seen)):
            # The lines of a kind stand together, but one that has several at once is a session of its own.
            if i == 0 or not isinstance(x, str): lines.append('')
            lines += [x] if isinstance(x, str) else x
    return lines

def write_table(asked, path, jars, leave_out=False):
    """Writes these inputs and behind each of them what Symja makes of it. It breaks matrices into lines, which is undone here. With leave_out those at which it fails are left out."""
    symja = subprocess.run(['java', '-Xmx1200m', '-cp', jars + '/*', 'tools/AskSymja.java'], input=''.join('work\t' * (x != '') + x + '\n' for x in asked), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', errors='replace')
    if symja.returncode: sys.exit(f'Symja ends with {symja.returncode}: {symja.stderr[-1500:]}')
    said = symja.stdout.split('\n')
    assert len(said) == len(asked) + 1, 'Symja stopped early'
    if leave_out: asked, said = zip(*[(x, y) for x, y in zip(asked, said, strict=False) if not y.startswith('!\t')], strict=True)
    table = '\n'.join(x and x + '\t' + y.split('\t')[0].replace('}, {', '},{') for x, y in zip(asked, said, strict=False)) + '\n'
    assert '\t!\n' not in table, 'Symja fails at one of them'
    pathlib.Path(path).write_text(table, encoding='utf-8', newline='\n')
    print(sum(map(bool, asked)), 'lines,', len(table) // 1024, 'KB')

if __name__ == '__main__': write_table(inputs(), 'symbloo/eval/reference.txt', sys.argv[1])
