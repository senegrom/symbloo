# Writes symbloo/hyper/reference.txt, from the top folder: the inputs in tools/hyper_inputs.txt and random ones, and behind each of them what Symja 3.2.0 makes of it. An empty line begins anew, without the definitions of the lines before it.
# It needs Java and a folder with the jars of Symja, see eval_table.py:   python tools/hyper_table.py FOLDER
import pathlib, random, re, sys
from eval_table import write_table

R = random.Random(20270102)
pick, chance = R.choice, lambda p: R.random() < p

# For each % a whole number, a half, a third, or a decimal if there are any, for each # a whole one, for each @ one above 0.
FORMS = '''Hypergeometric0F1(%,x);Hypergeometric0F1Regularized(%,x);Hypergeometric1F1(%,%,x);Hypergeometric1F1(#,#,x);Hypergeometric1F1(%,%,x);Hypergeometric1F1Regularized(%,%,x);HypergeometricU(%,%,x);HypergeometricU(#,#,x);Hypergeometric2F1(%,%,%,x);Hypergeometric2F1(#,#,#,x)
Hypergeometric2F1(#,%,%,x);Hypergeometric2F1(%,%,%,x);Hypergeometric2F1(a,b,%,1);Hypergeometric2F1(a,%,%,x);Hypergeometric2F1Regularized(%,%,%,x);HypergeometricPFQ({%,%},{%,%},x);HypergeometricPFQ({%},{%,%},x);HypergeometricPFQ({a,%},{b,%},x);HypergeometricPFQ({%,%,%},{%,%},x)
HypergeometricPFQRegularized({%,%},{%,%},x);WhittakerM(%,%,x);WhittakerW(%,%,x);ParabolicCylinderD(%,x);StruveH(%,x);StruveL(%,x);AngerJ(#,x);WeberE(#,x);HankelH1(%,x);HankelH2(%,x);SphericalBesselJ(#,x);SphericalBesselY(#,x);SphericalHankelH1(#,x);SphericalHankelH2(#,x)
KelvinBer(%,x);KelvinBei(%,x);KelvinKer(%,x);KelvinKei(%,x);GammaRegularized(%,x);GammaRegularized(#,x);GammaRegularized(%,0,x);GammaRegularized(#,x,2);BetaRegularized(x,%,%);BetaRegularized(x,#,#);FactorialPower(x,#);FactorialPower(%,#);FactorialPower(x,#,%)
LerchPhi(x,#,%);LerchPhi(x,#,#);LerchPhi(%,#,x);PolyLog(#,x);PolyLog(%,x);AiryAi(x);AiryBi(x);AiryAiPrime(x);AiryBiPrime(x);InverseGammaRegularized(@,x);InverseBetaRegularized(x,@,@);BesselJZero(@,@);BesselYZero(@,@);AppellF1(%,%,%,%,x,1/3);MeijerG({{%},{}},{{%},{}},x)
ThreeJSymbol({#,@},{#,@},{@,#});SixJSymbol({@,@,@},{@,@,@});ClebschGordan({@,#},{@,#},{@,#});WignerD({@,#,#},x)'''.replace('\n', ';').split(';')

def decimal(): return f'{pick([-1, 1, 1, 1]) * R.randint(1, 500) / 100}'
def number():
    t = R.random()
    return str(R.randint(-3, 4)) if t < .35 else f'{pick([-5, -3, -1, 1, 3, 5, 7])}/2' if t < .75 else f'{pick([-7, -5, -4, -2, -1, 1, 2, 4, 5, 7])}/3'
def filled(form):
    with_decimals = chance(.4)
    marks = {'%': lambda: decimal() if with_decimals and chance(.6) else number(), '#': lambda: str(R.randint(-3, 4)), '@': lambda: str(R.randint(1, 4))}
    text = ''.join(marks[c]() if c in marks else c for c in form)
    if with_decimals:
        x = f'0.{R.randint(1, 99):02d}' if 'Inverse' in form or 'Beta' in form else pick([decimal(), decimal(), decimal(), f'({decimal()}+{decimal()}*I)'])
        text = re.sub(r'\bx\b', x, text)
    t = R.random()
    return f'D({text},x)' if t < .08 else f'FunctionExpand({text})' if t < .14 else f'Series({text},{{x,0,3}})' if t < .18 and not with_decimals else text

def inputs():
    lines, seen, i = pathlib.Path('tools/hyper_inputs.txt').read_text(encoding='utf-8').rstrip('\n').split('\n'), [], 0
    while len(seen) < 1400:
        text = filled(FORMS[i % len(FORMS)]); i += 1
        if text not in seen and text not in lines: seen.append(text)
    return lines + [''] + sorted(seen)

if __name__ == '__main__': write_table(inputs(), 'symbloo/hyper/reference.txt', sys.argv[1])
