"""answer.py PROGRAM IN OUT MS KIND: lets PROGRAM answer the lines of IN, where an empty line begins a new session, and goes on behind a session in which it ends or in which nothing comes for two minutes.
KIND is `checks` (a line of IN has what is expected behind a tab) or `try`, and says how the line looks that tells of such an end."""
import collections, os, subprocess, sys, time
program, source, out, ms, kind = sys.argv[1:6]
left = [s for s in open(source, encoding='utf-8').read().strip('\n').split('\n\n') if s.strip()]; done, ends = [], 0; begun = time.time()
while left:
    open('part.in', 'w', encoding='utf-8', newline='\n').write('\n\n'.join(left) + '\n')
    with open('part.out', 'wb') as o, open('part.err', 'wb') as e:
        p = subprocess.Popen([program, 'part.in', ms], stdout=o, stderr=e); size = still = 0
        while p.poll() is None:
            time.sleep(0.2 if time.time() - begun < 20 else 2)
            now = os.path.getsize('part.out'); still = still if now == size and still else time.time() if now == size else 0; size = now
            if still and time.time() - still > 120: p.kill(); p.wait(); break
        code = p.returncode if not (still and time.time() - still > 120) else 'no end'
    blocks = [[]]
    for l in open('part.out', encoding='utf-8', errors='replace'):
        if l == '\n': blocks.append([])
        else: blocks[-1].append(l.rstrip('\n') if len(l) < 60000 else '\t'.join(c[:20000] for c in l.rstrip('\n').split('\t')))
    if code == 0: done += blocks; break
    ends += 1; n = len(blocks) - 1; lines, had = left[n].split('\n'), blocks[n]
    bad = lines[len(had)] if len(had) < len(lines) else lines[-1]
    why = ' | '.join(l.strip() for l in open('part.err', encoding='utf-8', errors='replace').read().split('\n') if 'trap' in l or 'blame' in l or 'memory' in l)[:600]
    for l in lines[len(had):]:
        q, *w = l.split('\t'); told = str(code) if l == bad else 'after a crash'
        had.append('\t'.join(['crash', q, told, w[-1] if w else '', '0'] if kind == 'checks' else [q, f'CRASH {told}', '', why if l == bad else '', '0']))
    print(f'ended with {code} at: {bad[:300]}\n    {why}'); done += blocks[:n] + [had]; left = left[n + 1:]
open(out, 'w', encoding='utf-8', newline='\n').write('\n\n'.join('\n'.join(b) for b in done if b) + '\n')
c = collections.Counter(l.split('\t')[0] for b in done for l in b) if kind == 'checks' else {}
print(sum(len(b) for b in done), 'lines,', ends, 'ends,', round(time.time() - begun), 's', dict(c))
