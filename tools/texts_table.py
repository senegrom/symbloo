# Writes symbloo/texts/reference.txt, from the top folder: the inputs in tools/texts_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it, as FullForm, for otherwise nobody sees what is a text and what a name. An empty line begins anew.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/texts_table.py FOLDER
import pathlib, random, subprocess, sys

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p
def text(most=10, of='aaabbcAB12  ,-.'): return '"' + ''.join(pick(of) for _ in range(R.randint(0, most))) + '"'
def listed(xs): return '{' + ','.join(map(str, xs)) + '}'
def texts(most=4): return listed(text(5) for _ in range(R.randint(1, most)))

def atom(names):
    if names is not None and chance(.16):
        names.append('xyz'[len(names) % 3]); return names[-1] + pick(['_', '__', ':DigitCharacter', ':("a"|"b")', '_', ':LetterCharacter..'])
    return pick(['"a"', '"b"', '"ab"', '"1"', '"-"', '_', '__', '___', 'DigitCharacter', 'LetterCharacter', 'WordCharacter', 'WhitespaceCharacter', 'Whitespace', 'NumberString', 'WordBoundary', 'StartOfString', 'EndOfString', 'Except("a")', 'Except(DigitCharacter)',
                 'CharacterRange("a","c")', 'RegularExpression("[ab]+")', 'RegularExpression("\\\\d")'])
def pattern(depth=2, names=None):
    if depth == 0 or chance(.3): return atom(names)
    p = lambda: pattern(depth - 1, None)
    return pick([lambda: '~~'.join(pattern(0, names) for _ in range(R.randint(2, 3))), lambda: f'({p()}|{p()})', lambda: f'({p()})..', lambda: f'({pick(["DigitCharacter", "LetterCharacter", chr(34) + "ab" + chr(34)])})..', lambda: listed([p(), p()]), lambda: f'Shortest({p()})', lambda: atom(names), lambda: atom(names)])()
def rule():
    names = []; p = pattern(2, names)
    return f'({p})' + (pick(['->', ':>']) + pick(['"X"', '""', '"<>"']) if not names or chance(.3) else ':>' + '<>'.join(['"["', *names[:3], '"]"']))
def finding():
    s, p = text(12), pattern()
    return pick([lambda: f'StringCases({s},{p})', lambda: f'StringCases({s},{p})', lambda: f'StringCount({s},{p})', lambda: f'StringMatchQ({s},{p})', lambda: f'StringFreeQ({s},{p})', lambda: f'StringContainsQ({s},{p})', lambda: f'StringReplace({s},{rule()})', lambda: f'StringReplace({s},{rule()})', lambda: f'StringReplace({s},{{{rule()},{rule()}}})',
                 lambda: f'StringSplit({s},{p})', lambda: f'StringSplit({s}{pick(["", ",", ","])})'.replace(',)', f',{pick([chr(34) + "," + chr(34), chr(34) + "-" + chr(34), "WhitespaceCharacter"])})'), lambda: f'StringMatchQ({s},{pick([chr(34) + "a*" + chr(34), chr(34) + "*b*" + chr(34), chr(34) + "@" + chr(34)])})', lambda: f'StringPosition({s},{pick([p, chr(34) + "a" + chr(34)])})', lambda: f'StringTrim({s}{pick(["", "," + p])})'])()
def pieces():
    s, n = text(8), lambda: R.randint(-6, 7)
    place = lambda: pick([str(n()), f'{{{n()}}}', f'{{{n()},{n()}}}', f'{{{R.randint(1, 4)},{n()},{R.randint(1, 3)}}}', f'UpTo({R.randint(0, 9)})'])
    return pick([lambda: f'StringTake({s},{place()})', lambda: f'StringTake({s},{place()})', lambda: f'StringDrop({s},{n()})', lambda: f'StringPart({s},{pick([str(R.randint(1, 8)), listed([R.randint(1, 4), R.randint(1, 4)])])})', lambda: f'StringInsert({s},"+",{pick([str(n()), listed([R.randint(1, 4), R.randint(1, 4), -1])])})', lambda: f'StringReverse({s})', lambda: f'StringRepeat({text(3)},{R.randint(0, 5)}{pick(["", "," + str(R.randint(0, 9))])})',
                 lambda: f'StringJoin({",".join(pick([text(4), texts(2)]) for _ in range(R.randint(1, 4)))})', lambda: f'StringRiffle({texts()}{pick(["", "," + text(2), "," + listed([text(1), text(1), text(1)])])})', lambda: f'StringLength({pick([s, texts()])})', lambda: f'Characters({s})', lambda: f'{pick(["ToUpperCase", "ToLowerCase"])}({pick([s, texts()])})', lambda: f'StringTake({texts()},{R.randint(-2, 2)})'])()
WIDE = 'aäéßñÀçøÅΩλжЯ€½²٣中☃😀 _-1'
def characters():
    s = text(5, WIDE)
    return pick([lambda: f'ToCharacterCode({s})', lambda: f'FromCharacterCode({listed(R.choice([R.randint(32, 126), R.randint(160, 900), R.randint(0x4e00, 0x4eff)]) for _ in range(R.randint(1, 5)))})', lambda: f'{pick(["LetterQ", "UpperCaseQ", "LowerCaseQ", "DigitQ", "PrintableASCIIQ"])}({pick([s, text(3)])})', lambda: f'StringCases({s},{pick(["LetterCharacter", "WordCharacter", "WhitespaceCharacter", "DigitCharacter"])})', lambda: f'ToUpperCase({s})', lambda: f'ToLowerCase({s})',
                 lambda: f'LetterNumber({text(4, "abcxyzAB1")}{pick(["", "", ",%sGerman%s" % (chr(34), chr(34)), ",%sDutch%s" % (chr(34), chr(34))])})', lambda: f'FromLetterNumber({R.randint(-30, 30)}{pick(["", ",%sSpanish%s" % (chr(34), chr(34))])})', lambda: f'StringReverse({text(5, "abñЯ中")})', lambda: f'CharacterRange({R.randint(60, 90)},{R.randint(60, 95)})'])()
def alike():
    a, b = text(7, 'abbc'), text(7, 'abbc')
    l = lambda: listed(pick('xyz12') for _ in range(R.randint(1, 6)))
    return pick([lambda: f'EditDistance({a},{b})', lambda: f'EditDistance({text(6, "aAbB")},{text(6, "aAbB")},IgnoreCase->True)', lambda: f'RomanNumeral({R.randint(0, 4200)})', lambda: f'FromRomanNumeral("{"".join(pick("IVXLCDM") for _ in range(R.randint(1, 6)))}")', lambda: (lambda n: f'HammingDistance("{"".join(pick("abc") for _ in range(n))}","{"".join(pick("abc") for _ in range(n))}")')(R.randint(0, 7))])()

KINDS = [(finding, 1400), (pieces, 900), (characters, 500), (alike, 250)]
def inputs():
    lines = pathlib.Path('tools/texts_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
    known = set(lines)
    for kind, many in KINDS:
        seen = set()
        while len(seen) < many:
            x = kind()
            if x not in known: seen.add(x)
        lines += [''] + sorted(seen)
    return lines

def write_full_table(asked, path, jars):
    symja = subprocess.run(['java', '-Xmx1200m', '-cp', jars + '/*', 'tools/AskSymja.java'], input=''.join('work\t' * (x != '') + x + '\n' for x in asked), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', errors='replace')
    if symja.returncode: sys.exit(f'Symja ends with {symja.returncode}: {symja.stderr[-1500:]}')
    said = symja.stdout.split('\n')
    assert len(said) == len(asked) + 1, 'Symja stopped early'
    rows = []
    for x, y in zip(asked, said, strict=False):
        # What is a pattern with a name everywhere else has a name of its own in this version if it stands for several.
        full = y.split('\t')[-1].replace('PatternSequence(', 'Pattern(')
        # Where it fails nobody knows what is right, and some things it only names by their place in the memory.
        if not x: rows.append('')
        elif y[:2] != '!\t' and y.count('\t') == 1 and '[B@' not in full: rows.append(x + '\t' + full)
    pathlib.Path(path).write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    print(sum(map(bool, rows)), 'lines of', sum(map(bool, asked)))

if __name__ == '__main__': write_full_table(inputs(), 'symbloo/texts/reference.txt', sys.argv[1])
