# judge3.py OUT [PART OF] [--out]: cases of gen3.py against numbers: values of functions in pieces at their borders and elsewhere, slopes, areas, and FunctionExpand for real and complex letters
import sys; pass; import capped
import random, time
import ev
from ev import *
args = [a for a in sys.argv[1:] if not a.startswith('--')]
blocks = open(args[0], encoding='utf-8').read().strip('\n').split('\n\n'); part, of = (int(args[1]) - 1, int(args[2])) if len(args) > 2 else (0, 1)
out = open(f'out/wrong-{part + 1}.txt', 'w', encoding='utf-8') if '--out' in sys.argv else sys.stdout
sys.stdout.reconfigure(encoding='utf-8')
def typed_numbers(t, all_):
    if isinstance(t, Q): all_.append(t)
    elif isinstance(t, tuple):
        if t[0] == 'Rational': all_.append(Q(t[1], t[2])); return
        for a in t[1:]: typed_numbers(a, all_)
def real_point(R, special):
    c = R.choice(special)
    return [lambda: c, lambda: -c, lambda: c, lambda: c / 2, lambda: c + Q(R.choice([-1, 1]), 1000), lambda: 2 * c, lambda: c + 1, lambda: c - 1, lambda: Q(R.randint(-12, 12), 3), lambda: Q(R.randint(-12, 12), 4), lambda: Q(R.randint(-4, 4)), lambda: Q(R.randint(-9, 9), 2), lambda: mp.sqrt(R.randint(2, 5)) * R.choice([-1, 1]), lambda: Q(R.randint(-99, 99), 20)][R.randrange(14)]()
def generic(R):
    return [lambda: mp.mpf(R.uniform(0.05, 1)), lambda: mp.mpf(R.uniform(0.05, 4)), lambda: mp.mpf(R.uniform(-4, 4)), lambda: mp.mpc(R.uniform(-3, 3), R.uniform(-3, 3)), lambda: mp.mpc(R.uniform(-3, 3), R.uniform(-3, 3)), lambda: mp.mpf(R.uniform(-1, 1)), lambda: mp.mpf(R.uniform(-9, -1))][R.randrange(7)]()
LETTERS = ('x', 'y', 'z', 'a', 'b', 'n', 'm', 'k')
count = {}; missing = {}; begun = time.time()
def tell(what, rows, text): count[what + ' WRONG'] = count.get(what + ' WRONG', 0) + 1; print(f'WRONG {rows[1][0]}\n      is {rows[1][1][:400]}\n      {text}', file=out, flush=True)
def area(f, lo, hi, env, n):
    h = (hi - lo) / n; s = mp.mpf(0); lost = 0
    for i in range(n):
        v = value(f, {**env, 'x': lo + h * (i + mp.mpf('0.5'))})
        if not is_num(v): lost += 1; continue
        s += num(v)
    return None if lost > n // 50 else s * h
for i, b in enumerate(blocks):
    if i % of != part: continue
    rows = [l.split('\t') for l in b.split('\n')]
    if len(rows) < 2 or len(rows[1]) < 3: print('NO ANSWER', b[:300], file=out); continue
    what = rows[1][0].split('(')[0]
    if rows[1][1].startswith(('given up', 'unreadable', 'CRASH')): print('FAILED', rows[1][0], rows[1][1][:200], file=out); count['failed'] = count.get('failed', 0) + 1; continue
    try: held, new = read(rows[0][2])[1], read(rows[1][2])
    except (ValueError, IndexError) as e: print('UNREAD', e, rows[1][:3], file=out); continue
    assumed, old = held[1], held[2]
    R = random.Random(i); special = [Q(0), Q(1)]; typed_numbers(held, special); special = [c for c in special if abs(c) < 200]
    letters = sorted(n for n in names(held) if n in LETTERS)
    count[what] = count.get(what, 0) + 1
    if isinstance(new, tuple) and new[0] == what and what != 'D': count[what + ' stays'] = count.get(what + ' stays', 0) + 1; continue
    try:
        if what in ('PiecewiseExpand', 'Simplify', 'FullSimplify', 'Refine'):
            for _ in range(40):
                env = {x: real_point(R, special) for x in letters}; u, v = value(old, env), value(new, env)
                if u is None: continue
                count['numbers'] = count.get('numbers', 0) + 1
                if differ(u, v): tell(what, rows, f'at {", ".join(f"{k}={show(w)}" for k, w in env.items())}: {show(u)} but {show(v)}'); break
        elif what == 'FunctionExpand':
            mp.mp.dps = 30; met = 0
            for _ in range(300):
                if met > 7: break
                env = {x: generic(R) for x in letters}
                if 'Element(z, Integers)' in rows[0][2]: env['z'] = Q(R.randint(1, 9))
                if 'Reals' in rows[0][2] or 'Greater' in rows[0][2] or 'Less' in rows[0][2]:
                    for x in letters:
                        if R.random() < .7 and isinstance(env[x], mp.mpc): env[x] = env[x].real
                if value(assumed, env) is not True: continue
                met += 1; u = value(old, env)
                if u is None or not is_num(u): continue
                v = value(new, env)
                if v is None: count['no value'] = count.get('no value', 0) + 1; continue
                count['numbers'] = count.get('numbers', 0) + 1
                if differ(u, v): tell(what, rows, f'at {", ".join(f"{k}={show(w)}" for k, w in env.items())}: {show(u)} but {show(v)}'); break
            mp.mp.dps = 40
        elif what == 'D':
            h = mp.mpf(10) ** -14
            for _ in range(30):
                at = real_point(R, special); f0 = value(old, {'x': at})
                if not is_num(f0) or not real(f0): continue
                up, down = value(old, {'x': num(at) + h}), value(old, {'x': num(at) - h})
                if not (is_num(up) and is_num(down)): continue
                r, l = (num(up) - num(f0)) / h, (num(f0) - num(down)) / h; smooth = abs(r - l) < mp.mpf(10) ** -6 * (1 + abs(r))
                d = value(new, {'x': at}); count['numbers'] = count.get('numbers', 0) + 1
                if is_num(d) and not (smooth and abs(num(d) - r) < mp.mpf(10) ** -6 * (1 + abs(r))) or not is_num(d) and smooth:
                    tell(what, rows, f'at {show(at)}: from the right {mp.nstr(r, 8)}, from the left {mp.nstr(l, 8)}, but {show(d)}'); break
        elif what == 'Integrate':
            f, lo, hi = old[1:]; ls = [x for x in letters if x != 'x']; met = 0
            for _ in range(200):
                if met > (3 if ls else 0): break
                env = {x: real_point(R, [Q(0), Q(1), Q(2), Q(1, 2), Q(3), Q(5, 3)]) for x in ls}
                if value(assumed, env) is not True: continue
                # Without an assumption letters are numbers above 0.
                if 'Assumptions' not in rows[1][0] and any(num(v) <= 0 for v in env.values()): continue
                met += 1; a, z = value(lo, env), value(hi, env); got = value(new, env)
                if 'Integrate' in names(new) or isinstance(new, tuple) and 'Integrate' in rows[1][2]: count['Integrate stays'] = count.get('Integrate stays', 0) + 1; break
                a, z = num(a), num(z); want = area(f, a, z, env, 300)
                if want is None: continue
                count['areas'] = count.get('areas', 0) + 1
                if not is_num(got) or abs(num(got) - want) > 0.02 * (1 + abs(want)):
                    want = area(f, a, z, env, 4000)
                    if want is not None and (not is_num(got) or abs(num(got) - want) > 0.003 * (1 + abs(want))): tell(what, rows, f'at {", ".join(f"{k}={show(w)}" for k, w in env.items())}: {mp.nstr(want, 8)} but {show(got)}'); break
    except Unknown as e: missing[str(e)] = missing.get(str(e), 0) + 1
    except Exception as e: count['broke'] = count.get('broke', 0) + 1; print('BROKE', type(e).__name__, str(e)[:200], rows[1][:2], file=out)
print(count, 'not known', missing, f'{time.time() - begun:.0f} s', file=out)
