# Symbloo

Exact algebra for the language [Blood](https://blood-lang.org), in the manner of [Symja](https://github.com/axkr/symja_android_library): with fractions, letters, roots and functions, and without rounding. `1/3+1/6` is
`1/2`, `Cancel((a^2-b^2)/(a-b))` is `a+b`, `Sqrt(8)` is `2*Sqrt(2)`, and `Sin(Pi/6)` is `1/2`.

What is there:

| Part | |
| --- | --- |
| Whole numbers of any size, and fractions | `symbloo/number` |
| Polynomials with several letters, their common divisors, their irreducible factors and their quotients | `symbloo/poly` |
| Numbers with many digits, also complex ones, and their functions | `symbloo/digits` |
| Expressions: reading, writing and ordering them | `symbloo/term` |
| Expressions: working them out, with definitions, patterns and rules; sums, products and powers of numbers, letters, roots, `I`, `Pi` and `E` | `symbloo/eval` |
| Sines, exponentials, logarithms and their relatives in expressions; the parts of complex numbers, rounding, comparing; the value of an expression, as a decimal or with as many digits as wanted; decimals that know how many of their digits are right | `symbloo/functions` |
| `Expand`, `Together`, `Cancel`, `Factor`, `Apart`, `Collect`, `Coefficient`, `PolynomialGCD`, `Resultant`, `InterpolatingPolynomial`, `PowerExpand`, `Simplify` and their relatives | `symbloo/forms` |
| Number theory, also for the numbers `n+m*I`; counting, digits, continued fractions; `Gamma`, `Beta`, `Zeta`, `Erf`, Bessel functions, elliptic integrals and their relatives; polynomials with names | `symbloo/integers` |
| The search for a zero that does not look like one; a matrix of expressions, solved step by step as Gauss and Jordan do it | `symbloo/steps` |
| Lists, tables and loops; matrices of numbers and letters; equations, systems of them, and inequalities with one unknown | `symbloo/lists` |
| Associations such as `<\|a->1,b->2\|>`, sparse arrays, and what is found, chosen, grouped and padded in lists | `symbloo/structures` |
| Derivatives, integrals, limits, series, sums and products | `symbloo/calculus` |
| Talking with the kernel: texts of expressions, messages, options, definitions of all kinds, contexts, limits of time and memory, and functions about functions | `symbloo/talk` |
| Texts: their pieces, patterns and regular expressions, alphabets, distances, bytes, hashes, templates, JSON and CSV, addresses | `symbloo/texts` |
| Logic: its normal forms, functions of truth values, whether something can be true; quantifiers over real and whole numbers, and the cells in which conditions on polynomials hold | `symbloo/logic` |
| What is assumed: `Refine`, `Assuming`, `Element`; functions in pieces, as `Piecewise`, `Ramp` and `UnitBox`; `FunctionExpand`; where functions are defined, where they jump, rise or repeat themselves, and which values they have | `symbloo/assume` |
| Decimals with as many right digits as they have, or as are wanted, in matrices, equations, integrals and sums; the digits of numbers, and the forms in which these are shown; what is too large for a double | `symbloo/decimals` |
| Matrices as products of simpler ones, their singular values, functions of them, questions about them; tensors; filters for lists and matrices; maps of space and coordinates | `symbloo/matrices` |

The first aim, a matrix whose entries are such expressions, solved step by step without missing a hidden zero, is reached. The next one is all that Symja can do, and that is a long way: see how far it is under [How it is proven](#how-it-is-proven). Names can still change until version 1.

## Use

It needs Blood 0.0.25 and nothing else, neither files nor the network. A package takes it from here with this line among its `deps`:

    Dep { name: "symbloo", source: .Git { url: "https://github.com/senegrom/symbloo", tag: "v0.2.0", path: "symbloo" } }

`blood check` and `blood test` work in the top folder of this repository.

An expression is read, worked out and written by a `Kernel`, which also keeps the definitions:

    let k = symbloo.Kernel.new()
    for line in ["f(x_) := x^2", "f(1/3) + Sqrt(8)", "x + y /. x -> 3"] {
        std.sys.Stdio.write_out("${k.write(k.evaluate(k.read(line)?)?)}\n")?    // Null, then 1/9+2*Sqrt(2), then 3+y
    }

`Together(1/(x-1)-1/(x+1))` is `2/((-1+x)*(1+x))`, `Factor(x^4-1)` is `(-1+x)*(1+x)*(1+x^2)`, and `Simplify(Sin(x)^2+2+Cos(x)^2)` is 3. `Simplify(Sqrt(x^2-2*x+1), 0<x<1)` is `1-x`. A program can also go to and fro between expressions and quotients of polynomials:

    let t = k.read("x/Sqrt(2)+1/(x-Sqrt(2))")?
    if k.letters_of([t])? is .Some(ls) && k.to_ratio(t, ls)? is .Some(q) { let u = k.from_ratio(q, ls)? }    // the letters are x and Sqrt(2)

### A matrix, step by step

A matrix [A | B] is solved step by step, with a table for each step, and what is zero is shown as 0 even if it does not look like it:

    let (k, sheet) = (symbloo.Kernel.new(), symbloo.StepSheet.new())
    let rows: Vec<Vec<symbloo.Term>> = []
    // (Sqrt(2)+Sqrt(3))^2 is 5+2*Sqrt(6), so in A the second row is a multiple of the first one.
    for line in ["Sqrt(2)+Sqrt(3);x;1;0", "5+2*Sqrt(6);x*Sqrt(5+2*Sqrt(6));0;1"] {
        let row: Vec<symbloo.Term> = []
        for entry in std.text.split(line, ";") { row.push(sheet.read(mut k, entry)?) }
        rows.push(row)
    }
    // The last of the two tables: 1  -Sqrt(2)*x+Sqrt(3)*x  -Sqrt(2)+Sqrt(3)  0, and 0  0  -Sqrt(2)-Sqrt(3)  1
    for table in sheet.steps(mut k, rows, 2).tables { for row in table { for t in row { std.sys.Stdio.write_out("${k.write_entry(t)}  ")? } } }

The sheet goes on from any of these tables, also after one of the entries was changed. With `k.set_limits(symbloo.Limits.of_ms(500))` before that it gives the tables that it has after half a second, and says why there are no more.

    k.is_zero(k.read("Sqrt(5+2*Sqrt(6))-Sqrt(2)-Sqrt(3)")?)?    // Yes: that is proven
    k.is_zero(k.read("Sqrt(10^40+1)-10^20")?)?    // No: it is 5*10^-21

### Lists, matrices, equations

| Typed | Written |
| --- | --- |
| `Table(i^2,{i,4})`, `{a,b,c,d}[[2;;3]]`, `Partition({a,b,c,d},2)`, `Map(f,{a,b})`, `Total({a,b,1,2})` | `{1,4,9,16}`, `{b,c}`, `{{a,b},{c,d}}`, `{f(a),f(b)}`, `3+a+b`, and more than a hundred others: sets, sorting, searching, threading, folding, loops |
| `Inverse({{x,1},{1,x}})`, `Det({{a,b},{c,d}})`, `NullSpace({{1,2,3},{4,5,6},{7,8,9}})` | `{{x/(-1+x^2),-1/(-1+x^2)},{-1/(-1+x^2),x/(-1+x^2)}}`, `-b*c+a*d`, `{{1,-2,1}}` |
| `Eigenvalues({{1,2},{3,4}})`, `Eigenvectors({{2,1},{1,2}})`, `LinearSolve({{1,2},{3,4}},{a,b})` | `{1/2*(5+Sqrt(33)),1/2*(5-Sqrt(33))}`, `{{1,1},{-1,1}}`, `{-2*a+b,1/2*(3*a-b)}` |
| `Solve(a*x^2+b*x+c==0,x)`, `Solve({x^2+y^2==25,x+y==7},{x,y})` | `{{x->(-b-Sqrt(b^2-4*a*c))/(2*a)},{x->(-b+Sqrt(b^2-4*a*c))/(2*a)}}`, `{{x->3,y->4},{x->4,y->3}}` |
| `Solve(2*Log(x)-Log(x+2)==0,x)`, `Solve(Sin(x)==1/2&&0<x<2*Pi,x)`, `Solve(x^2==a,x,Reals)` | `{{x->2}}`, `{{x->Pi/6},{x->5/6*Pi}}`, `{{x->ConditionalExpression(-Sqrt(a),a>=0)},{x->ConditionalExpression(Sqrt(a),a>=0)}}` |
| `Solve(Sin(3*x)/Sin(x)==0&&0<x<4,x)`, `Solve({Sin(x)==0,Cos(x/2)==0},x)`, `Solve(Abs(x-1)+Abs(x+1)==3,x,Reals)` | `{{x->Pi/3},{x->2/3*Pi}}`, `{{x->ConditionalExpression(Pi+2*Pi*C(1),C(1)∈Integers)}}`, `{{x->-3/2},{x->3/2}}` |
| `NSolve(x^5-x-1==0,x)`, `FindRoot(Cos(x)==x,{x,0})` | five numbers, `{x->0.739085}` |
| `Reduce(a*x==b,x)`, `Reduce(x^2==a,x,Reals)`, `Reduce(x^2>1,x)`, `Reduce(Abs(x-2)+Abs(x)<4,x)`, `Eliminate({p==r^2,s==r^3},r)` | `(a==0&&b==0)\|\|(x==b/a&&a!=0)`, `(x==-Sqrt(a)&&a>=0)\|\|(x==Sqrt(a)&&a>=0)`, `x<-1\|\|x>1`, `x>-1&&x<3`, `p^3-s^2==0` |

Nothing is divided by something that is zero without looking like it, and every solution is put into its equations before it is told. In what has a period `C(1)`, `C(2)` and so on stand for any whole numbers. `Solve` leaves out the cases in which a letter has one special
value, as Symja does it, and `Reduce` tells them. Where there is
no formula for the zeros of a polynomial `Solve` leaves the call as it was typed; `NSolve` has the numbers, and conditions on real numbers name such a place as `Root(..)`, see [Logic](#logic-quantifiers-and-conditions-on-real-numbers).

### Associations, sparse arrays, and what is found in lists

| Typed | Written |
| --- | --- |
| `<\|a->1,b->2\|>[b]`, `<\|a->1,b->2\|>[c]`, `s=<\|a->1\|>;s[b]=2;s` | `2`, `Missing(KeyAbsent,c)`, `<\|a->1,b->2\|>` |
| `Map(f,<\|a->1,b->2\|>)`, `Sort(<\|a->2,b->1\|>)`, `<\|a->1,b->2\|>^2` | `<\|a->f(1),b->f(2)\|>`, `<\|b->1,a->2\|>`, `<\|a->1,b->4\|>`: what takes a list takes an association as well, and the keys stay with their values |
| `Counts({a,b,a})`, `GroupBy({1,2,3,4},EvenQ,Total)`, `Merge({<\|a->1\|>,<\|a->2,b->3\|>},Total)` | `<\|a->2,b->1\|>`, `<\|False->4,True->6\|>`, `<\|a->3,b->3\|>` |
| `JoinAcross({<\|a->1,b->2\|>},{<\|a->1,c->3\|>},Key(a))`, `Query(Total,"a")[{<\|"a"->1\|>,<\|"a"->3\|>}]` | `{<\|a->1,b->2,c->3\|>}`, `4` |
| `Normal(SparseArray({{i_,i_}->2,{1,_}->x},{3,3}))`, `Det(SparseArray({{i_,i_}->2},{3,3}))`, `SparseArray({{i_,i_}->2},{3,3}).{1,2,3}` | `{{2,x,x},{0,2,0},{0,0,2}}`, `8`, `{2,4,6}` |
| `SparseArray({{1,10^6}->7,{10^6,1}->2},{10^6,10^6})` | a matrix with a million rows and columns, of which only two entries take room, and with which one can reckon |
| `SequenceCases({a,b,1,a,2},{a,_Integer})`, `SequencePosition({1,2,1,2},{1,2})`, `SequenceReplace({a,b,a,b},{a,b}->c)` | `{{a,2}}`, `{{1,2},{3,4}}`, `{c,c}` |
| `GatherBy({1,2,3,4},EvenQ)`, `TakeLargestBy({-7,3,5},Abs,2)`, `Nearest({1,5,9},6)`, `ArrayPad({1,2},1,"Periodic")` | `{{1,3},{2,4}}`, `{-7,5}`, `{5}`, `{2,1,2,1}` |
| `Groupings({a,b,c},f->2)`, `Subsequences({a,b,c},{2})`, `SubsetCases({1,2,3,4},{x_,y_}/;x+y==5)` | `{f(f(a,b),c),f(a,f(b,c))}`, `{{a,b},{b,c}}`, `{{1,4},{2,3}}` |

An association that grows key by key, and a list that grows with `AppendTo`, take as many steps as they have parts, and not their square. To change a part that is there takes as many as there are parts.

### More about matrices, and tensors

| Typed | Written |
| --- | --- |
| `QRDecomposition({{3,1},{4,2}})`, `CholeskyDecomposition({{4,2},{2,5}})` | `{{{3/5,4/5},{-4/5,3/5}},{{5,11/5},{0,2/5}}}`, `{{2,1},{0,2}}` |
| `SingularValueList({{3,0},{4,5}})`, `PseudoInverse({{1,2},{2,4},{3,6}})`, `LeastSquares({{1,1},{1,2},{1,3}},{1,2,2})` | `{3*Sqrt(5),Sqrt(5)}`, `{{1/70,1/35,3/70},{1/35,2/35,3/35}}`, `{2/3,1/2}` |
| `JordanDecomposition({{3,1},{-1,1}})`, `MatrixMinimalPolynomial({{2,0,0},{0,2,0},{0,0,3}},x)` | `{{{-1,-1},{1,0}},{{2,1},{0,2}}}`, `6-5*x+x^2` |
| `MatrixExp({{0,1},{-1,0}}*t)`, `MatrixPower({{1,1},{0,1}},n)`, `MatrixLog({{1,a},{0,1}})` | `{{Cos(t),Sin(t)},{-Sin(t),Cos(t)}}`, `{{1,n},{0,1}}`, `{{0,a},{0,0}}` |
| `MatrixExp({{1.0,2.0},{3.0,4.0}})` | `{{51.96896,74.73656},{112.1048,164.0738}}`, where all sixteen digits behind it are right |
| `PositiveDefiniteMatrixQ({{2,-1},{-1,2}})`, `OrthogonalMatrixQ({{3/5,4/5},{-4/5,3/5}})`, `Permanent({{a,b},{c,d}})` | `True`, `True`, `b*c+a*d` |
| `KroneckerProduct({{1,2}},{{a,b},{c,d}})`, `HankelMatrix(3)`, `Symmetrize({{a,b},{c,d}})` | `{{a,b,2*a,2*b},{c,d,2*c,2*d}}`, `{{1,2,3},{2,3,0},{3,0,0}}`, `{{a,1/2*(b+c)},{1/2*(b+c),d}}` |
| `TensorContract({{{1,2},{3,4}},{{5,6},{7,8}}},{{1,2}})`, `TensorSymmetry({{0,1},{-1,0}})`, `HodgeDual({a,b,c})` | `{8,10}`, `Antisymmetric({1,2})`, `{{0,c,-b},{-c,0,a},{b,-a,0}}` |
| `TensorDimensions(MatrixSymbol(a,{m,n}).MatrixSymbol(b,{n,k}))`, `v=VectorSymbol(v,n);D(v.MatrixSymbol(s,{n,n}).v,v)` | `{m,k}`, `MatrixSymbol(s,{n,n}).VectorSymbol(v,n)+VectorSymbol(v,n).MatrixSymbol(s,{n,n})`, for arrays of which only the sizes are known |
| `NullSpace({{1.0,2.0},{2.0,4.0001}},Tolerance->0.001)`, `Det({{1,2},{3,4}},Modulus->5)` | `{{-2.00005,1.0}}`, `3` |
| `ListConvolve({x,y},{a,b,c})`, `MeanFilter({1,2,9,4},1)`, `GaussianFilter({0,0,1,0,0},1)` | `{b*x+a*y,c*x+b*y}`, `{3/2,4,5,13/2}`, `{0.0,0.0993805,0.801239,0.0993805,0.0}` |
| `RotationMatrix(t,{0,0,1})`, `RotationTransform(Pi/2,{1,1})[{2,1}]`, `ToPolarCoordinates({1,1})` | `{{Cos(t),-Sin(t),0},{Sin(t),Cos(t),0},{0,0,1}}`, `{1,2}`, `{Sqrt(2),Pi/4}` |

An exact matrix has exact parts, or the call stays as it was typed if there is no short formula for its eigenvalues. Decimals are worked out with forty digits more than are wanted, so a matrix that is nearly singular loses none on the way.

### Derivatives, integrals, limits, sums

| Typed | Written |
| --- | --- |
| `D(x^2*Sin(x),x)`, `D(f(x*y),x,y)`, `D(x^y,{x,2})`, `f''(x)`, `Grad(x^2*y,{x,y})`, `D(Sin(2*x),{x,n})` | `2*x*Sin(x)+x^2*Cos(x)` and so on, for all functions that the library knows and for unknown ones |
| `Integrate(x^2*E^x,x)` | `2*E^x-2*E^x*x+E^x*x^2` |
| `Integrate(1/(1+x^3),x)`, `Integrate(Sqrt(1-x^2),x)`, `Integrate(Sin(x)^4,x)` | quotients of polynomials, roots of linear and quadratic expressions, sines, exponentials, logarithms, and what a substitution or parts make of these |
| `Integrate(1/(2+Cos(x)),{x,0,2*Pi})`, `Integrate(E^(-x^2),{x,-Infinity,Infinity})` | `(2*Pi)/Sqrt(3)`, `Sqrt(Pi)` |
| `Integrate(Sqrt(1-x^2-y^2),{x,-1,1},{y,-Sqrt(1-x^2),Sqrt(1-x^2)})`, `Integrate(Abs(x-y),{x,0,1},{y,0,1})` | `2/3*Pi`, `1/3` |
| `Integrate(Floor(x^2),{x,0,2})`, `Integrate(Max(x^2,x),x)` | `5-Sqrt(2)-Sqrt(3)`, `Piecewise({{x^3/3,x<=0},{x^2/2,0<x<=1}},1/6+x^3/3)` |
| `Integrate(x^3/(E^x-1),{x,0,Infinity})`, `Integrate(Cos(3*x)/(x^2+1),{x,-Infinity,Infinity})` | `Pi^4/15`, `Pi/E^3`, from a short table of areas |
| `Integrate(Cos(k*x)/(x^2+1),{x,-Infinity,Infinity},Assumptions->k!=0)`, `Integrate(1/z,{z,1,I})` | `Pi/E^Abs(k)`, `I*1/2*Pi` |
| `Integrate(1/x,{x,-1,1})` | stays as it is, for there is no value at 0 |
| `Limit((1+1/n)^n,n->Infinity)`, `Limit(Abs(x)/x,x->0,Direction->1)`, `Limit(x*y/(x^2+y^2),{x,y}->{0,0})` | `E`, `-1`, `Indeterminate` |
| `Series(Tan(x),{x,0,5})`, `Taylor(Tan(x),{x,0,5})` | `x+x^3/3+2/15*x^5+O(x)^6`, and the same without the rest |
| `Series(LogGamma(x),{x,Infinity,2})` | `(-1+Log(x))*x+Log(2*Pi)/2-Log(x)/2+1/(12*x)+O(1/x)^3` |
| `Sum(k*2^k,{k,1,n})`, `Sum(1/k^2,{k,1,Infinity})`, `Product(1+1/k,{k,1,n})` | `2*(1-2^n+2^n*n)`, `Pi^2/6`, `1+n` |
| `Sum(1/(k^2+1),{k,1,Infinity})`, `Sum(1/Binomial(2*k,k),{k,0,Infinity})`, `Sum(Sin(k)/k,{k,1,Infinity})` | `-1/2+1/2*Pi*Coth(Pi)`, `4/3+2/9*Pi/Sqrt(3)`, `-1/2+Pi/2` |
| `Product(1+1/k^2,{k,1,Infinity})`, `Product((k^3-1)/(k^3+1),{k,2,Infinity})`, `Product(Cos(x/2^k),{k,1,Infinity})` | `Sinh(Pi)/Pi`, `2/3`, `Sin(x)/x` |
| `NIntegrate(x^x,{x,0,1})`, `N(Integrate(x^x,{x,0,1}))`, `NIntegrate(x*y,{x,0,1},{y,0,x})` | `0.783431`, the same, `0.125` |

Every integral is differentiated and compared before it is given out, and with limits it has to be shown that there is a value everywhere between them. A formula for a sum is held against the sum for small numbers or against its first terms, and a limit or
a series against the values of the function nearby, a series on both sides of its place. `NIntegrate` and `NSum` only give a number if they know how much they have left out. What is not found stays as it was typed.

With letters in the limits or beside them, as in `Integrate(E^(-a*x),{x,0,Infinity})`, an integral is that for numbers above 0, here `1/a`, if it is the same for all of these that have a value. `Assumptions->a>b>0` says more, and what does not fit to numbers
above 0 stays. If a letter may be below 0 by what is assumed, as by `a!=0` or `Element(a,Reals)`, the result is right for that as well. Where something jumps or
has a corner at a place with a letter, as in `Integrate(Abs(x-b),{x,0,3*b})`, the integral only has a value if that is the same above and below 0. So this one needs `Assumptions->b>0`. In the limits of a sum
letters are whole numbers, so `Sum(k,{k,1,n/2})` is `1/2*Floor(n/2)*(1+Floor(n/2))`. There are no elliptic integrals, and no sums over the roots of a polynomial that has no simpler factors.

### Talking with the kernel

| Typed | Written |
| --- | --- |
| `InputForm({1/3+x/2-0.1,"a b"})`, `ToString(a+b<c,OutputForm)`, `ToExpression("1+2",InputForm,Hold)`, `FullForm(a-b)` | ``{0.2333333333333333` + x/2,"a b"}``, `a + b < c`, `Hold(1+2)`, `Plus(a, Times(-1, b))` |
| `Check(1/0,failed)`, `Quiet(1/0,Power::infy)`, `f::a="no `1`"` and then `Message(f::a,x)` | `failed`, `ComplexInfinity`, `f: no x` |
| `TimeConstrained(While(True),0.1,late)`, `MemoryConstrained(Range(10^6),10^4)`, `CheckAbort(Abort(),7)` | `late`, `$Aborted`, `7` |
| `f/:g(f(x_)):=x+1`, `f(a) ^= 2`, `N(c)=2.5`, `DownValues(f)`, `Definition(f)`, `Protect(f)`, `Unique(x)` | definitions for a name inside of other calls, for its decimal, and what there is for it |
| `Options(f)={a->1}`, then `f(x_,OptionsPattern()):=x^OptionValue(a)` and `f(y,a->3)` | `y^3` |
| ``Begin("a`")``, ``a`b`x``, ``Names("a`*")`` | names with a context |
| `Reap(Sow(1);Sow(2,t))`, `Trace(1+2*3)`, `Operate(p,f(a)[b])`, `Curry(f)[x][y]`, `Inactivate(2+2)` | `{2,{{1},{2}}}`, `{{2*3,6},1+6,7}`, `p(f(a))[b]`, `f(y,x)`, `Inactive(Plus)[2,2]` |
| `{1,2,3}/.{x__,PatternSequence(y_,z_)}:>{x,z}`, `ReplaceList({1,2,3},{___,x_,___}:>x)`, `ReplaceAt({a,a},a->b,2)` | `{1,3}`, `{1,2,3}`, `{a,b}` |

What goes wrong is said by a message, which begins with its name, as in `Power::infy: Infinite expression 1/0 encountered.`; `k.take_messages()` has them, and `k.take_printed()` what `Print` and its relatives have printed.

### What is assumed, and functions in pieces

| Typed | Written |
| --- | --- |
| `Refine(Sqrt(x^2*y),x<0&&y>0)`, `Refine(Floor(x/2),0<x<1)`, `Refine(x*y>1,x>1&&y>1)` | `-x*Sqrt(y)`, `0`, `True` |
| `Refine(Cos(x+n*Pi),Element(n,Integers))`, `Refine(Mod(n^2,2),Element((n-1)/2,Integers))` | `(-1)^n*Cos(x)`, `1` |
| `Assuming(a>0,Solve(x^2==a,x,Reals))`, `Simplify(Abs(x-y)+x,x<y)` | `{{x->-Sqrt(a)},{x->Sqrt(a)}}`, `y` |
| `Element(Sqrt(2)+Pi,Algebraics)`, `Element(x+1/2,Integers)`, `Refine(Element(x+1/2,Integers),Element(x,Integers))` | `False`, `1/2+x∈Integers`, `False` |
| `PiecewiseExpand(Max(x,1-x)+UnitStep(x-2))` | `Piecewise({{1-x,x<=1/2},{1+x,x>=2}},x)` |
| `D(Piecewise({{x^2,x<0},{x^3,x>0}}),x)`, `D(Piecewise({{x^2,x<0}},x),x)` | `Piecewise({{2*x,x<0},{0,x==0}},3*x^2)`, `Piecewise({{2*x,x<0},{1,x>0}},Indeterminate)` |
| `Integrate(x*UnitStep(x-a),{x,0,1})`, `Integrate(Boole(a<=x<=3),{x,-Infinity,Infinity})` | `1/2*(1-a^2)*UnitStep(1-a)+1/2*a^2*UnitStep(-a)`, `Piecewise({{3-a,a<3}},0)`, both for every real `a` |
| `FunctionExpand(Gamma(x+2)/Gamma(x))`, `FunctionExpand(Cos(Pi/24))`, `FunctionExpand(BesselJ(3/2,x))` | `x*(1+x)`, `Sqrt(2+(1+Sqrt(3))/Sqrt(2))/2`, `(Sqrt(2/Pi)*(-x*Cos(x)+Sin(x)))/x^(3/2)` |
| `FunctionDomain(Sqrt(x-1)/(x-3),x)`, `FunctionDomain(x^x,x)` | `1<=x<3\|\|x>3`, `(x∈Integers&&x<=-1)\|\|x>0` |
| `FunctionRange(x/(x^2+1),x,y)`, `FunctionRange(E^Sin(x),x,y)`, `FunctionPeriod(Sin(2*x)+Cos(3*x),x)` | `-1/2<=y<=1/2`, `1/E<=y<=E`, `2*Pi` |
| `FunctionContinuous({Floor(x),0<x<1},x)`, `FunctionMonotonicity({x^2,x>0},x)`, `FunctionDiscontinuities(Tan(x),x)` | `True`, `1`, `Cos(x)==0` |

What is assumed by `Assuming` or by the option `Assumptions` counts in `Simplify`, `PowerExpand`, `Integrate`, `Limit`, `Series`, `Sum`, `Solve` and wherever else something is asked. Nothing is said that does not follow:
what nobody can decide here stays as it was typed, and from assumptions that contradict each other nothing follows at all. Letters that are compared, as in `x^2+y<1`, count as real.

### Whole numbers, and functions with names of their own

| Typed | Written |
| --- | --- |
| `FactorInteger(2^64+1)`, `FactorInteger(5+12*I)`, `DivisorSigma(2,60)` | `{{274177,1},{67280421310721,1}}`, `{{3+I*2,2}}`, `5460` |
| `PowerMod(2,1/2,10^20+39)`, `ChineseRemainder({2,3},{5,7})`, `PrimePi(10^9)` | `10836537005096534152`, `17`, `50847534` |
| `ContinuedFraction(3/(2-Sqrt(5)))`, `FromContinuedFraction({1,2,{3}})` | `{-12,{-1,-2,-2,-2,-1,-12}}`, `1/6*(5+Sqrt(13))` |
| `Binomial(n,3)`, `HarmonicNumber(n,-3)`, `Tuples({a,b},2)` | `1/6*(-2+n)*(-1+n)*n`, `n^2/4+n^3/2+n^4/4`, `{{a,a},{a,b},{b,a},{b,b}}` |
| `Gamma(5/2)`, `Gamma(x)*Gamma(1-x)`, `Zeta(6)`, `PolyGamma(3,3)` | `3/4*Sqrt(Pi)`, `Pi*Csc(Pi*x)`, `Pi^6/945`, `-51/8+Pi^4/15` |
| `BesselJ(3/2,x)`, `EllipticE(2*Pi,m)`, `LegendreP(3,x)` | `(Sqrt(2/Pi)*(-x*Cos(x)+Sin(x)))/x^(3/2)`, `4*EllipticE(m)`, `-3/2*x+5/2*x^3` |
| `N(Gamma(1/3+I))`, `BesselJ(2.5,1.0*10^10)`, `Beta(-1.5,2.5,0.5)` | `0.174709-I*0.494869`, `3.88974*10^-6`, `I*0.773789` |

### Texts

| Typed | Written |
| --- | --- |
| `StringTake("abcdef",{2,4})`, `StringJoin("a",{"b","c"})`, `StringPadLeft("7",3,"0")`, `StringRiffle({1,2,3},"-")` | `bcd`, `abc`, `007`, `1-2-3` |
| `StringCases("a1 b22 c",LetterCharacter~~DigitCharacter..)`, `StringReplace("2+3",x_~~"+"~~y_:>y<>"+"<>x)` | `{a1,b22}`, `3+2` |
| `StringCases("x=1, y=2",RegularExpression("(\\w)=(\\d)"):>"$2$1")`, `StringSplit("a--b-c","-"..)` | `{1x,2y}`, `{a,b,c}` |
| `StringMatchQ("abab",x__~~x__)`, `StringPosition("banana","ana")`, `StringCount("Abba","a",IgnoreCase->True)` | `True`, `{{2,4},{4,6}}`, `2` |
| `EditDistance("kitten","sitting")`, `LongestCommonSubsequence("AAGCT","CAGCG")`, `SequenceAlignment("abcd","abd")` | `3`, `AGC`, `{ab,{c,},d}` |
| `Alphabet("Greek")`, `AlphabeticSort({"Zoe","Émile","eva"})`, `RomanNumeral(2027)`, `IntegerString(255,16)` | the letters from `α` to `ω`, `{Émile,eva,Zoe}`, `MMXXVII`, `ff` |
| `Hash("abc","SHA256","HexString")`, `BaseEncode(StringToByteArray("abc"))`, `Uncompress(Compress(x^2+1))` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`, `YWJj`, `1+x^2` |
| ``TemplateApply("`1` is <* 2*#1 *>/2",{3})``, `ExportString({1,"a",{"b"->True}},"JSON")`, `ImportString("1,2\n3,x","CSV")` | `3 is 6/2`, `[1,"a",{"b":true}]`, `{{1,2},{3,x}}` |
| `ReadList(StringToStream("1 2 3"),Number)`, `URLParse("http://example.com/a/b?x=1","Path")`, `FileNameTake("/a/b.txt")` | `{1,2,3}`, `{,a,b}`, `b.txt` |

Texts stand here without their quotation marks. No pattern needs exponential time, whatever it looks like, unless it asks for something that it has found before. A text has as many characters as Unicode counts, so one outside of the first 65,536 is one and not two as in Java.

Symja 3.2.0 gives the same for 7 of 8 inputs. Where it does not its newest version counts, of whose own tests more than a thousand are held against this library as well (`newest.txt`).

### Logic, quantifiers, and conditions on real numbers

| Typed | Written |
| --- | --- |
| `Xor(a,b,True)`, `Implies(a,b)`, `AllTrue({2,x},#>1&)`, `SubsetQ({a,b,c},{c,a})` | `!(a⊻b)`, `a⇒b`, `x>1`, `True` |
| `BooleanConvert(Xor(x,y),"CNF")`, `BooleanConvert(Implies(q,p),"IF")`, `BooleanMinimize(a&&b\|\|!a&&b)` | `(!x\|\|!y)&&(x\|\|y)`, `If(q,If(p,True,False),True)`, `b` |
| `SatisfiableQ(a&&!(b\|\|!c))`, `SatisfiabilityInstances(Xor(a,b),{a,b},All)`, `SatisfiabilityCount(a\|\|b,{a,b,c})` | `True`, `{{True,False},{False,True}}`, `6` |
| `BooleanFunction(30,{x,y,z})`, `BooleanTable(p\|\|q,{p,q})` | `(x&&!y&&!z)\|\|(!x&&y)\|\|(!x&&z)`, `{True,True,True,False}` |
| `Resolve(ForAll({x,y},x^2*y^2*(x^2+y^2-3)+1>=0),Reals)` | `True`, in a thousandth of a second |
| `Resolve(ForAll(ep,ep>0,Exists(dl,dl>0,ForAll(x,Abs(x-3)<dl,Abs(x^2-9)<ep))),Reals)` | `True`: the limit of `x^2` at 3 is 9 |
| `Resolve(ForAll(x,x^2+b*x+c>0),Reals)`, `Reduce(Exists({x,y},x^2+y^2<a&&x+y>1),a,Reals)` | `b^2<4*c`, `a>1/2` |
| `CylindricalDecomposition(x^2+y^2<4&&x>0,{x,y})` | `0<x<2&&-Sqrt(4-x^2)<y<Sqrt(4-x^2)` |
| `Reduce(x*y>1&&y<x,{x,y},Reals)` | `(x<=-1&&y<x)\|\|(-1<x<0&&y<1/x)\|\|(x>1&&1/x<y<x)` |

Logic with some hundred letters is decided by a search that learns from its dead ends, and anything else is asked of a decision diagram. `BooleanMinimize` gives the fewest alternatives there are, or demands with `"CNF"`; only if there are too many to choose from it takes some of which none can be left out. A function of truth values is an expression that can be read again: `BooleanFunction(6,2)` is
`BooleanFunction("BDD"->{-2,0,2,-2,1,1,-1})`.

Whether something holds for one real number or for all of them is decided for all conditions on polynomials, their quotients and their sizes, also with roots of numbers in them, and nothing in it is rounded. With three or four letters that takes far less than a second in most cases, with more of them, or with high powers, it can take very long, and is given up then. Other
letters are told when it holds. A place that has no formula stands there as `Root(1+u*#1+#1^5&,1,0)`, the first real zero of that polynomial. Over the whole numbers the same is done for
conditions without products of letters, also with `Mod`: `Resolve(Exists(y,x==2*y+1),Integers)` is `Mod(x,2)==1`. Over the complex numbers there is only little yet.

### Values and numbers

A decimal has as many digits as it is asked for, and knows how many of them are right: `N(Sqrt(2), 30)` is `1.41421356237309504880168872421`, ``Precision(Cos(1.5`20))`` is 18.67465, and of ``2.5`20-2.4007`3`` not even two digits are left.

| Typed | Written |
| --- | --- |
| ``Det({{1.5`20,2},{3,1/3}})``, `Precision(Det(N(HilbertMatrix(6),20)))`, ``Solve(x^2+1.5`20*x-2==0,x)`` | `-5.5`, `12.95946`, `{{x->-2.3507810593582121716},{x->0.85078105935821217162}}` |
| ``Inverse({{1.0`10,2.0`10},{2.0`10,4.0`10}})`` | stays, and a message says why: this matrix can be singular, as far as its digits tell |
| `NIntegrate(x^x,{x,0,1},WorkingPrecision->30)`, `FindRoot(Cos(x)==x,{x,1},WorkingPrecision->30)` | `0.783430510712134407059264386527`, `{x->0.739085133215160641655312087674}` |
| `N(1000*Pi,{20,3})`, `Block({$MaxPrecision=5},N(Pi,30))` | `3141.59`, `3.1416` |
| `Exp(1000.0)`, `Exp(10.0^20)`, `Exp(-1000.0)` | `1.970071114017*10^434`, `Overflow()`, `0.0` |
| `RealDigits(1/7)`, `RealDigits(Pi,10,5)`, `MantissaExponent(0.015)` | `{{{1,4,2,8,5,7}},0}`, `{{3,1,4,1,5},1}`, `{0.15,-1}` |
| `ScientificForm(0.00012345,3)`, `NumberForm(123456.789,{9,3},DigitBlock->3)`, `BaseForm(255,16)` | `1.23×10^-4`, `123,456.789`, `Subscript("ff",16)` |

Beside a double only the digits of that count. The error that is told is as large as all numbers together can make it, to the first order, so a result can have more right digits than it says; where something jumps, as `Mod` does at the multiples of its second number, no error says so. `NIntegrate` and `NSum` with many digits
have no proof: they go on until two rounds agree.

Of an expression without letters 200 binary digits, all of them certain, also where nearly everything cancels; letters can be given values:

    if k.value_with(k.read("Sqrt(10^40+x)-10^20")?, 200, [(k.read("x")?, k.read("Pi")?)])? is .Some(z) { let text = z.middle().re.to_text(40) }    // 1.5707963267948966192..e-20

The parts below that are of use by themselves:

    let x = symbloo.Fraction.parse("1/3")?.add(symbloo.Fraction.small(1, 6))    // 1/2

    let (a, b) = (symbloo.Poly.letter(0, 2), symbloo.Poly.letter(1, 2))
    let q = symbloo.Ratio.of(a.mul(a)?.sub(b.mul(b)?), a.sub(b))?    // (a^2-b^2)/(a-b), so a+b above the line and 1 below it

    // The gamma function of 1/2+3*I with 170 binary digits
    let g = symbloo.Complex { re: symbloo.Real.small(1, -1), im: symbloo.Real.small(3) }.gamma(170)

## How it is proven

Every part is held against other programs that have been in use for years, on numbers and expressions of all kinds, and against laws that need no other program: a common divisor divides both, a fraction times its inverse is 1, and no value is farther off than is said
of it, whatever the numbers that it comes from are within their own bounds.

| Part | Held against | Lines | Written by |
| --- | --- | --- | --- |
| Whole numbers and fractions | Python | 2,568 | `tools/number_table.py` |
| Polynomials | SymPy 1.14 | 1,475 | `tools/poly_table.py` |
| Numbers with many digits | mpmath 1.3 | 3,391 | `tools/digits_table.py` |
| Reading, writing, order | Symja 3.2.0 | 11,814 | `tools/term_table.py` |
| Working out | Symja 3.2.0 | 10,123 | `tools/eval_table.py` |
| Sines, logarithms, the parts of complex numbers, rounding | Symja 3.2.0 | 10,350 | `tools/functions_table.py` |
| The value of an expression | mpmath 1.3 | 1,920 | `tools/values_table.py` |
| `Expand`, `Together`, `Factor`, `Simplify` and their relatives | Symja 3.2.0 | 5,417 | `tools/forms_table.py` |
| Number theory, counting, special functions, polynomials with names | Symja 3.2.0 | 7,698 | `tools/integers_table.py` |
| The same, in the newest Symja | its own tests | 2,137 | taken from there |
| The values of special functions, with 60 digits | mpmath 1.3 | 922 | `tools/special_table.py` |
| How far off these can be at most | the same with many more digits | 1,200 random places | `symbloo/integers/values_tests.blood` |
| Lists, matrices, equations | Symja 3.2.0 | 6,897 | `tools/lists_table.py` |
| Determinants, inverse matrices, ranks, systems of equations | SymPy 1.14 | 1,246 | `tools/lists_matrices.py` |
| The real solutions of an equation | the values at 40,000 places | 346 | `tools/lists_equations.py` |
| Associations, sparse arrays, runs and groups in lists | Symja 3.2.0, and what the tests of the newest one expect | 2,733 and 1,999 | `tools/structures_table.py` |
| Long associations that change | the dictionaries of Python | 1,931 | `tools/structures_model.py` |
| Whether something is zero | Symja 3.2.0 | 504 | `tools/steps_table.py` |
| The steps of matrices | mpmath 1.3, which reckons with numbers alone | 276 matrices | `tools/steps_table.py` |
| Derivatives, integrals, limits, series, sums and products | Symja 3.2.0 | 6,619 | `tools/calculus_table.py` |
| Matrices as products, functions and questions of matrices, tensors, correlation, maps | Symja 3.2.0 | 2,434 | `tools/matrices_table.py` |
| Singular values, functions and inverses of matrices, turns, with 35 digits | mpmath 1.3, SymPy 1.14 | 459 | `tools/matrices_values.py` |
| The values of slopes, areas, coefficients and infinite sums | mpmath 1.3 | 1,220 | `tools/calculus_table.py` |
| Texts and patterns in them | Symja 3.2.0, and what the tests of the newest one expect | 3,540 and 1,170 | `tools/texts_table.py` |
| Regular expressions, with what their groups have found | Python | 1,500 | `tools/texts_regular.py` |
| Logic, and functions of truth values | Symja 3.2.0, and what the newest Symja is known to answer | 2,694 | `tools/logic_table.py` |
| Quantifiers, and the cells of conditions on real numbers | the conditions themselves at many points and on all cuts, a second method, and for whole numbers by trying them | 450 | `symbloo/logic/logic_tests.blood` |
| Assumptions, functions in pieces, where functions are defined | Symja 3.2.0, and 1,038 answers of its newest version | 3,105 | `tools/assume_table.py` |
| Messages, definitions of all kinds, options, contexts, patterns for several arguments, and what ends early | Symja 3.2.0 | 6,413 | `tools/talk_table.py` |
| The same, and how an expression is typed | what the tests of the newest Symja expect | 4,437 | see `symbloo/talk/newest.txt` |
| The digits of numbers, and what kind of number something is | Symja 3.2.0 | 1,785 | `tools/decimals_table.py` |
| The same, and how numbers are shown | the tests of Symja's newest version | 992 | |
| `N` with 5 to 100 digits | mpmath 1.3 | 700 | `tools/decimals_table.py` |

Of those of Symja more than 9 of 10 are the same letter by letter, of those of whole numbers and special functions, of which more is known here, 6 of 7, and of those of `Expand` and its relatives, of lists, matrices and equations, and of calculus, where there is more than one good form, 3 to 4 of 5; of the digits of numbers also 4 of 5, for 3.2.0 knows no more than sixteen of a constant. Of those about assumptions a little more than half are, for 3.2.0 leaves much as it was typed. The others are listed in the `differs.txt` beside the table, each with its reason: mostly another form
of the same value, and some where Symja 3.2.0 is wrong. Whatever has another form has to keep its value as well, whatever numbers stand in the place of its letters.

After each part was built, somebody else tried to break it, with some hundred thousand more random cases and with faults planted on purpose. What was found is repaired, each with a test. For the parts that are new in version 0.2, those in `talk`, `texts`, `logic`, `assume`, `decimals` and `structures`, that is still going on.

The newest Symja cannot be run here, but its own tests say what it expects: of 53,531 checks about 28,400 come out right so far, 53 percent. Most of the others ask for functions that are not there yet.

[DESIGN.md](DESIGN.md) says how the library is built, and in which order.

It is written by Claude, an AI. That is one more reason to check everything against something else.

## Where it comes from

Parts are written after Symja, by Axel Kramer and others, which its licence allows under the GPL, after [mpmath](https://mpmath.org), and after [SymPy](https://www.sympy.org). Every file of that kind says so at its top, and
[NOTICE.md](NOTICE.md) names the authors and what comes from them.

This is a work of its own. It is not Symja, and the authors of Symja have neither made nor approved it.

## Licence

GPL-3.0, see [LICENSE](LICENSE). A program that uses this library and is given to others has to be available under terms that fit the GPL.
