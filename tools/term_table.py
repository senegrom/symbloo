# Writes symbloo/term/reference.txt anew, from the top folder: each line there has something to ask, and behind it what Symja 3.2.0 answers. New questions can be added without an answer.
# Numbers with more than 17 typed digits are not among them: 3.2.0 rounds them to a double, and newer versions keep all digits, as it is done here. Nor are sums in a sum and products in a product inside of `Hold`, which have brackets in newer versions, nor numbers to another base with a point, such as `16^^1.8`, which is 1.5 there and 1*0.8 in 3.2.0.
# It needs Java 21 or newer, and a folder with the jars of org.matheclipse:matheclipse-core:3.2.0 and of all that it rests on:   python tools/term_table.py FOLDER
import re, subprocess, sys

TABLE = 'symbloo/term/reference.txt'
KNOWN = {line.split()[0].lower(): line.split()[0] for line in open('symbloo/term/names.txt', encoding='utf-8') if line.strip()}

def split(full):
    """The arguments of List(...), at its own commas."""
    parts, depth, start = [], 0, 5
    for i, c in enumerate(full):
        depth += (c in '([') - (c in ')]')
        if c == ',' and depth == 1 or i == len(full) - 1: parts.append(full[start:i].strip()); start = i + 1
    return parts

def with_tags(full, typed):
    """Behind `::` a name is a text in newer versions: MessageName(f, usage) as MessageName(f, "usage"), written as it was typed."""
    words = re.findall(r'::\s*([A-Za-z$][\w$]*)(?![\w$_(\[])', typed)
    for word in words:
        name = 'Complex(0,1)' if word == 'I' else word
        full = re.sub(r'(MessageName\((?:[^"]|"[^"]*")*?, )' + re.escape(name) + r'(?=[,)])', lambda m: m[1] + f'"{word}"', full, count=1, flags=re.I)
    return full

rows = [line.split('\t') for line in open(TABLE, encoding='utf-8').read().splitlines()]
ask = {'read': lambda r: 'read\t' + r[1], 'write': lambda r: 'work\t' + r[1], 'order': lambda r: f'work\t{{{r[1]}, {r[2]}, Order({r[1]}, {r[2]})}}'}
said = subprocess.run(['java', '-Xmx1200m', '-cp', sys.argv[1] + '/*', 'tools/AskSymja.java'], input='\n'.join(ask[r[0]](r) for r in rows) + '\n', stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', check=True)
out = []
for r, answer in zip(rows, said.stdout.split('\n'), strict=False):
    text, full = answer.split('\t')
    assert text != '!', f'Symja has no answer to {r[1:]}: {full}'
    # What is a pattern with a name everywhere else has a name of its own in this version if it stands for several.
    full = full.replace('PatternSequence(', 'Pattern(')
    # A name that only newer versions know has small letters in this one.
    full, text = (re.sub(r'"[^"]*"|[A-Za-z$][A-Za-z0-9$]+', lambda m: KNOWN.get(m[0], m[0]), t) for t in (full, text))
    if r[0] == 'read': full = with_tags(full, r[1])
    out.append('\t'.join(['read', r[1], full] if r[0] == 'read' else ['write', full, text] if r[0] == 'write' else ['order', *split(full)]))
assert len(out) == len(rows), 'Symja stopped early'
open(TABLE, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print(len(out), 'lines,', sum(map(len, out)) // 1024, 'KB')
