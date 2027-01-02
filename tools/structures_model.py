# Writes symbloo/structures/model.txt, from the top folder:   python tools/structures_model.py
# Sessions in which two associations, some of them with more than a hundred keys, are changed in all ways that there are, and behind each line what the same does to dictionaries of Python. An empty line begins anew.
import pathlib, random

R = random.Random(4711)
def text(d): return '<|' + ','.join(f'{k}->{v}' for k, v in d.items()) + '|>'

def session():
    top = R.choice([6, 40, 120])
    keys = [f'k{i}' for i in range(top)] + [str(i) for i in range(top // 2)]
    first = {k: R.randint(0, 99) for k in R.sample(keys, R.randint(0, len(keys)))}
    maps, lines = {'s': dict(first), 't': {}}, [(f's={text(first)};t=<||>;', 'Null')]
    for _ in range(R.randint(10, 50)):
        a, k, v = R.choice('ssst'), R.choice(keys), R.randint(0, 99)
        d, way = maps[a], R.randint(0, 12)
        if way < 3: d[k] = v; lines.append((f'{a}[{k}]={v};', 'Null'))
        elif way == 3 and k in d: del d[k]; lines.append((f'{a}[{k}]=.;', 'Null'))
        elif way == 4: d[k] = v; lines.append((f'AssociateTo({a},{k}->{v});', 'Null'))
        elif way == 5: d.pop(k, None); lines.append((f'KeyDropFrom({a},{k});', 'Null'))
        # Here a key that was there before goes to the end, or to the beginning.
        elif way == 6: d.pop(k, None); d[k] = v; lines.append((f'AppendTo({a},{k}->{v});', 'Null'))
        elif way == 7: d.pop(k, None); maps[a] = {k: v, **d}; lines.append((f'PrependTo({a},{k}->{v});', 'Null'))
        elif way == 8 and k in d: d[k] += v; lines.append((f'{a}[{k}]+={v}', str(d[k])))
        elif way == 9: lines.append((f'{a}[{k}]', str(d[k]) if k in d else f'Missing(KeyAbsent,{k})'))
        elif way == 10: lines.append((f'{{Length({a}),KeyExistsQ({a},{k})}}', f'{{{len(d)},{k in d}}}'))
        # From now on they are two, whatever happens to one of them.
        elif way == 11: other = 't' if a == 's' else 's'; maps[other] = dict(d); lines.append((f'{other}={a};', 'Null'))
        elif way == 12 and d:
            i = R.randrange(len(d)); lines.append((f'{a}[[{i + 1}]]', str(list(d.values())[i])))
            d[list(d)[i]] = v; lines.append((f'{a}[[{i + 1}]]={v};', 'Null'))
    return lines + [('s', text(maps['s'])), ('t', text(maps['t'])), ('Join(s,t)', text({**maps['s'], **maps['t']}))]

if __name__ == '__main__':
    table = '\n\n'.join('\n'.join(f'{asked}\t{said}' for asked, said in session()) for _ in range(60)) + '\n'
    pathlib.Path('symbloo/structures/model.txt').write_text(table, encoding='utf-8', newline='\n')
    print(sum(map(bool, table.split('\n'))), 'lines,', len(table) // 1024, 'KB')
