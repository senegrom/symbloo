# Writes symbloo/talk/reference.txt, from the top folder: the inputs in tools/talk_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/talk_table.py FOLDER
import pathlib, random, re, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p
COUNT = iter(range(1, 10 ** 6))  # so that no session asks what another one has asked

def atom(): return pick(['0', '1', '2', '3', '-1', 'a', 'b', 'c', 'x', '1/2', '7'])
def value(depth=1):
    if depth == 0 or chance(.6): return atom()
    return pick([lambda: f'g({value(depth - 1)})', lambda: f'{{{value(depth - 1)},{value(depth - 1)}}}', lambda: f'{atom()}+{pick("xyz")}', lambda: f'{pick("23")}*{pick("xyz")}', lambda: f'h({atom()},{atom()})'])()
def several(low, high): return ','.join(value() for _ in range(R.randint(low, high)))

def pattern(names, depth=1):
    """One argument of a pattern; the names that it takes are gone for the others."""
    n = names.pop() if names else 'w'
    simple = [f'{n}_', f'{n}_', f'{n}_Integer', f'{n}_Symbol', f'{n}_?IntegerQ', f'{n}__', f'{n}___', atom(), '_', f'{n}_g', f'{n}:(1|a|b)', f'{n}_:9']
    if depth == 0 or chance(.7): return pick(simple)
    return pick([lambda: f'g({pattern(names, 0)})', lambda: f'{{{pattern(names, 0)},{pattern(names, 0)}}}', lambda: f'{n}:g(_)', lambda: f'{n}_/;{n}=!=a', lambda: f'Except(1,{n}_)', lambda: f'({n}:_Integer..)'])()
def left_side(low=1, high=3):
    names = list('srqpvu')
    left = ','.join(pattern(names) for _ in range(R.randint(low, high)))
    return left, sorted(set(re.findall(r'\b([p-w])(?=_|:)', left)))

def definitions():
    """Some definitions for one name, calls, and what is told about them"""
    f, lines = f'f{next(COUNT)}', []
    for i in range(R.randint(1, 4)):
        left, used = left_side()
        right = '{' + ','.join([str(i)] + used) + '}'
        if used and chance(.25): right += f'/;{pick(used)}{pick(["=!=a", "===1", ">0"])}'
        lines.append(f'{f}({left}){":=" if "/;" in right else pick([":=", "="])}{right};')
    lines += [f'{f}({several(1, 3)})' for _ in range(4)]
    if chance(.3): lines += [f'{f}({left})=.;', f'{f}({several(1, 3)})']
    return lines + [f'Length(DownValues({f}))']
def told():
    """The definitions themselves, where the order in which they are tried is clear"""
    f = f'f{next(COUNT)}'
    lines = [f'{f}({n})={value()};' for n in R.sample(range(5), R.randint(0, 2))] + [f'{f}({pick(["x_", "x_Integer", "x_g", "x_,y_", "{x_}", "x__"])}):={pick(["x^2", "{x}", "h(x)", "x+1", "x/;x>1"])};' for _ in range(R.randint(1, 2))]
    R.shuffle(lines)
    return lines + [f'DownValues({f})', f'{f}({value()})']
def for_names_inside():
    """Definitions for a name in calls of something else"""
    n = next(COUNT); f, g = f'f{n}', f'g{n}'
    way = pick([lambda: f'{f}/:{g}({f}(x_))={{x}};', lambda: f'{f}/:{g}({f}(x_),y_):={{x,y}};', lambda: f'{g}({f}(x_))^={{x}};', lambda: f'{g}({f}(x_),{f}(y_))^:={{x,y}};', lambda: f'{f}/:{f}(x_)+{f}(y_):={f}(x+y);', lambda: f'{f}/:{f}(x_)*{f}(y_):={f}(x*y);', lambda: f'{f}/:{f}(x_)^n_Integer:={f}(n*x);', lambda: f'{f}/:{g}({f}):={f}+1;'])
    calls = [f'{g}({f}({value()}))', f'{g}({f}({value()}),{value()})', f'{g}({f}({value()}),{f}({value()}))', f'{f}({atom()})+{f}({atom()})+{atom()}', f'{f}({atom()})*{f}({atom()})*{atom()}', f'{f}({atom()})^{pick("23a")}', f'{g}({f})', f'{g}({value()})']
    return [way(), way()] + R.sample(calls, 5) + [f'UpValues({f})']
def options():
    f = f'f{next(COUNT)}'
    a, b = atom(), atom()
    o = lambda: ','.join(R.sample(['a->5', 'b->6', 'b:>7', 'a:>1+1', '{a->8}'], R.randint(0, 2)))
    lines = [f'Options({f})={{a->{a},b->{b}}};', f'{f}(x_,OptionsPattern()):={{x,OptionValue(a),OptionValue(b)}};']
    lines += [f'{f}({",".join(v for v in [value(), o()] if v)})' for _ in range(3)] + [f'SetOptions({f},{pick("ab")}->{value()})', f'{f}({value()})', f'Options({f})', f'Options({f},{pick("ab")})']
    return lines
def sown():
    x = lambda d=2: pick([lambda: f'Sow({value()})', lambda: f'Sow({value()},{pick("pqr")})', lambda: f'Sow({value()},{{{pick("pq")},{pick("qr")}}})', atom] if d else [atom])() if d < 2 or chance(.3) else pick([lambda: f'{x(1)};{x(1)};{x(1)}', lambda: f'{{{x(1)},{x(1)}}}', lambda: f'Do(Sow(i{pick(["", ",p", ",i"])}),{{i,{R.randint(1, 4)}}})', lambda: f'h({x(1)},{x(1)})', lambda: f'Reap({x(1)};{x(1)})'])()
    return pick([lambda: f'Reap({x()})', lambda: f'Reap({x()},{pick(["p", "_", "{p,q}", "{_,r}", "q|r", "zz"])})', lambda: f'Reap({x()},{pick(["_", "{p,q}"])},{pick(["f", "List", "(#1->#2&)"])})'])()
def operated():
    call = lambda d=2: pick('fgh') if d == 0 else f'{call(d - 1)}{"[" if d > 1 else "("}{several(0, 2)}{"]" if d > 1 else ")"}'
    x = call(R.randint(1, 3))
    return pick([lambda: f'Operate(p,{x}{pick(["", ",1", ",2", ",0", ",3"])})', lambda: f'Composition({",".join(pick(["f", "g", "h", "Identity", "(#^2&)"]) for _ in range(R.randint(1, 4)))})[{several(1, 2)}]', lambda: f'RightComposition({",".join(pick(["f", "g", "(#+1&)"]) for _ in range(R.randint(2, 3)))})[{value()}]', lambda: f'Through({pick(["f", "List"])}(g,h)[{several(1, 2)}])'])()
def put_to_sleep():
    x = lambda d=2: atom() if d == 0 else pick([lambda: f'f({x(d - 1)})', lambda: f'({x(d - 1)}+{x(d - 1)})', lambda: f'Sin({x(d - 1)})', lambda: f'{{{x(d - 1)},{x(d - 1)}}}', lambda: f'({x(d - 1)})^2', lambda: f'g({x(d - 1)},{x(d - 1)})'])()
    return pick([lambda: f'Inactivate({x()})', lambda: f'Inactivate({x()},{pick(["Plus", "f", "f|g", "Power"])})', lambda: f'Activate(Inactivate({x()}))', lambda: f'Activate(Inactivate({x()}),{pick(["Plus", "f", "Sin"])})'])()
def held():
    x = lambda d=2: pick(['1+1', '2*3', 'a', 'Sequence(1,2)', 'Evaluate(1+1)', 'Evaluate(2*3)', 'Unevaluated(1+2)', '3', 'x+x', 'Sequence()']) if d == 0 or chance(.4) else pick([lambda: f'{pick(["Hold", "HoldComplete", "HoldForm", "f", "{}", "HoldPattern"]).replace("{}", "List")}({",".join(x(d - 1) for _ in range(R.randint(0, 3)))})', lambda: f'ReleaseHold({x(d - 1)})', lambda: f'Head({x(d - 1)})', lambda: f'Length({x(d - 1)})', lambda: f'Map(f,{x(d - 1)})'])()
    return x(3)
def left_early():
    """`Return`, `Throw` and what listens to messages"""
    m = lambda: pick(['1/0', '1/0;2', '0^0', '1+1', 'a', 'Infinity-Infinity', '{1,2}[[3]]', '{1/0,3}'])
    return pick([lambda: f'Check({m()},{value()})', lambda: f'Quiet({m()})', lambda: f'Quiet(Check({m()},{value()}))', lambda: f'Check(Quiet({m()}),{value()})', lambda: f'Check(Check({m()},1/0),{value()})', lambda: f'Catch({m()};Throw({value()});3)', lambda: f'Catch({{1,Throw({value()}),2}})', lambda: f'Catch(Throw({atom()},{pick("pq")}),{pick(["p", "_", "p|q"])})', lambda: f'Catch({value()})'])()
def in_all_ways():
    xs = ','.join(pick('1223abc') for _ in range(R.randint(1, 4)))
    left, used = left_side()
    return f'ReplaceList({pick(["f", "List"])}({xs}),{pick(["f", "List"])}({left}):>{{{",".join(used)}}})'
def many_times():
    """Patterns for several arguments"""
    xs = ','.join(pick(['1', '2', '2', 'a', 'b', 'a', '3', 'g(1)']) for _ in range(R.randint(0, 5)))
    p = lambda: pick(['_Integer..', '_Integer...', 'Repeated(_Integer,2)', 'Repeated(_,{1,2})', 'Repeated(_Symbol,{2})', 'x__', 'x_', 'y___', '(a|b)..', 'Longest(x__)', 'Shortest(y___)', 'z_:5', 'PatternSequence(_,_)', 'Except(a)..', 'u:Except(1)', 'z_Integer:0'])
    ps = ','.join(p() for _ in range(R.randint(1, 3)))
    return pick([lambda: f'MatchQ(f({xs}),f({ps}))', lambda: f'f({xs})/.f({ps}):>h({{x}},{{y}},z)', lambda: f'MatchQ({{{xs}}},{{{ps}}})'])()
def scopes():
    v = lambda: pick('xyz')
    x = lambda d=1: pick(['x', 'y', 'z', '1', '2', 'u']) if d == 0 else pick([lambda: f'{x(0)}+{x(0)}', lambda: f'f({x(0)},{x(0)})', lambda: f'{{{x(0)},{x(0)}}}', lambda: x(0)])()
    return ['x=5;y=x+u;'] + [pick([lambda: f'Block({{{v()}={x()}}},{x()})', lambda: f'Module({{{v()}={x()}}},{{{x(0)},{v()}}};{v()})', lambda: f'With({{{v()}={x()}}},Hold({x()}))', lambda: f'Block({{x}},{x()})', lambda: f'Function({{{v()}}},{x()})[{x()}]', lambda: f'Table({x()},{{{v()},2}})', lambda: f'Hold({x()})/.{v()}->{x()}', lambda: f'ValueQ({v()})', lambda: f'ReleaseHold(Hold({x()}))'])() for _ in range(5)]

KINDS = [(definitions, 220), (told, 90), (for_names_inside, 160), (options, 60), (sown, 260), (operated, 220), (put_to_sleep, 180), (held, 320), (left_early, 160), (in_all_ways, 220), (many_times, 420), (scopes, 90)]

def inputs():
    lines = pathlib.Path('tools/talk_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    known = set(lines)
    for kind, many in KINDS:
        seen = {}
        while len(seen) < many:
            x = kind()
            if isinstance(x, str) and x in known: continue
            seen[x if isinstance(x, str) else tuple(x)] = None
        lines += [''] + [x for x in sorted(seen) if isinstance(x, str)]
        for x in seen:
            if not isinstance(x, str): lines += ([''] if lines[-1] else []) + list(x)
    return [x for i, x in enumerate(lines) if x or i and lines[i - 1]]

if __name__ == '__main__': write_table(inputs(), 'symbloo/talk/reference.txt', sys.argv[1])
