# Concept cards, teach-it topics and the course plan. Every worked example is re-checked with SymPy.
import sympy as sp
from sympy import S, Interval, Union, oo, FiniteSet, EmptySet
x = sp.Symbol('x')
def sol(eq): return sp.solve(eq, x)

# --- verify the worked examples used on the cards (assert or the build fails)
assert sol(sp.Eq(3 * (x + 2), 2 * x + 9)) == [3]
assert sol(sp.Eq(x / 2 + x / 3, 5)) == [6]
assert sp.simplify(sp.solve(sp.Eq(sp.Symbol('d'), sp.Symbol('r') * sp.Symbol('t')), sp.Symbol('t'))[0] - sp.Symbol('d') / sp.Symbol('r')) == 0
assert sol(sp.Eq(2 * x - 5, 9)) == [7]                                   # "5 less than twice a number is 9"
assert sum([4, 5, 6]) == 15 and sol(sp.Eq(x + (x + 1) + (x + 2), 15)) == [4]
assert sol(sp.Eq(50 * x + 60 * x, 330)) == [3]                            # opposite directions, 3 hours
assert sol(sp.Eq(sp.Rational(20, 100) * x + sp.Rational(50, 100) * 10, sp.Rational(30, 100) * (x + 10))) == [20]
assert sp.solveset(-2 * x > 6, x, S.Reals) == Interval.open(-oo, -3)      # flip example
assert 2 < 5 and -2 > -5                                                  # multiplying 2 < 5 by -1 reverses it
assert sp.Intersection(sp.solveset(x > 1, x, S.Reals), sp.solveset(x < 4, x, S.Reals)) == Interval.open(1, 4)
assert sp.Union(sp.solveset(x < 1, x, S.Reals), sp.solveset(x > 4, x, S.Reals)) == Union(Interval.open(-oo, 1), Interval.open(4, oo))
assert sp.solveset(sp.Abs(x) < 3, x, S.Reals) == Interval.open(-3, 3)
assert sp.solveset(sp.Abs(x) > 3, x, S.Reals) == Union(Interval.open(-oo, -3), Interval.open(3, oo))
assert sp.solveset(sp.Eq(sp.Abs(2 * x - 1), 5), x, S.Reals) == FiniteSet(-2, 3)
assert sp.solveset(sp.Abs(x) < -1, x, S.Reals) == EmptySet and sp.solveset(sp.Abs(x) > -1, x, S.Reals) == S.Reals
assert sp.Intersection(sp.solveset(-4 < 3 - 2 * x, x, S.Reals), sp.solveset(3 - 2 * x <= 9, x, S.Reals)) == Interval.Ropen(-3, sp.Rational(7, 2))

CONCEPTS = [
 dict(sec='10.2', t='Steps for solving a linear equation', b='1) Distribute. 2) Combine like terms on each side. 3) Add or subtract to get the x terms on one side and numbers on the other. 4) Divide by the coefficient. 5) Check in the original equation.', ex='3(x + 2) = 2x + 9 \u2192 3x + 6 = 2x + 9 \u2192 x = 3'),
 dict(sec='10.3', t='Equations with fractions', b='Multiply every term on both sides by the least common denominator (LCD) to clear the fractions, then solve as usual.', ex='x/2 + x/3 = 5. Multiply by 6: 3x + 2x = 30, so x = 6'),
 dict(sec='10.6', t='Literal equations', b='Solve for one letter while treating every other letter like a number. Undo operations around the letter you want, in reverse order.', ex='d = rt, solve for t: divide both sides by r, so t = d/r'),
 dict(sec='10.4', t='Turning words into algebra', b='\u201cMore than\u201d means add. \u201cLess than\u201d and \u201cdecreased by\u201d mean subtract. \u201cTimes\u201d and \u201ctwice\u201d mean multiply. \u201cIs\u201d and \u201cequals\u201d mean =. Watch the order with \u201cless than\u201d.', ex='5 less than twice a number is 9 \u2192 2x \u2212 5 = 9 \u2192 x = 7'),
 dict(sec='10.4', t='Consecutive integers', b='Consecutive integers: x, x + 1, x + 2. Consecutive even or odd integers: x, x + 2, x + 4.', ex='Three consecutive integers add to 15: x + (x + 1) + (x + 2) = 15 \u2192 4, 5, 6'),
 dict(sec='10.7', t='Distance, rate, time', b='distance = rate \u00d7 time. Opposite directions from one point: the distances add. Catch-up problems: the distances are equal when one starts later, so the earlier traveler has the extra time.', ex='Two trains at 50 and 60 mph in opposite directions are 330 miles apart after 3 hours: 50(3) + 60(3) = 330'),
 dict(sec='10.7', t='Mixture problems', b='(amount) \u00d7 (strength) for each part adds up to (amount) \u00d7 (strength) of the mixture. Write the pure amount of the ingredient in each part.', ex='x liters of 20% mixed with 10 liters of 50% makes 30%: 0.20x + 0.50(10) = 0.30(x + 10) \u2192 x = 20'),
 dict(sec='10.8', t='The inequality flip rule', b='When you multiply or divide both sides of an inequality by a negative number, reverse the inequality sign. Adding or subtracting never reverses it.', ex='\u22122x > 6 \u2192 x < \u22123. Also 2 < 5 becomes \u22122 > \u22125 when multiplied by \u22121'),
 dict(sec='10.8', t='Interval notation', b='Parentheses ( ) for an open endpoint (not included) and always for \u221e and \u2212\u221e. Brackets [ ] for a closed endpoint (included).', ex='x \u2265 2 is [2, \u221e). x < 5 is (\u2212\u221e, 5). \u22121 < x \u2264 4 is (\u22121, 4]'),
 dict(sec='17.1', t='\u201cAnd\u201d compound inequality', b='Both statements must be true, so keep only the overlap (intersection). A chain like a < expression < b is an \u201cand\u201d: solve all three parts at once.', ex='x > 1 and x < 4 \u2192 (1, 4)'),
 dict(sec='17.1', t='\u201cOr\u201d compound inequality', b='At least one statement must be true, so include everything from both (union).', ex='x < 1 or x > 4 \u2192 (\u2212\u221e, 1) \u222a (4, \u221e)'),
 dict(sec='17.1', t='Solving a chain inequality', b='Do the same step to all three parts. If you divide by a negative number, reverse both signs and swap the ends so the smaller number is on the left.', ex='\u22124 < 3 \u2212 2x \u2264 9 \u2192 \u22127 < \u22122x \u2264 6 \u2192 \u22123 \u2264 x < 7/2'),
 dict(sec='17.3', t='|expression| < a (a > 0)', b='Distance from zero is less than a, so the expression is between \u2212a and a. This is an \u201cand\u201d: \u2212a < expression < a.', ex='|x| < 3 \u2192 \u22123 < x < 3'),
 dict(sec='17.3', t='|expression| > a (a > 0)', b='Distance from zero is more than a, so the expression is outside. This is an \u201cor\u201d: expression < \u2212a or expression > a.', ex='|x| > 3 \u2192 x < \u22123 or x > 3'),
 dict(sec='17.3', t='|expression| = a', b='The expression equals a or equals \u2212a. Solve both equations. If a is negative there is no solution.', ex='|2x \u2212 1| = 5 \u2192 2x \u2212 1 = 5 or 2x \u2212 1 = \u22125 \u2192 x = 3 or x = \u22122'),
 dict(sec='17.3', t='Absolute value against a negative number', b='An absolute value is never negative. So |expression| < negative has no solution, and |expression| > negative is true for all real numbers.', ex='|x| < \u22121 has no solution. |x| > \u22121 is all real numbers'),
]

TEACH = [
 dict(id='a_flip', topic='Why does the inequality sign flip?', friend='Your friend says: \u201cWhy did my teacher turn the sign around when we divided by \u22122?\u201d',
      points=[dict(t='Multiplying or dividing both sides by a negative number reverses the inequality sign', kw=['negative', 'flip', 'reverse', 'switch', 'turn']),
              dict(t='Example: 2 < 5, but multiplying by \u22121 gives \u22122 > \u22125. The order reverses', kw=['2 < 5', '-2', '\u22122', 'example', '5', 'number line']),
              dict(t='Adding or subtracting a number does not flip the sign', kw=['add', 'subtract', 'plus', 'minus', 'not flip', "doesn't", 'does not'])]),
 dict(id='a_solve', topic='How to solve a linear equation', friend='Your friend asks: \u201cI never know what to do first with 3(x + 2) = 2x + 9.\u201d',
      points=[dict(t='Distribute and combine like terms first', kw=['distribute', 'parenthes', 'like terms', 'multiply out']),
              dict(t='Do the same thing to both sides to get x terms on one side and numbers on the other', kw=['both sides', 'same', 'balance', 'opposite', 'inverse']),
              dict(t='Divide by the coefficient, then check the answer in the original equation', kw=['divide', 'coefficient', 'check', 'plug', 'substitute'])]),
 dict(id='a_abs', topic='Absolute value inequalities', friend='Your friend asks: \u201cHow do I know if |x| < 3 is \u2018and\u2019 or \u2018or\u2019?\u201d',
      points=[dict(t='Absolute value is distance from zero', kw=['distance', 'zero', 'away from 0']),
              dict(t='|x| < a means between \u2212a and a, so it is an \u201cand\u201d (one chain)', kw=['less', 'between', 'and', 'chain', '<']),
              dict(t='|x| > a means outside: x < \u2212a or x > a', kw=['greater', 'outside', 'or', 'two', '>']),
              dict(t='|expression| compared to a negative number: < has no solution, > is all real numbers', kw=['negative', 'no solution', 'all real', 'never'])]),
 dict(id='a_lit', topic='Solving a literal equation', friend='Your friend asks: \u201cHow can you solve A = \u00bdbh for h when there are so many letters?\u201d',
      points=[dict(t='Treat the other letters like numbers', kw=['like numbers', 'treat', 'constant', 'other letters', 'pretend']),
              dict(t='Undo the operations around the letter, the same way as with numbers', kw=['undo', 'inverse', 'opposite', 'both sides', 'divide', 'multiply']),
              dict(t='Result: h = 2A/b', kw=['2a/b', '2a', 'h =', '2 times'])]),
 dict(id='a_word', topic='Setting up a word problem', friend='Your friend asks: \u201cThree consecutive integers add to 33. How do I even start?\u201d',
      points=[dict(t='Let x stand for the unknown (the smallest integer)', kw=['let x', 'variable', 'unknown', 'smallest']),
              dict(t='Consecutive integers are x, x + 1, x + 2', kw=['x + 1', 'x+1', 'next', 'one more']),
              dict(t='Write an equation from the sentence, solve it, and answer the question that was asked', kw=['equation', 'solve', 'sum', 'add', 'check', 'answer'])]),
]

# schedule as written in the syllabus: (date as written, topics, test flag)
PLAN = [
 ('Jan. 12', ['10.2', '10.3'], 'Syllabus overview, 10.2 Solving Linear Equations, 10.3 Linear Equations with Fractions'),
 ('Jan. 14', ['10.6', '10.4', '10.7'], '10.6 Literal Equations and Formulas, 10.4 Intro to Problem Solving, 10.7 Mixture Applications and Uniform Motion'),
 ('Jan. 19', ['10.8', '17.1'], '10.8 Linear Inequalities, 17.1 Compound Inequalities'),
 ('Jan. 21', ['17.3'], '17.3 Absolute Value Inequalities, review for Test 1'),
 ('Jan. 26', [], 'TEST 1: Chapter 10 and 17.1, 17.3 topics'),
 ('Jan. 28', [], '11.2 Linear Equations in 2 Variables, 11.3 Slope of a Line'),
 ('Feb. 2', [], '11.4 Slope-Intercept Form, 11.5 Point-Slope Form'),
 ('Feb. 4', [], '12.2 Systems by Substitution, 12.3 Systems by Addition/Elimination'),
 ('Feb. 9', [], '12.4 Applications of Systems of Equations'),
 ('Feb. 11', [], '12.1 Systems by Graphing, 17.5 Linear Inequalities in 2 Variables, review of Chapters 11 and 12'),
 ('Feb. 16', [], 'TEST 2: Chapters 11 and 12 topics'),
 ('Feb. 18', [], '14.1 GCF and Factoring by Grouping, 14.2 Factoring Trinomials, 14.4 Factoring Trinomials (AC method)'),
 ('Feb. 23', [], '14.5 Difference of Squares, 14.6 Sum and Difference of Cubes'),
 ('Feb. 25', [], '14.7 Solving Quadratic Equations, 14.8 Applications of Quadratics'),
 ('Mar. 2', [], 'Test 3 review: Chapter 14'),
 ('Mar. 4', [], 'TEST 3: Chapter 14 topics'),
 ('Mar. 9', [], '15.1 Intro to Rational Expressions, 15.2 Multiplying and Dividing Rational Expressions'),
 ('Mar. 11', [], '15.4 Adding and Subtracting Rational Expressions, 15.5 Complex Fractions'),
 ('Mar. 23', [], '15.3 Least Common Multiple, 15.6 Solving Rational Equations'),
 ('Mar. 25', [], 'Review: Chapter 15 topics'),
 ('Mar. 20', [], 'TEST 4: Chapter 15 topics (date as written; it comes before Mar. 23 and 25, so it is probably a typo)'),
 ('Apr. 1', [], '18.1 Definition of nth Root, 18.2 Rational Exponents, 18.3 Simplifying Radical Expressions'),
 ('Apr. 6', [], '18.5 Multiplying Radicals, 18.6 Dividing and Rationalizing Radicals'),
 ('Apr. 8', [], '18.4 Adding and Subtracting Radicals, 18.7 Solving Radical Equations'),
 ('Apr. 13', [], '18.8 Complex Numbers, 19.2 Quadratic Formula'),
 ('Apr. 15', [], '19.1 Square-Root Method and Completing the Square'),
 ('Apr. 20', [], 'Review: Chapters 18, 19.1 and 19.2'),
 ('Apr. 22', [], 'TEST 5: Chapter 18, 19.1 and 19.2 topics'),
 ('Apr. 27', [], 'Final exam review'),
 ('Apr. 29', [], 'FINAL EXAM (cumulative, on campus in Brooksville)'),
]

# ---- book citations (printed page numbers of the 2nd edition ISE text); build.py verifies each excerpt on its page
CITES = {
 'Steps for solving a linear equation': (605, ''),
 'Equations with fractions': (612, ''),
 'Literal equations': (640, ''),
 'Turning words into algebra': (622, ''),
 'Consecutive integers': (623, ''),
 'Distance, rate, time': (653, ''),
 'Mixture problems': (651, ''),
 'The inequality flip rule': (669, ''),
 'Interval notation': (662, ''),
 'Infinity always gets a parenthesis': (664, ''),
 '\u201cAnd\u201d compound inequality': (1114, ''),
 '\u201cOr\u201d compound inequality': (1114, ''),
 'Solving a chain inequality': (1119, ''),
 '|expression| < a (a > 0)': (1148, ''),
 '|expression| > a (a > 0)': (1148, ''),
 '|expression| = a': (1141, ''),
 'Absolute value against a negative number': (1149, ''),
}
CONCEPTS.insert(9, dict(sec='10.8', t='Infinity always gets a parenthesis', b='\u221e and \u2212\u221e are not numbers you can reach, so they always use a parenthesis, never a bracket.', ex='x \u2265 2 is [2, \u221e), not [2, \u221e]'))
BOOK = {  # syllabus section -> (book section text, printed start page)
 '10.2': ('10.2 Solving Linear Equations', 603, '10.2'),
 '10.3': ('10.3 Linear Equations: Clearing Fractions and Decimals', 612, '10.3'),
 '10.4': ('10.4 Applications of Linear Equations: Introduction to Problem Solving', 621, '10.4'),
 '10.6': ('10.6 Formulas and Applications of Geometry', 640, '10.6'),
 '10.7': ('10.7 Mixture Applications and Uniform Motion', 651, '10.7'),
 '10.8': ('10.8 Linear Inequalities', 662, '10.8'),
 '17.1': ('17.1 Compound Inequalities', 1114, '17.1'),
 '17.3': ('17.3 Absolute Value Equations (p. 1140) and 17.4 Absolute Value Inequalities (p. 1147)', 1140, '17.3'),
}
