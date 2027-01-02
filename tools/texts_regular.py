# Writes symbloo/texts/regular.txt, from the top folder: random regular expressions, each with a text, and behind them what Python's module re finds: for each find what it is and what its first three groups are. A search goes on behind what was found, and behind nothing one character later.   python tools/texts_regular.py
import random, re, warnings

R = random.Random(20270103)
pick, chance = R.choice, lambda p: R.random() < p
def atom(depth, groups):
    x = R.random()
    if x < .42: return pick('aabbc1 -')
    if x < .5: return '.'
    if x < .62: return pick(['[ab]', '[^a]', '[a-c]', '[^a-b1]', '[b1]', r'\d', r'\w', r'\s', r'\W', r'\D', r'\S', r'[\d-]', r'[a\s]', r'\x61', r'[^\w]'])
    if x < .68: return pick([r'\b', r'\B', '^', '$', r'\A'])
    if depth <= 0: return pick('abc')
    if x < .84: groups[0] += 1; return '(' + ways(depth - 1, groups) + ')'
    if x < .9: return '(?:' + ways(depth - 1, groups) + ')'
    if x < .95: return pick(['(?=', '(?!', '(?<=', '(?<!']) + pick(['a', 'b', '[ab]', 'c', '1', ' ']) + ')'
    if x < .97: return '(?>' + ways(depth - 1, groups) + ')'
    if x < .98: return '(?i:' + pick(['a', 'B', '[A-C]', 'aB']) + ')'
    return '\\' + str(R.randint(1, groups[0])) if groups[0] and chance(.8) else 'b'
def piece(depth, groups):
    a = atom(depth, groups)
    if a in ('^', '$', r'\b', r'\B', r'\A') or a.startswith(('(?=', '(?!', '(?<')): return a
    return a + pick(['*', '+', '?', '*?', '+?', '??', '{2}', '{1,2}', '{0,2}?', '{2,}', '*+', '++', '?+']) if chance(.38) else a
def ways(depth, groups): return '|'.join(''.join(piece(depth, groups) for _ in range(R.randint(1, 4))) for _ in range(pick([1, 1, 1, 2, 2, 3])))
def typed(text): return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'

warnings.simplefilter('ignore')
rows = []
while len(rows) < 1500:
    expression, text = ways(3, [0]), ''.join(pick('aaabbbBcc1 -') for _ in range(R.randint(0, 12)))
    try: compiled = re.compile(expression)
    except re.error: continue
    if compiled.groups > 3 and chance(.8) or len(expression) > 90: continue
    finds, at = [], 0
    while at <= len(text) and (m := compiled.search(text, at)):
        finds.append([m[0]] + [(m[i] or '') if i <= compiled.groups else f'${i}' for i in range(1, 4)])
        at = m.start() + 1 if m.end() == m.start() else m.end()
    rows.append(typed(expression) + '\t' + typed(text) + '\t' + ', '.join('List(' + ', '.join(f'"{x}"' for x in f) + ')' for f in finds))
open('symbloo/texts/regular.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(rows) + '\n')
print(len(rows), 'lines')
