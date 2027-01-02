# What comes from others

This library is a work of its own, but parts of it come from these. Each file that does says so at its top.

## Symja

<https://github.com/axkr/symja_android_library>, Copyright (C) 2009-2026 the Symja team, Axel Kramer and others. The parts used here are under the GNU Lesser General Public License, version 3, which allows them to be used under the GNU General
Public License, version 3, as they are here.

- `symbloo/term/names.txt`: the names of the functions and what they do with their arguments.
- `symbloo/term/operators.blood`: the operators and how tightly they bind, after `OperatorTable.java` and `Precedence.java`.
- `symbloo/term/read.blood`: reading, after `Scanner.java`, `ExprParser.java` and `ExprParserFactory.java`, Copyright 2005-2024 Axel Kramer. At their tops these three say that they are under the Apache License, Version 2.0, of which
  [a copy](licences/Apache-2.0.txt) is here.
- `symbloo/term/write.blood`: writing, after `OutputFormFactory.java`, `DoubleToMMA.java` and `AlgebraUtil.java`.
- `symbloo/term/order.blood`: the order of expressions, after the `compareTo` methods of `AbstractAST.java`, `Symbol.java` and the numbers.
- `symbloo/term/reference.txt`: many of the inputs in it are from Symja's own tests, and what it answers is Symja's.
- `symbloo/eval/evaluate.blood`: what a call and its arguments go through, after `EvalEngine.java` and `EvalAttributes.java`.
- `symbloo/eval/sums.blood`, `products.blood` and `powers.blood`: what sums, products and powers become by themselves, after `PlusOp.java`, `TimesOp.java` and the classes `Times` and `Power` of `Arithmetic.java`.
- `symbloo/eval/compare.blood`: comparing, after `BooleanFunctions.java`.
- `symbloo/eval/define.blood`: which definition is tried first, after `RuleGenerality.java`.
- `tools/eval_inputs.txt` and `symbloo/eval/reference.txt`: many of the inputs are from Symja's own tests, most of them in `LowercaseTestCase.java`, and the answers are Symja's.
- `symbloo/functions/angles.blood`, `arcs.blood` and `logs.blood`: what sines, logarithms and their relatives become by themselves, after `ExpTrigsFunctions.java`, the pairs of terms and factors in `Arithmetic.java`, and the tables
  `SinRules.m` to `ArcCschRules.m` and `LogRules.m`.
- `symbloo/functions/parts.blood`: the size, the sign and the parts of complex numbers, after `Arithmetic.java`.
- `symbloo/functions/rounding.blood`: after `IntegerFunctions.java`, `BooleanFunctions.java`, `PiecewiseFunctions.java`, the class `Surd` of `Arithmetic.java`, the class `Sinc` of `ExpTrigsFunctions.java`, and the class `Rationalize` of
  `NumberTheory.java`.
- `symbloo/digits/sure.blood` and `symbloo/functions/precise.blood`: which digits of a decimal are right, after `ApfloatSignificance.java` and `SignificanceArithmetic.java`, and how such numbers are written, after `ApfloatNum.java` and `ApfloatToMMA.java`.
- `symbloo/functions/trig.blood` and `sides.blood`: after `TrigExpand.java`, `TrigReduce.java`, `TrigToExp.java`, `ExpToTrig.java` and `ComplexExpand.java`.
- `tools/functions_inputs.txt` and `symbloo/functions/reference.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/forms/expand.blood`, `forms.blood`, `coefficients.blood` and `divide.blood`: which form the results of `Expand`, `Together`, `Factor`, `Apart`, `Collect` and their relatives have, after `Algebra.java`, `AlgebraUtil.java` and `PolynomialFunctions.java`.
- `symbloo/forms/simplify.blood`: how long an expression is, which forms of it are tried, and which of two that are as long wins, after `SimplifyUtil.java`.
- `tools/forms_inputs.txt` and `symbloo/forms/reference.txt`: many of the inputs are from Symja's own tests, among them `LowercaseTestCase.java`, `AlgebraTest.java` and `SimplifyTest.java`, and the answers are Symja's.
- `symbloo/integers/rests.blood`, `divisors.blood`, `numerals.blood`, `counting.blood` and `choices.blood`: what the functions of whole numbers give, after `NumberTheory.java`, `IntegerFunctions.java`, `Arithmetic.java`, `Permutations.java`, `Subsets.java`,
  `IntegerPartitions.java` and `Combinatoric.java`. `gaussian.blood` is not among them: Symja's `GaussianInteger.java` has terms of its own, which do not fit the GPL, and nothing here comes from it.
- `symbloo/integers/special.blood`, `values.blood` and `polynomials.blood`: which values are known, and which formula makes which function, after `SpecialFunctions.java`, `HypergeometricFunctions.java`, `EllipticIntegrals.java`, `PolynomialFunctions.java`, `Arithmetic.java` and
  the tables `GammaRules.m`, `PolyGammaRules.m`, `ProductLogRules.m` and `BesselJRules.m` to `BesselYRules.m`.
- `tools/integers_inputs.txt`, `symbloo/integers/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `tools/steps_questions.txt` and `symbloo/steps/reference.txt`: questions whether something is zero, some of them from Symja's own tests, and the answers are Symja's.
- `symbloo/lists/pieces.blood`, `find.blood`, `sets.blood`, `apply.blood` and `statistics.blood`: what the functions of lists make of their arguments, after `ListFunctions.java`, `StructureFunctions.java`, `Programming.java`, `SequenceFunctions.java` and
  `StatisticsFunctions.java`.
- `symbloo/lists/loops.blood`: after `Programming.java`.
- `symbloo/lists/matrix.blood`: after `LinearAlgebra.java`.
- `symbloo/lists/solve.blood`, `unknown.blood` and `equations.blood`: which equations are solved in which way, and how the solutions are written, after `Solve.java`, `Eliminate.java` and `RootsFunctions.java`.
- `tools/lists_inputs.txt`, `symbloo/lists/reference.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/structures/associations.blood`, `keys.blood` and `query.blood`: what an association is and what its functions give, after `AssociationFunctions.java`, `ASTAssociation.java`, `EvalAttributes.java`, `ListFunctions.java`, `KeyMap.java`, `KeyUnion.java` and the
  other small classes of their kind.
- `symbloo/structures/sparse.blood` and `sparse_use.blood`: what rules, patterns and bands say about a sparse array, how it is written, and which functions keep it sparse, after `SparseArrayFunctions.java`, `SparseArrayExpr.java`, `LinearAlgebra.java` and `EvalEngine.java`.
- `symbloo/structures/sequences.blood` and `subsets.blood`: which runs and which subsets of a list are found, and in which order, after `SequenceFunctions.java`, `SequenceMatcher.java`, `SubsetFunctions.java` and `ListFunctions.java`.
- `symbloo/structures/chosen.blood`, `groups.blood`, `shapes.blood` and `nearest.blood`: after `ListFunctions.java`, `ListOperatorFunctions.java`, `SequenceFunctions.java`, `StructureFunctions.java`, `MinimalBy.java`, `PowerRange.java` and `Groupings.java`.
- `tools/structures_inputs.txt`, `symbloo/structures/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/matrices/questions.blood`, `builders.blood`, `arrays.blood`, `orthogonal.blood`, `singular.blood`, `spectral.blood`, `solving.blood` and `options.blood`: what the functions of matrices are called with, which form their results have and which of several possible ones it is, after `LinearAlgebra.java`, `MatrixDecompositionFunctions.java`, `Permanent.java`, `PredicateQ.java`, `MatrixConstructionFunctions.java`,
  `TensorFunctions.java` and `TensorProduct.java`.
- `symbloo/matrices/tensors.blood`, `symbols.blood`, `rewriting.blood` and `array_slopes.blood`: after `TensorFunctions.java`, `SymbolicArrayFunctions.java`, `SymbolicArrayUtil.java`, `ArrayDerivative.java`, `AlgebraLogicFunctions.java` (`TensorExpand`), `AssumptionFunctions.java` (the domains of arrays) and the classes of the symmetries and of the names for arrays.
- `symbloo/matrices/windows.blood` and `smoothing.blood`: which entries a filter looks at and which weights they have, after `FilterFunctions.java`, `LocalFilterFunctions.java` and `ArrayFilterFunctions.java`. Correlation and convolution are written from their definition.
- `symbloo/matrices/moving.blood` and `coordinates.blood`: after `VectorAnalysisFunctions.java`, `TensorFunctions.java` and `CoordinateCharts.java`.
- `tools/matrices_inputs.txt`, `symbloo/matrices/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/calculus/derive.blood`: the slopes of the functions, after the tables `DRules.m` and `DerivativeRules.m`, and what a derivative goes through, after `D.java`, `Derivative.java` and `Dt.java`.
- `symbloo/calculus/limit.blood`: what functions are for something infinite, after `LimitRules.m`.
- `symbloo/calculus/series.blood`: how a series is kept and written, after `ASTSeriesData.java`.
- `tools/calculus_inputs.txt`, `symbloo/calculus/reference.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/talk/said.blood`: what messages are called and say, and who hears them, after `Errors.java`, `IOFunctions.java` and `Programming.java`.
- `symbloo/talk/in_time.blood`, `operate.blood` and `trace.blood`: after `Programming.java`, `EvaluationControlFunctions.java`, `EvalEngine.java`, `TraceStack.java`, `MemoryLimits.java`, `ListFunctions.java`, `ListOperatorFunctions.java`, `StructureFunctions.java`, `Inactivate.java` and `Activate.java`.
- `symbloo/talk/meanings.blood`, `options.blood` and `contexts.blood`: after `PatternMatching.java`, `AttributeFunctions.java`, `PredicateQ.java`, `FileFunctions.java` and `ContextPath.java`.
- `symbloo/talk/texts_of.blood`: after `StringFunctions.java` and `OutputFormFactory.java`.
- `tools/talk_inputs.txt`, `symbloo/talk/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's; those in `newest.txt` are what these tests expect.
- `symbloo/texts/letters.blood`, `pieces.blood`, `find.blood`, `told.blood` and `roman.blood`: what the functions of texts make of their arguments, after `StringFunctions.java`, `StringUtilityFunctions.java`, `StringPatternMatcher.java` and `OutputFunctions.java`.
- `symbloo/texts/pattern.blood`: which patterns of texts there are, after `IStringX.java` and `StringPatternMatcher.java`. How they are looked for, and what regular expressions are, is not from there.
- `symbloo/texts/alphabets.blood`: the letters of each language are those of `StringFunctions.java`.
- `symbloo/texts/alike.blood`: after `StringFunctions.java`, `StringUtilityFunctions.java`, `AlignmentFunctions.java` and `ClusteringFunctions.java`.
- `symbloo/texts/templates.blood`: after `StringTemplates.java`.
- `symbloo/texts/bytes.blood`, `wire.blood` and `packed.blood`: bytes and the forms of expressions that are made of them, after `WXFFunctions.java`, `TextEncoding.java`, `WL.java`, `WXFVarint.java` and `WMACompress.java`.
- `symbloo/texts/exchange.blood`: after `ExportString.java`, `ImportString.java`, `JSONConvert.java`, `ExpressionJSONConvert.java` and `Convert.java`.
- `symbloo/texts/streams.blood` and `addresses.blood`: after `FileFunctions.java`, and the names of files after `StringFunctions.java`.
- `tools/texts_inputs.txt`, `symbloo/texts/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/logic/connectives.blood`, `boolean.blood`, `logical_expand.blood`, `sides.blood` and `normal.blood`: what the functions of logic make of their arguments, how functions of truth values are given, and which clauses the normal forms have, after `BooleanFunctions.java`, `AlgebraLogicFunctions.java`, `ContainsFunctions.java`,
  `SidesFunctions.java` and `LogicalExpand.java`.
- `symbloo/logic/virtual.blood`, `whole.blood`, `quantifiers.blood` and `bounds.blood`: conditions without quantifiers by virtual substitution and for whole numbers by the method of Cooper, and the form in which they and the cells are written, after `QuadraticQE.java`, `Presburger.java`, `Resolve.java`,
  `CylindricalDecomposition.java` and `CylindricalAlgebraicDecomposition.java`.
- `tools/logic_inputs.txt`, `symbloo/logic/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.
- `symbloo/assume/facts.blood`, `assuming.blood` and `domains.blood`: what is taken from an assumption, and how several are put together, after `Assumptions.java`, `OptionArgs.java` and `AssumptionFunctions.java`.
- `symbloo/assume/follow.blood`: some of what becomes of an expression by an assumption, after `Refine.java`, which follows SymPy, see below.
- `symbloo/assume/pieces.blood` and `borders.blood`: which cases a function has, in which order they are told, and how their slopes are, after `PiecewiseFunctions.java`, `PiecewiseUtil.java`, `PiecewiseFold.java` and `D.java`.
- `symbloo/assume/expansions.blood`: which formula makes which function, after the table `FunctionExpandRules.m`, `FunctionExpand.java`, `Hypergeometric2F1GammaProducts.java`, and the methods `functionExpand` of `SpecialFunctions.java`, `HypergeometricFunctions.java`,
  `BesselFunctions.java` and `NumberTheory.java`.
- `symbloo/assume/where.blood` and `image.blood`: where functions are defined, jump and are singular, and how that is told, after `MinMaxFunctions.java`, `FunctionRange.java` and `FunctionMonotonicity.java`.
- `symbloo/assume/reference.txt`, `newest.txt` and `differs.txt`: the inputs of `newest.txt` are from Symja's own tests, and the answers are Symja's.
- `symbloo/decimals/places.blood`: which digits a number has, after `IntegerFunctions.java`, `RealDigitsResult.java`, `Arithmetic.java`, `NumberSequenceFunctions.java`, `OutputFunctions.java` and `ApfloatRounding.java`.
- `symbloo/decimals/beyond.blood`: what becomes of `Overflow()` and `Underflow()`, after `Arithmetic.java`.
- `symbloo/decimals/number_forms.blood`: how numbers are shown in a form, after `NumberFormatter.java`, `NumberFormPrinter.java` and `OutputFunctions.java`.
- `tools/decimals_inputs.txt`, `symbloo/decimals/reference.txt`, `newest.txt` and `differs.txt`: many of the inputs are from Symja's own tests, and the answers are Symja's.

Changed in 2026: written anew in Blood, and much shorter. This is not Symja, and its authors have neither made nor approved it.

## mpmath

<https://github.com/mpmath/mpmath>, Copyright (c) 2005-2026 Fredrik Johansson and mpmath contributors, under the BSD-3-Clause licence below, which allows it to be used under the GNU General Public License, version 3.

- `symbloo/digits/real.blood`: the form of the numbers, and how they are rounded, added, divided and raised to powers (`mpmath/libmp/libmpf.py`).
- `symbloo/digits/constants.blood` and `elementary.blood`: the series for the constants, the reductions and the series for exponentials and angles (`libelefun.py`, `gammazeta.py`).
- `symbloo/digits/complex.blood`, `gamma.blood` and `erf.blood`: which formula is good where (`libmpc.py`, `gammazeta.py`, `libhyper.py`).
- `symbloo/digits/series.blood`, `gauss.blood`, `elliptic.blood` and `zeta.blood`: which series makes which function where, and how long it is good (`mpmath/functions/expintegrals.py`, `bessel.py`, `hypergeometric.py`, `elliptic.py`, `zeta.py`, `functions.py`).
- `symbloo/digits/reference.txt`, `symbloo/functions/values.txt`, `symbloo/integers/values.txt`, `symbloo/calculus/values.txt` and `symbloo/decimals/values.txt`: numbers that mpmath has worked out, for the tests.

Changed in 2026: written anew in Blood, and much shorter. The numbers are rounded to the nearest one only. Logarithms and arc tangents start from those of doubles instead of tables, sines are tripled, the arc functions of complex numbers
are made by W. Kahan's formulas, their powers from the nearest eighth of a circle, the gamma function always by Stirling's series, and wherever a part of a complex result comes out short it is worked out again with more digits.

    Copyright (c) 2005-2026 Fredrik Johansson and mpmath contributors

    All rights reserved.

    Redistribution and use in source and binary forms, with or without
    modification, are permitted provided that the following conditions are met:

      a. Redistributions of source code must retain the above copyright notice,
         this list of conditions and the following disclaimer.
      b. Redistributions in binary form must reproduce the above copyright
         notice, this list of conditions and the following disclaimer in the
         documentation and/or other materials provided with the distribution.
      c. Neither the name of the copyright holder nor the names of its
         contributors may be used to endorse or promote products derived
         from this software without specific prior written permission.

    THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
    AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
    IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
    ARE DISCLAIMED. IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE FOR
    ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
    DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
    SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
    CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
    LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
    OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH
    DAMAGE.

## SymPy

<https://www.sympy.org>, Copyright (c) 2006-2023 SymPy Development Team, under the BSD 3-Clause License, whose text stands below.

- `symbloo/calculus/limit.blood`: limits, after `sympy/series/gruntz.py`.
- `symbloo/calculus/integrate.blood`, `with_powers.blood` and `with_roots.blood`: which method is tried for which integral, after `sympy/integrals/manualintegrate.py`.
- `symbloo/calculus/gosper.blood`: Gosper's algorithm, after `sympy/concrete/gosper.py`.
- `symbloo/lists/rows.blood`: determinants without a division, after `sympy/matrices/determinant.py`.
- `symbloo/assume/follow.blood`: some of the rules, after `sympy/assumptions/refine.py`.
- `symbloo/poly/factor.blood`: how what stands before the highest powers of a polynomial is given out to its factors follows `sympy/polys/factortools.py`, which follows Paul Wang.

SymPy has some patches from the Diofant project in it, Copyright (c) 2013-2023 Sergey B Kirpichev, under the same terms.

Changed in 2026: written anew in Blood. The tables `symbloo/poly/reference.txt` and `symbloo/lists/matrices.txt` are what SymPy has worked out, by `tools/poly_table.py` and `tools/lists_matrices.py`.

    Copyright (c) 2006-2023 SymPy Development Team

    All rights reserved.

    Redistribution and use in source and binary forms, with or without
    modification, are permitted provided that the following conditions are met:

      a. Redistributions of source code must retain the above copyright notice,
         this list of conditions and the following disclaimer.
      b. Redistributions in binary form must reproduce the above copyright
         notice, this list of conditions and the following disclaimer in the
         documentation and/or other materials provided with the distribution.
      c. Neither the name of SymPy nor the names of its contributors
         may be used to endorse or promote products derived from this software
         without specific prior written permission.

    THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
    AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
    IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
    ARE DISCLAIMED. IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE FOR
    ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
    DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
    SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
    CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
    LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
    OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH
    DAMAGE.

## Unicode

<https://www.unicode.org/ucd/>, Copyright © 1991-2026 Unicode, Inc., under the Unicode License V3 below.

- `symbloo/texts/kinds.blood`: which characters are digits, signs, or letters without another case, and which are others with marks, from the tables of Unicode 16.0.0 that come with Python, put into another form by `tools/texts_letters.py`.

    UNICODE LICENSE V3

    COPYRIGHT AND PERMISSION NOTICE

    Copyright © 1991-2026 Unicode, Inc.

    NOTICE TO USER: Carefully read the following legal agreement. BY
    DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
    SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
    TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
    DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

    Permission is hereby granted, free of charge, to any person obtaining a
    copy of data files and any associated documentation (the "Data Files") or
    software and any associated documentation (the "Software") to deal in the
    Data Files or Software without restriction, including without limitation
    the rights to use, copy, modify, merge, publish, distribute, and/or sell
    copies of the Data Files or Software, and to permit persons to whom the
    Data Files or Software are furnished to do so, provided that either (a)
    this copyright and permission notice appear with all copies of the Data
    Files or Software, or (b) this copyright and permission notice appear in
    associated Documentation.

    THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
    KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
    THIRD PARTY RIGHTS.

    IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
    BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
    OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
    WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
    ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
    FILES OR SOFTWARE.

    Except as contained in this notice, the name of a copyright holder shall
    not be used in advertising or otherwise to promote the sale, use or other
    dealings in these Data Files or Software without prior written
    authorization of the copyright holder.
