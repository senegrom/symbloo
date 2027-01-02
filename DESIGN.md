# How the library is built

## The parts, from below

| Folder | What it has | Rests on |
| --- | --- | --- |
| `number` | `Whole` and `Fraction`, of any size; `Limits` and `GivenUp`, for what would take too long | |
| `poly` | `Poly`, polynomials in several letters with whole coefficients, their greatest common divisors and factors; `Ratio`, their quotients in lowest terms | `number` |
| `digits` | `Real` and `Complex` with as many digits as wanted, and the functions of them | `number` |
| `term` | `Kernel` and `Term`: expressions, reading and writing them, and their order | `number` |
| `eval` | working out an expression: what the arguments go through, patterns, definitions and rules; sums, products and powers | `term`, `digits` |
| `functions` | `Sin`, `Log`, `Abs`, `Floor` and their relatives; decimals, and the value of an expression with as many digits as wanted | `eval`, `digits` |
| `forms` | expressions as polynomials, and back; `Expand`, `Together`, `Factor`, `Apart`, `Collect`, `Simplify` and their relatives | `eval`, `poly` |
| `integers` | number theory, counting, digits; `Gamma`, `Erf` and other functions with names of their own, and polynomials with names | `functions`, `forms` |
| `steps` | whether something is zero; a field for the entries of a matrix, and its steps by Gauss and Jordan | `functions`, `forms` |
| `lists` | lists, tables and loops; matrices; equations, and inequalities with one unknown | `steps` |
| `calculus` | derivatives, limits, series, integrals, sums and products | `steps`, `integers` |
| `decimals` | the right digits of decimals in functions that know nothing of errors; integrals, sums and zeros with many digits; the digits of numbers and how they are shown; what is too large for a double | `lists`, `calculus` |

`number`, `poly` and `digits` know nothing of expressions and are of use by themselves.

## Numbers with many digits

Every operation of a `Real` or a `Complex` is told how many binary digits its result is to have, and gives them all, but for one unit in the last: `x.sin_cos(170)`, `z.gamma(170)`. In a `Complex` that holds for each of the two parts, however
much smaller one is. It holds for one operation, not for many in a row: where a sum nearly cancels, the digits that its parts had wrong come to the front. So whoever works out an expression looks at the sizes of the parts and of the sum, and
does it again with more digits if too few are left. Something that gets smaller as often as that is done is a candidate for zero.

A function that has no value there, such as the logarithm of 0, gives nothing, and so does one whose value has more than 2^40 digits before or behind the point.

## Polynomials

A `Poly` has its terms in lexicographic order, in two rows of words. In the first the powers stand, four letters in a word, so that terms compare, multiply and divide like numbers, also with thirty letters. In the second the coefficients stand,
each in as many words as the largest one needs, mostly one. So a polynomial takes two pieces of memory, however many terms it has.

Whatever divides several polynomials is first looked for modulo a prime of 62 binary digits, with numbers in the place of the letters. That says how high the powers of a common divisor can be at most. Mostly that is 0, which is a proof that there is none.
Otherwise it is put together from its values, one letter after the other, as Richard Zippel proposed, and then divided into both. If that goes without a rest and its powers are as high as they can be, it is the greatest one, whatever the prime and the numbers were.

Irreducible factors are found in the same way from those of a polynomial in one letter. That one is split modulo a prime (Cantor and Zassenhaus), lifted to a power of it (Hensel), and its parts are combined.
A factor in several letters is irreducible because the one in one letter is. Combining can take very long for a few polynomials, and then `Limits` ends it. The usual ones of that kind, such as `x^360-12` and `x^720-1`,
never come to that: they go from x to x^2, from there to x^4 and so on, and each time the numbers at both ends or the factors so far say at once what happens.

A `Ratio` is a quotient of two that have nothing in common, not even a number. It cancels as `Fraction` does: only what can have something in common is looked at.

## Expressions

A `Kernel` holds every expression once, and a `Term` is its number there. So a `Term` can be copied and compared like a number, equal parts take no more room than one, and what has been found out about an expression can be noted beside it.
Whatever makes an expression needs the kernel: `k.make(PLUS, [a, b])`, `k.read("a+b")`. Nothing is worked out until `k.evaluate(t)`.

An expression is a name, a number, a text, or a head with arguments, as in Symja and Mathematica: `a+2*b` is `Plus(a, Times(2, b))`. The names that the library knows have fixed numbers, which are written down in `term/names.blood` by
`tools/names.py`. So a function that looks at an expression is a `match k.what(t) { PLUS => .., TIMES => .. }`.

How an expression is typed and written, in which order its parts stand, and what a function makes of it are as in Symja, with round brackets: `Sin(x)`. Where this library differs on purpose, the test says why.

`k.read(text)` and `k.write(t)` share one table of operators, `term/operators.blood`, so a new one is a line there. What is written means the same when it is read again, but a decimal has no more than six digits then, `HoldForm` is not
shown, and a name that a program has made with capitals, such as `Foo`, is read as `foo`. `k.write_full(t)` shows the whole structure. `k.compare(a, b)` is the order in which the parts of a sum and a product stand: `x`, `2*x` and `x^2` are
neighbours, and it never goes round in a circle, which cannot be said of every order of this kind.

## Working out

`k.evaluate(t)` works out the head, then the arguments, as far as the marks of the head allow (`IS_HOLD_FIRST` and its relatives), spreads what is flat, puts in order what has no order, looks for a definition, then for what is built in, and does
all that again until nothing changes. What has been seen to be its own value is noted as such and costs nothing the next time, until a name in it gets another meaning. A condition, as in `f(x_) := x /; ready`, can look at names that are not in the
expression. What depends on such a one is looked at again after every definition.

A function is built in by one line in `eval/built_in.blood`, in the table of its kind: first those whose arguments are worked out, then the few that hold them, such as `If`. The line says for how many arguments it is there and calls a method
that gives the new expression, or nothing if the call stays as it is. The new expression is worked out again, so `Sqrt(x)` only has to say `Power(x, 1/2)`.

Numbers of all kinds are put together by `Number.add` and its relatives. Whatever is a number but does not look like one, as `Sqrt(2)-1`, can be asked for its sign: `k.sign(t)` works with doubles and an estimate of their error, and says
nothing where that is not enough. A function with the mark `NumericFunction` takes part in that as soon as it gives a double for a double: how far it can be off is found by asking it for the values around its argument. All roots of numbers
and constants in a product are brought into one form (`eval/roots.blood`), in whatever order and in whatever powers of the same primes and constants they were typed; Symja has several forms there. Where the minus stands in a product with a
sum, as in `-(a+b)*x` and `(-a-b)*x`, is left as it was typed, as in Symja, but a sum sees that the two are the same.

What goes wrong is said by `k.say(..)` and fetched by the caller with `k.take_messages()`. Nothing is printed. `Limits` say how long, how far and how deep to work: beyond them `evaluate` fails with `GivenUp`, and the kernel can go on with
something else. An expression with more parts than there may be steps is given up as well, where each part counts as often as it occurs. So whoever goes through a value, to write it for example, comes to an end.

## Functions of numbers, and their values

`k.value_with(t, bits)` works an expression out with as many certain binary digits as wanted. Every number on the way has a bound for how far off it can be, and every function says what becomes of that (`functions/close.blood`). So it is seen
in the end how much is certain, and if that is too little, because nearly everything has cancelled, all of it is done again with more digits, up to a limit. Something is never said to be 0, only how near to it it lies. Where a function jumps, as
`Floor` does and a logarithm along the numbers below 0, there is a value only if it is clear on which side the argument lies. Another function takes part with one line in `Digits.call`.

Three things rest on it. A sign or a comparison is first tried with doubles, which is quick, and if they leave too much open, with up to 120 decimal digits (`Kernel.near`). `Floor(Pi^100)` is exact. And a function of a decimal is worked out with
80 binary digits and then rounded, so it is the nearest double or the one beside it, and on the right side of every jump. So are powers of `E` and of complex numbers. Where fewer digits are certain then than a double has,
as in the smaller one of two parts, 300 are tried, and what cannot be told from 0 even then is 0.0.

A function of an angle always comes to the same form, whatever way it was typed. A minus goes out, whole quarters of a circle go out of a sum, a factor `I` turns the circle into the hyperbola: `Sin(x+2*Pi/3)` is `Cos(Pi/6+x)`, `Sin(I*x)` is
`I*Sinh(x)`. The angles with a short sine stand in one table, `ANGLES`, for all six functions, and the functions that go back use it too: a double says which angle it can be, and then the exact value there has to be the same. In a product
functions of the same angle come together, so `Sin(x)*Sec(x)` is `Tan(x)`, and in a sum `Sin(x)^2+Cos(x)^2` is 1. What is right only for some values of the letters is not done: `Log(x^2)` stays, for `2*Log(x)` is something else for an `x` below 0.
Only at single points is that taken lightly, as in Symja: `ArcCot(-x)` is `-ArcCot(x)`, but for an `x` of 0 both are `Pi/2`. And `Floor(y)` counts as one whole number in `Sin(x+Pi*Floor(y))`, which it is for a real `y`.

Where something lies as near to 0 as these digits can see, `Sign`, `Abs`, `ArcTan(x, y)`, `Floor` and their relatives ask `steps` for a proof that it is 0: `Sign(Sqrt(2)+Sqrt(3)-Sqrt(5+2*Sqrt(6)))` is 0. What cannot be proven stays as it is.

`k.least_sign(t)` says whether something is above 0, or at least not below, whatever its letters stand for. So `Sqrt(Abs(x)^2)` is `Abs(x)`, but `Sqrt(x^2)` stays. `ComplexExpand` takes the letters for real numbers and asks the same question with that in mind:
there `Sqrt(x^2+y^2)` needs no angle, and `Sqrt(x^2)` is `Abs(x)`. What `f(x)` is nobody knows, so it stays as it is, unless only one of its two parts is wanted.

`Rationalize(x)` takes the first fraction `p/q` in the continued fraction of a decimal that is nearer than `1/(10^4*q^2)`, which is hardly ever chance: `1/3` for `0.33333`. If there is none, or wherever another part of the library needs a fraction for a
decimal, it is the first one that is the same double. What is longer than a million binary digits is not written down by anything here, and stays as it was typed.

The tests take every line of the table once more: whatever numbers its letters stand for, above 0, below 0 or complex, the value of what was typed has to be the value of what came out.

## Decimals that know their digits

`N(Pi, 30)` is a `Sure`: a `Real` with some digits to spare, and how many decimal digits of it are right, which need not be a whole number: a relative error of 10^-p, or an absolute one for 0. In a sum the absolute errors add, in a product the relative ones
(`digits/sure.blood`). So `2.5`20-2.4007`3` has 1.6 right digits, and where not one is left it is a 0 that knows how far off it can be.

A function is asked for its value in the middle of its arguments, and at places beside that how much it changes within their errors; that is the error of the value (`functions/precise.blood`). So every function that `k.value_with` knows takes such numbers, without a word about its slope, and
where it has none, as `ArcCos(x)` at 1, the change itself is taken. This holds to the first order, as in Symja: it is no proof, unlike the bounds of `k.value_with`.

Beside such a number an exact one has as many digits as are needed, and beside a double only the double's digits count.

Most functions are written for exact numbers and for doubles. Those of them that `is_asked_again` names, such as `Det`, `Solve` and `Together`, need not know about errors either (`decimals/changes.blood`): each is asked with the simplest fractions that the numbers can be, in decimals with
25 digits more than the best of them has, and then again with each number moved up and down by as much as it can be off. As much as the numbers in the result change, they can be off themselves. More than 12 parts of numbers are moved all at once, eight times with signs by chance, and what comes of that is taken
times the root of how many they are. Two numbers that look the same are moved by themselves. While such a function works, `k.work.many_digits` says how many digits `decimal_one`, `decimal_zero` and every decimal that is wanted on the way have. A new function that makes doubles of such numbers needs a line in `is_asked_again`, and nothing else.

In a result with letters a moved number can change what both sides of a fraction are multiplied with, and then its numbers say nothing. So where one of them jumps, every sum is written with its last number taken out (`with_leads`), and compared again. Where the result has another form altogether, as where something cancels for the
simplest numbers only, its numbers have no more right digits than the worst of those given.

Whether a matrix can be singular within the errors of its entries is told by an elimination that carries an error along for every entry, and goes on with the number that is known best (`rank_by_digits`). Then `Inverse` and `LinearSolve` say so instead of a result without one right digit. `MatrixRank` and `NullSpace` take no
entry for better known than to the last digit of the largest one, as with doubles.

With `WorkingPrecision` an integral is a sum over places that crowd towards its ends, twice as many in each round, in pieces if the function has some; an endless sum is added up if its terms get small quickly, and else goes where Levin's transformation says with two different numbers of terms; and a zero that doubles have
found is made better by Newton's method (`decimals/by_digits.blood`). `N` of an integral or a sum without a formula goes the same way.

What is too large for a double is a decimal with the digits that are right then: `E^1000.0` has 13 of them, for the sixteenth digit of 1000.0 is the thirteenth of its power. Too small for one is 0.0, as in Symja. What is so large that nobody can write it down is `Overflow()` (`decimals/beyond.blood`).

The form of `ScientificForm(x)` and its relatives is made when the call is worked out, and kept in `k.work.dressed` beside the call, which stays what it is; only the writer looks there, for a text on one line, and `k.lines_of_form` for that of `ToString`, with exponents above the line (`decimals/number_forms.blood`).
`$MinPrecision`, `$MaxPrecision` and `$MaxExtraPrecision` are names with a value of their own, and `k.work` keeps what they say, for every number that is made asks for it (`decimals/settings.blood`).

## Forms

`forms` is the bridge between expressions and polynomials, and what is built on it: `Expand`, `Together`, `Factor`, `Apart`, `Collect`, `Simplify` and their relatives.

`k.letters_of([t, u])` says what stands for a letter in expressions: whatever is neither a number, nor a sum, a product or a whole power, such as `x`, `Sin(x)`, `2^x`, `Sqrt(2)`, `I`. Letters that depend on each other become powers of one, and
a letter whose power is something simpler has a rule for it: `x^(1/3)` and `Sqrt(x)` are powers of `x^(1/6)`, the square of `Sqrt(1+x)` is `1+x`, and beside `(-1)^(1/6)` the root of 3 is `(-1)^(1/6)-(-1)^(5/6)`. Then `k.to_ratio(t, ls)` is a `Ratio`, and `k.from_ratio(x, ls)` an expression again.
Where a power would get too high for a polynomial, the letter is a higher one itself, of which all that are there are powers: `1+2*E^(p/q)+E^(2*p/q)` has a form for any `p` and `q`. If there is none, the expression stays as it was typed.
`ls.without_roots_below(x)` gives equal values the same form: roots below the line go away by Euclid's algorithm with the polynomial that they are a zero of. So a difference is 0 if and only if it looks like it, as far as the letters have nothing in common that
their rules do not say. `Sin(x)` and `Cos(x)` have, and so have `Sqrt(x^2-1)` and `Sqrt(x-1)*Sqrt(x+1)`; for these see `steps`.

On the way a quotient is a product of powers of polynomials (`Factored`). Only a sum is multiplied out, over the least common denominator, for which the denominators are split just as far as they have something in common. So `1/((1+x)^2*(2+x))` keeps its two factors,
`Together` and `Factor` only have to write down what is there, and powers with high exponents cost nothing. Decimals take part as well: 1.5 is 3/2 times a letter that stands for 1.0, all of whose powers are itself, and 0.1 is 1/10, the simplest fraction that is the same double. So exact numbers beside decimals stay exact, `(x^2-0.01)/(x-0.1)` is `0.1+x`,
and in the end the numbers go back into the sums as somebody would type them: `1/(0.7+0.3*x)`. One fraction in which nothing cancels stays as it was typed, with its signs.

For the polynomials a root is a letter like all others, so they do not see that `x^2-2` can be divided by `x-Sqrt(2)`. Where roots of numbers or `I` occur, `roots.blood` looks once more: for common divisors by Euclid's algorithm with whole numbers in the place of all letters
but one first, because most have none, and for factors with `I`, or with a root that `Factor(x^2-5, Extension->Sqrt(5))` asks for, by Trager's method: the product with the conjugate has whole coefficients, and each of its factors has one in common with the original.

`Expand` does not need polynomials: it works out every term by itself, a power of a sum by the multinomial theorem. The functions that go by the powers of a part, such as `Collect` and `Coefficient`, use it for what has the part in it, and leave the coefficients as they were typed.

`Simplify` measures an expression as Symja does: 1 for each name, head and digit. It takes the shortest form of every part, then of the whole: multiplied out, as one fraction with either side as a sum or a product, square-free or, for `FullSimplify`, irreducible factors, as partial
fractions, without the square of a cosine or of a sine, by the angles, their sums and their multiples, with what is common outside. Then again, as long as it gets shorter. A form with more than some thousand terms is not looked for, and when the time that the `Limits` allow is nearly over, the best form so far is the answer. Every form is an equality for all complex
numbers, so the value never changes.

Behind it can stand what is assumed, as in `Simplify(Sqrt(x^2-2*x+1), 0<x<1)`. That is kept as a range for each letter: between which numbers it lies, with or without the ends, and whether it is whole (`assumed.blood`). From the ranges of its parts follows that of an expression,
and from that what its size, its sign and its real part are, what can leave a root or a logarithm, how many half turns leave a sine, and whether a comparison is true. Logic is held against a table of all that its atoms can be.

## Whole numbers and special functions

What is said about whole numbers rests on `number`: which primes one is made of, how many there are, roots and powers modulo a number. A function of them is a method that takes the call and gives the result, or nothing if the call stays as it was typed.
Whatever can take long, as a product of two large primes or all orders of twelve things, looks at the `Limits` and is given up. The numbers `n+m*I` have primes of their own (`gaussian.blood`); each of them is turned until it lies between 1 and `I`, so there is only one way to
write a number as a product.

A special function with a name, such as `Gamma`, goes through three things:

1. For decimals the same is asked for the exact numbers that they are. If that has an exact value, it is rounded: `Zeta(-1.0)` comes from `-1/12`, and `Gamma(0.0)` is infinite.
2. The rules of a table, `KNOWN_VALUES` in `special.blood`, are written as they would be typed: `"Erf(x_,Infinity)->Erfc(x)"`. They are read when one of them is asked for, and the first that fits counts. Then come the few functions whose values have a formula, such as `Zeta` for even
   numbers, and a minus or a factor `I` goes out of the argument.
3. Digits come from one line in `special_about` (`values.blood`). It works the function out with about as many digits as asked for, and says up to which power of 2 the result may be off. `special_value` asks again with more, until enough are good in each part of a complex number. So a
   value is right also where the terms of a series are far larger than their sum. If an argument is only known up to something, the value is looked at a little farther away as well, and on both sides of a jump: as much as it changes there it can be off. `N` and `k.value_with` know the
   function as soon as the line is there.

So a new function is a line in `eval/built_in.blood`, some rules, and a line for its digits.

Most of these digits are sums of the same kind, `Complex.series`, whose terms follow from each other by adding 1 to some numbers. A series that cannot get small in time is not begun. What is used in its place far from 0 is a series in `1/z`, which is good up to the place where its terms
begin to grow. The function 2F1 of Gauss (`gauss.blood`) goes everywhere: it is made of others of its kind in `1-z`, `1/z` or `z/(z-1)`, whichever is the smallest. Where two parts of such a sum are infinite and only their difference is not, as for whole orders of `BesselY`, one of the
numbers is moved by something tiny and twice as many digits are taken. Quotients of gamma functions cancel as logarithms if they are large, so `Binomial(0.5,10^20)` has a value. Elliptic integrals come from the symmetric ones of Carlson (`elliptic.blood`).

A hidden zero, as `ChebyshevT(1.5,0.5)`, is looked for with some 2200 binary digits more, which is further than from the largest double to the smallest. What is exactly 0 says so at once. A number of which nothing is certain even then is 0.0 only if it is smaller than any double, and
otherwise it has no value: so what a function says about its error may be too much, but never makes a wrong number. Too little it must not be, and for each value from mpmath a test asks for that.

## The search for a zero

`k.is_zero(t)` says whether an expression is zero for all values of its letters: `No`, `Yes`, or `UpTo` so many digits.

One value that is certainly not 0 is a proof that it is not, and nearly always the first point has one, with numbers of about 1 for the letters. `k.value_with` gives the value together with a bound for its error, so a small value is told from none, whatever has
cancelled on the way. If the value can be 0, everything is written with exponentials, for these have no hidden relations but the ones that the bridge of `forms` knows: `Sin(a-b)` and `Sin(a)*Cos(b)-Sin(b)*Cos(a)` are the same then, and logarithms of
fractions are sums of those of primes. If the polynomials cancel, it is zero. If not, what stands before the letters that have no rules is looked at, each by itself. When that is made of roots alone it is a quotient of two whole algebraic numbers, and there
is a bound below which the first of these can only be 0. So a value with enough digits decides: `Sqrt(5+2*Sqrt(6))-Sqrt(2)-Sqrt(3)` is zero and `Sqrt(10^400+1)-10^200` is not, and both are proven.

What is left is looked at with some hundred digits, and with letters at other points as well. A sum of functions without jumps and corners is zero everywhere if it is zero around one point, so eight are enough. With roots, logarithms and the like there are 160, real ones of
both signs and complex ones whose directions go round evenly, for `Sqrt(a^2)-a` is zero for half of them only, and `Sqrt(1/(3+I))*Sqrt(x+3)-Sqrt((x+3)/(3+I))` for nineteen of twenty. Only what is seen counts: where a term has no value, or is smaller than any number here, as
`E^(-10^14)`, nothing is said to be 0. Beside decimals the last digits do not count: what matters is how large the terms were that have cancelled.

An exponent can be too large for any number and any polynomial, as in `E^(-a/(1.38e-23*b))`. Then it gets a name, `y`, and a power with twice that exponent is `E^(-2*y)`. So what such powers have to do with each other is still seen. The same is done for polynomials with exponents that
do not go together, as in `E^(-0.123456*t)` beside `E^(-0.2*t)`, for as powers of one letter these would be the 1929th and the 3125th.

## A matrix, step by step

`k.steps_of(table, n)` gives one table for each step of Gauss and Jordan. Numbers alone are reckoned with as they are, decimals with a difference that counts as 0 if it is much smaller than what it comes from. Everything else is done in a `Field`.

There an entry is a quotient of polynomials, for all entries of the matrix in the same letters, which are those of the bridge. The entries that come up are quotients of determinants of the first matrix, and `Ratio` cancels what these have in common, so
they stay short. That only works as long as every entry is what the polynomials make of it: if `Sqrt(2)^2` became 2 on the way, much less would cancel in the next steps. So the rules of the letters are used beside the reckoning: to see
whether an entry is zero, and to show it. What is zero, however it looks, is the exact 0 from then on.

Whether an entry is zero is clear at once if the letters have nothing in common but their rules, as names, `I` and roots of primes. Otherwise doubles say of nearly every entry that it is not, and `k.is_zero` decides about the others.

What is shown is the shortest of a few forms: with and without the rule that `Sin(x)^2` is `1-Cos(x)^2`, with and without roots of numbers below the line, multiplied out or factored. It is put together by hand, for `Sqrt(2)/2` is `1/Sqrt(2)` as soon as it is
worked out.

Beside decimals the constants are numbers, or each of them would be one more letter. They are taken with thirty digits and each of them a little off, and all is done a second time with constants that are farther off. A term that is of the same size
both times means something, and one that is much smaller the first time is only what rounding has left, as in `(Log(6)-Log(2)-Log(3))*x`. No tolerance has to be chosen for that.

A `StepSheet` is for a window in which such tables are shown and changed. `sheet.read` takes an entry as it is typed, where `0.1` is `1/10`, or says why it cannot be read. `sheet.steps` goes on from any table, also if one of its entries was changed: the sheet keeps the quotient
with which every entry was reckoned, for from what is shown alone the entries would get longer with each table, and decimals would lose their last digits. It gives the tables so far if it takes longer than the kernel's `Limits` allow.
`k.write_entry` and `k.value_text` write an entry and its value. A decimal that is typed as it was written is the same entry again.

## Lists, matrices and equations

All of it is in `lists`.

**Lists** are expressions whose head is `List`, and nearly everything that works for `{a,b}` works for `f(a,b)`. A function is a line in the table of its kind in `eval/built_in.blood` and a method in one of the files here. Sums of decimals are added exactly and rounded
once. A loop is left by failing: `Break()`, `Return(x)` and `Throw(x)` note what was said and fail up to the one that they are meant for (`loops.blood`).

**Matrices** (`rows.blood`) have quotients of polynomials as entries, all in the same letters and with no root below the line. So equal entries look the same, and what cancels is gone. An entry becomes a pivot only after `k.is_hidden_zero` has shown that it is not 0, for
`Sin(x)^2+Cos(x)^2-1` would be a wrong one. Determinants and characteristic polynomials take no division at all (the method of S. J. Berkowitz), so nobody has to ask that there; a determinant of fractions alone goes by E. H. Bareiss, which takes far fewer steps. Where all entries are numbers and some of them decimals, each has a bound for its error
beside it (`Near`), and only what is clearly larger than that can be a pivot. For a rank or a null space the last digit of the largest entry is such a bound as well, as usual, but not for an inverse matrix: `{{1.0*^-20,0},{0,1}}` has the rank 1 and an inverse.

**An equation with one unknown** is a polynomial in the letters, in the sense of `forms`, that have the unknown in them (`unknown.blood`). With one such letter, as in `E^(2*x)-5*E^x+6`, its zeros are found first: by factors, by the formulas for the degrees up to 4, and for
two terms of any degree (`zeros.blood`). Then a table, `WAYS_BACK`, says for which `x` the function in it has this value, with which period others follow, and for which values it is so. Several letters are made one: a product falls apart into its factors, logarithms are put
together, sines become exponentials, and `x^2*E^(3*x)` and its like lead to `ProductLog`. Of `a^x == b` and of `ProductLog` only the main solutions are told, with a message that there are more.

**Families of solutions** have a whole number in them, `C(1)`. Every period brings one of its own, with the next number that stands for nothing else, neither in the equations nor in another unknown. Whole turns go out of angles and exponents (`without_turns`), so what is
0 for all members is seen to be 0. Of some families only a part fulfils the equations, as of `2/3*Pi*C(1)` for `Sin(3*x)/Sin(x) == 0`: after how many steps the equations repeat themselves says how many members have to be tried, and then the family falls apart into those that do.
Bounds for an unknown are bounds for its `C(1)`, and if there are two of them the members are told one by one. In decimals only the member nearest to 0 is told, and that there are more, unless only real solutions are asked for or other letters are left in it: so does the newer Symja. In the end the numbers are the
first ones that nobody has typed, `C(1)` beside a `C(4)` in the equations.

**Systems** (`solve.blood`) in which every unknown stands alone are solved by the steps of Gauss and Jordan. The others fall apart into the factors of their equations, too. Then those with a single unknown are solved, then those in which an unknown stands alone, and of two
others with a higher power of an unknown the resultant is free of it. What comes out is put into all equations, and into what was demanded beside them. For a number thirty binary digits decide, however much cancels. Where no digits say anything, because it lies on a cut, as the
logarithm of a number below 0 that does not look real, it is taken for what it is there, and nothing is divided by something that is 0 without looking like it. With letters it is tried for some dozen numbers in their place: what never holds is left out, and what holds for some only, as `x->a^2` for `Sqrt(x)==a`, is told with its condition as
soon as anything was demanded. `Reduce` goes the same way, but tells every case: where it divides by something with letters it solves the equations once more with that being 0, and where there are solutions that it cannot tell it says nothing.

**Inequalities** with one real unknown (`reduce.blood`): between the places where two sides are equal, where one of them has no value or begins to be real, nothing changes. So each of these places is looked at, and one number between each two of them.

That no real solution is lost is held against somebody who knows no rules and only looks at the values at 40,000 places between -10 and 10 (`zeros.txt`).

`NSolve` goes the same ways with numbers of 200 binary digits where there is no short formula, and `FindRoot` goes from a place to a zero by Newton's method, whatever the function is.

## Derivatives, limits, integrals and sums

All of it is in `calculus`, and each part rests on the one before.

**Derivatives** come from one table, `SLOPES` in `derive.blood`: a function, one of its arguments, and the slope as it is typed. A new function is a line there. `k.derivative(t, by, ..)` is for the other parts.

**Expansions** are sums of powers of something small, with any numbers as exponents and with what is left out noted beside them (`expansion.blood`, and `special.blood` for the single functions). Where a function has cuts, such as the logarithm along the
numbers below 0, it matters on which side of them something comes near: `side_of_cut` says so, and where nobody knows there is no expansion. `Series` writes expansions down, and they have to be right on both sides of the place. `Log(x^2)` is `2*Log(x)` only for
an `x` above 0. So what is missing for the others is a letter of its own, a `turn`, and comes back in the end.

**Limits** need only the first term of an expansion, but of the right thing: of all parts that grow without an end the fastest ones are made powers of one letter, as Dominik Gruntz proposed, and what stands before the first power has parts that grow less
fast. Sines of something infinite are letters of their own, and there is a limit only if it does not depend on them. A function that nobody knows for something infinite, as the `f` in `f(x)-E^x`, could be larger than all the others, so there is no limit then.
What is found, a limit or a series, is held against the values nearby: they have to come nearer to it, for a series as quickly as it says.

**Integrals** are found as somebody does it by hand (`integrate.blood`), one method after the other; `primitives.blood` has the tables, `quotient.blood` the quotients of polynomials, `angles.blood` the sines and their powers, and `with_powers.blood` and
`with_roots.blood` what their names say. No method has to be right in every case, for whatever it finds is differentiated, and only if that is shown to be the function (`k.is_zero`) it is given out.

With limits at both ends a second thing has to be shown: that the integral has a value everywhere between them and does not jump. The way from one end to the other is covered with balls until the values on each of them are enclosed (`definite.blood`, and `bounds.blood`). So
`1/x` from -1 to 1 stays as it was typed. Where a tangent in it is infinite the way goes on behind that place, with the limits on both sides of it. Between decimals everything is worked out with fractions first, for where large terms cancel the last digits
of a double are all that is left. What has no integral without limits, but one from 0 to infinity, is a line in `AREAS`.

Letters get numbers above 0 for that (`within.blood`), in several orders and sizes, and `k.work.given` has them while it lasts. Where there is a value, it has to be the same for all of them. So `Sin(p*x)*Sin(q*x)/x^2` stays if nobody says which one of `p` and `q` is larger.
What is assumed can also allow numbers below 0, as `a != 0` does. Then the integral, or the limit, is worked out with `-a` as well (`for_all_signs`), and has to be the same, or the function is the same for both and the result has the size of `a` in it. Between complex
numbers an integral goes straight on from one to the other.

`pieces.blood` finds the places where `Abs`, `Floor`, `Max`, `If` and their relatives change their form, those that stand furthest inside first, and then goes from one to the next. In an integral around another one the letter lies between known limits, and
what is found for the inner one has to hold all the way: it is held against numbers at some places (`holds_within`). If it does not, as for `Abs(x*y)` with an `x` from -1 to 1, the outer integral is cut where the inner one can change (`cuts_of`).

**Sums** with letters as limits come from William Gosper's algorithm (`gosper.blood`), which finds a function whose differences are the terms, or says that there is none of its kind, and from the powers of the index. Those without an end
(`endless.blood`) are told by the quotient of two terms that follow each other: `u/(k+1)` belongs to the exponential function, whatever the sum looks like. Quotients of polynomials go factor by factor, as polygamma functions, or as the cotangent that has
its poles at the whole numbers. The last index is the one that the steps reach (`steps_between`), and where that is not the same as the limit for
every whole number in the place of a letter, it has a `Floor`. `If(PrimeQ(k), k, 0)` is 0 for a letter `k`. So every formula is tried with small numbers, where the index has a value while the terms are worked out (`holds_for_numbers`), and one without an end is held against its first terms (`comes_near_end`).

**Products** of quotients of polynomials go factor by factor (`products.blood`): where one is another one some steps later, only a few are left at both ends, and the others are rising factorials, or gamma functions if there is no end. Two of these that add up to a whole number are
a sine, so `1+1/k^2` gives `Sinh(Pi)/Pi`.

What has no formula has a number (`numbers.blood`): `N(Integrate(x^x,{x,0,1}))`, by places that crowd towards the ends. There the places next to an end are reckoned exactly, and what they still add says whether something is left out: `1/x` from 0 to 1 has no value, however
well the numbers seem to settle. The rest of a sum without an end is an integral, and how far that is off is known from the integral of the size of the sixth derivative. If that is too much, as for a peak that comes later, more terms are added one by one.

## Rules for the code

- One namespace, `symbloo`. A file begins with what it is for. If it is a translation, the next line says of what, by whom and under which licence, and `NOTICE.md` has the rest.
- Exact numbers stay exact. A double is used only where somebody typed a decimal or asked for one, as a first guess that is then worked out further, and to find out quickly that something is *not* zero.
- What can have a great many digits has a limit: no number gets longer than a million binary digits.
- What the caller has to see to is a `requires`. What can be wrong with something from outside is a `fails`. What can take very long takes `Limits` and fails with `GivenUp`; it never just runs on.
- Every way to a result that could be wrong is proven or checked before it is given out: a common divisor by dividing, a factorisation by multiplying.
- Short and plain. No second way to do the same, nothing kept for later.

## Rules for the tests

- Every part is held against programs that have been in use for years: Python, SymPy, mpmath, JAS, Symja. A script in `tools` writes their results into a `reference.txt` beside the tests, from fixed random numbers, so that everybody can write it anew.
- Then the laws that need no other program, on random cases: what is written reads back the same, `a/b*b` is `a`, a common divisor divides both.
- A deliberate fault in the code has to be noticed by a test.

## The order of work

1. `number`, `poly`, `digits`, `term`: the foundation, and `eval` on top of it, with sums, products and powers.
2. The elementary functions, exactly and with many digits; `Expand`, `Together`, `Factor`, `Simplify`; number theory; the search for a zero.
3. A matrix of such expressions, solved step by step. That is the first release.
4. Lists, matrices and equations; derivatives, limits, integrals and sums.
