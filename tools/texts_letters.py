# Writes symbloo/texts/kinds.blood, from the top folder: what the Unicode tables that come with Python say of characters, as far as Blood's library does not know it.   python tools/texts_letters.py
import string, unicodedata

CHARACTERS = [chr(c) for c in range(0x110000) if not 0xD800 <= c <= 0xDFFF]
DIGITS = string.digits + string.ascii_lowercase

def base_36(n):
    text = ''
    while True:
        text = DIGITS[n % 36] + text; n //= 36
        if not n: return text
def ranges(fits):
    """Each run of characters that fit as its distance from the end of the one before, and behind a colon how many there are, unless it is one."""
    words, end, start = [], 0, None
    for c in CHARACTERS + ['\0']:
        if c != '\0' and fits(c):
            if start is None: start = ord(c)
            last = ord(c)
        elif start is not None:
            words.append(base_36(start - end) + (':' + base_36(last + 1 - start) if last > start else '')); end, start = last + 1, None
    return words
def in_lines(words, between=' ', most=170):
    lines = ['']
    for w in words:
        if len(lines[-1]) + len(w) > most: lines.append('')
        lines[-1] += w + between
    return [l.rstrip(' ') if between == ' ' else l for l in lines]
def one_for_one(c, change): return change if len(change) == 1 else c
def constant(name, about, lines): return [f'/// {about}', f'const {name}: [str; {len(lines)}] = ['] + [f'    "{l}"' for l in lines] + [']']

with_marks = {}
for c in CHARACTERS:
    parts = unicodedata.normalize('NFD', c)
    if len(parts) > 1 and unicodedata.category(parts[0])[0] == 'L' and all(unicodedata.category(p) == 'Mn' for p in parts[1:]): with_marks.setdefault(parts[0], []).append(c)
pairs = [f'{b}{"".join(cs)}' for b, cs in sorted(with_marks.items())]

out = ['/// Kinds of characters that Blood\'s library does not know, from the tables of Unicode ' + unicodedata.unidata_version + '. Written by `tools/texts_letters.py`: change that one.', 'namespace symbloo', '',
       '// A run of characters is told by its distance from the end of the one before, in the base 36, and behind a colon stands how many they are, unless it is one.']
out += constant('DECIMAL_DIGITS', 'The digits from 0 to 9 of all scripts.', in_lines(ranges(lambda c: unicodedata.category(c) == 'Nd')))
out += constant('PUNCTUATION', 'What separates and encloses words.', in_lines(ranges(lambda c: unicodedata.category(c)[0] == 'P')))
out += constant('SMALL_LETTERS_ALONE', 'Small letters that have no capital one.', in_lines(ranges(lambda c: c.islower() and one_for_one(c, c.upper()) == c)))
out += constant('CAPITAL_LETTERS_ALONE', 'Capital letters that have no small one.', in_lines(ranges(lambda c: c.isupper() and one_for_one(c, c.lower()) == c)))
out += constant('WITH_MARKS', 'A letter, and behind it all that are the same one with marks such as accents.', in_lines(pairs, ' ', 150))
open('symbloo/texts/kinds.blood', 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print(len(pairs), 'letters have some with marks,', sum(map(len, with_marks.values())))
