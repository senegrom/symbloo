# Writes symbloo/term/names.blood from symbloo/term/names.txt, from the top folder. A line there is a name and its marks.
# In which table of built-in functions each of them stands is found out from the tables, so it has to run again when a function has come to one.
import pathlib, re

MARKS = ['Flat', 'Orderless', 'OneIdentity', 'Listable', 'NumericFunction', 'HoldFirst', 'HoldRest', 'HoldAllComplete', 'SequenceHold', 'NHoldFirst', 'NHoldRest', 'Constant', 'Protected', 'ReadProtected', 'Locked', 'Temporary', 'NonThreadable']
BOTH = {'HoldAll': ['HoldFirst', 'HoldRest'], 'NHoldAll': ['NHoldFirst', 'NHoldRest']}

def upper(name):
    """LogGamma -> LOG_GAMMA, as Blood writes its constants, and $Context -> THE_CONTEXT."""
    if name[0] == '$': return 'THE_' + upper(name[1:])
    out = ''
    for i, c in enumerate(name):
        if i and c.isupper() and (name[i - 1].islower() or name[i - 1].isdigit() or i + 1 < len(name) and name[i + 1].islower()): out += '_'
        out += c.upper()
    return out

rows = [l.split() for l in open('symbloo/term/names.txt', encoding='utf-8') if l.strip()]
names = [r[0] for r in rows]
assert len(set(names)) == len(names) and len({n.lower() for n in names}) == len(names), 'a name is there twice'
# The reader halves the list until it has the name, and the order of expressions is that of the alphabet.
assert names == sorted(names, key=str.lower), 'the names are not in the order of the alphabet'
taken, consts = {}, []
for n in names:
    c = upper(n)
    # A single letter would hide too easily among other names.
    if len(c) == 1: c = {'C': 'ANY_CONSTANT', 'D': 'DERIVE', 'E': 'EULER', 'N': 'NUMERIC', 'O': 'BIG_O'}[c]
    assert c not in taken, (c, taken.get(c), n)
    taken[c] = n; consts.append(c)
out = ['/// The names that the library knows, by number. Written by `tools/names.py` from `names.txt`: change that one. The names and their marks are those of Symja.', 'namespace symbloo', '']
out += [f'pub const {c}: u32 = {i}' for i, c in enumerate(consts)]
out += [f'const KNOWN: u32 = {len(names)}', '', '/// What a name does with its arguments.']
out += [f'pub const IS_{upper(m)}: u32 = {1 << i}' for i, m in enumerate(MARKS)]
out += ['', f'const KNOWN_NAMES: [(str, u32); {len(names)}] = [']
for r in rows:
    marks = 0
    for m in r[1:]:
        for x in BOTH.get(m, [m]): marks |= 1 << MARKS.index(x)
    out.append(f'    ("{r[0].replace("$", "$$")}", {marks}),')
out += [']', '']
# A table is a function of the kernel with these arguments that eval/built_in.blood names in capitals; the names before the arrow of each of its lines stand in it, each name in one table only.
tables, place, asked = [], {}, pathlib.Path('symbloo/eval/built_in.blood').read_text(encoding='utf-8')
for path in sorted(pathlib.Path('symbloo').glob('*/*.blood')):
    for name, body in re.findall(r'(?ms)^fn Kernel\.(\w+)\(mut k: Kernel, t: Term, n: u64\) -> Option<Term> fails \{ GivenUp \} \{\n    match k\.what\(t\) \{\n(.*?)^\}', path.read_text(encoding='utf-8')):
        if not re.search(rf'\b{name.upper()}\b', asked): continue
        tables.append(name.upper())
        for line in re.findall(r'(?m)^ {8}([A-Z]\w*(?:\s*\|\s*[A-Z]\w*)*)\s*(?:if\b|=>)', body):
            for one in re.findall(r'\w+', line):
                if one == 'NOBODY': continue
                assert place.setdefault(one, len(tables)) == len(tables), f'{one} stands in two tables'
out += ['/// The tables of functions that are built in, see `eval/built_in.blood`.'] + [f'const {t}: u8 = {i + 1}' for i, t in enumerate(tables)] + ['']
numbers = [place.pop(c, 0) for c in consts]
assert not place, f'no such names: {place}'
out += [f'/// In which of them each name stands, 0 for none.', f'const TABLE_OF: [u8; {len(rows)}] = [']
out += ['    ' + ', '.join(map(str, numbers[i:i + 60])) + (',' if i + 60 < len(numbers) else '') for i in range(0, len(numbers), 60)] + [']', '']
open('symbloo/term/names.blood', 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print(len(names), 'names')
