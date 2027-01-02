# Writes symbloo/texts/kinds.blood, from the top folder: what the Unicode tables that come with Python say of characters, as far as Blood's library does not know it.   python tools/texts_letters.py
import unicodedata

CHARACTERS = [chr(c) for c in range(0x110000) if not 0xD800 <= c <= 0xDFFF]

def runs(fits):
    """Where each run of characters that fit begins, and the first one behind it."""
    ends, inside = [], False
    for c in CHARACTERS + ['']:
        if (c != '' and fits(c)) != inside: inside = not inside; ends.append(hex(ord(c)) if c else '0x110000')
    return ends
def in_lines(words, between, most=170):
    lines = ['']
    for w in words:
        if len(lines[-1]) + len(w) > most: lines.append('')
        lines[-1] += w + between
    return [l.rstrip(' ') for l in lines]
def one_for_one(c, change): return change if len(change) == 1 else c
def kind(name, about, fits): words = runs(fits); return [f'/// {about}', f'const {name}: [u32; {len(words)}] = ['] + [f'    {l}' for l in in_lines(words, ', ')] + [']']
def texts(name, about, words): lines = in_lines(words, ' ', 150); return [f'/// {about}', f'const {name}: [str; {len(lines)}] = ['] + [f'    "{l}"' for l in lines] + [']']
def of(*categories): return lambda c: unicodedata.category(c) in categories

with_marks = {}
for c in CHARACTERS:
    parts = unicodedata.normalize('NFD', c)
    if len(parts) > 1 and unicodedata.category(parts[0])[0] == 'L' and all(unicodedata.category(p) == 'Mn' for p in parts[1:]): with_marks.setdefault(parts[0], []).append(c)
double = [c for c in CHARACTERS if len(c.upper()) > 1]

out = ['/// Kinds of characters that Blood\'s library does not know, from the tables of Unicode ' + unicodedata.unidata_version + '. Written by `tools/texts_letters.py`: change that one.', 'namespace symbloo', '',
       '// A kind is told by the characters at which its runs begin and end, in turn, where the end is the first one behind a run.']
out += kind('DECIMAL_DIGITS', 'The digits from 0 to 9 of all scripts.', of('Nd'))
out += kind('PUNCTUATION', 'What separates and encloses words.', lambda c: unicodedata.category(c)[0] == 'P')
out += kind('MARKS_ON_LETTERS', 'Accents and other marks that take no room of their own.', of('Mn'))
out += kind('MARKS_BESIDE_LETTERS', 'Marks that take some room, or stand around a letter.', of('Mc', 'Me'))
out += kind('LETTERS_AS_NUMERALS', 'Numerals that are letters by their form, such as the Roman ones.', of('Nl'))
out += kind('LETTERS_AS_SIGNS', 'Letters in circles and squares.', lambda c: unicodedata.category(c) == 'So' and (c.isupper() or c.islower()))
out += kind('RAISED_LETTERS', 'Small letters that only stand for something beside others, as those above a line do.', lambda c: unicodedata.category(c) in ('Lm', 'Lo') and c.islower())
out += kind('SMALL_LETTERS_ALONE', 'Small letters that have no capital one.', lambda c: c.islower() and one_for_one(c, c.upper()) == c)
out += kind('CAPITAL_LETTERS_ALONE', 'Capital letters that have no small one.', lambda c: c.isupper() and one_for_one(c, c.lower()) == c)
out += kind('WITH_SEVERAL_CAPITALS', 'Letters that become several ones as capital letters.', lambda c: len(c.upper()) > 1)
out += texts('SEVERAL_CAPITALS', 'Each of these, and behind it its capital letters.', [c + c.upper() for c in double])
out += texts('WITH_MARKS', 'A letter, and behind it all that are the same one with marks such as accents.', [f'{b}{"".join(cs)}' for b, cs in sorted(with_marks.items())])
open('symbloo/texts/kinds.blood', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print(len(with_marks), 'letters have some with marks,', sum(map(len, with_marks.values())))
