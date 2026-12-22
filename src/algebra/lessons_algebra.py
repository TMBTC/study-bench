# Lessons for MAT 1033 (Test 1 material). Every example and check question is built with the SymPy-verified step builders.
import json, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sympy as sp
from sympy import Rational as R, S, Interval, Union, FiniteSet, EmptySet, oo
from core import *
from steps import *
from gen import solve_eq_text, LIT, literal_parts, ineq_text, to_iv, SYM

def solve1(q):
    s = solve_eq_text(q); assert len(s) == 1, q; return s[0]
def ex(q, steps, ans, h=None, lead=None):
    b = {'t': 'example', 'q': q, 'steps': steps, 'ans': ans}
    if h: b['h'] = h
    if lead: b['lead'] = lead
    return b
def mc(q, a, wrongs, why='', steps=None, lead=None):
    seen = {a}; d = []
    for t, w in wrongs:
        if t not in seen: d.append({'t': t, 'why': w}); seen.add(t)
    assert len(d) >= 3, (q, d)
    b = {'t': 'try', 'q': q, 'a': a, 'd': d[:3], 'why': why}
    if steps: b['steps'] = steps
    if lead: b['lead'] = lead
    return b
def try_eq(q, mistakes, steps, why=''):
    x0 = solve1(q); wl = []
    for e, w in mistakes:
        sol = solve_eq_text(e)
        if len(sol) == 1 and sol[0] != x0 and R(sol[0]).q <= 6: wl.append((fm(sol[0]), w))
    for dlt in (-1, 1, 2): wl.append((fm(x0 + dlt), 'arithmetic slip'))
    return mc(q, fm(x0), wl, why, steps, lead='Solve for x.')
def try_set(q, truth, wrongs, fmt, steps, why=''):
    assert parse_ineq(q) == truth, q
    a = fmt(truth); assert parse_answer(a) == truth
    wl = []
    for ws, w in wrongs:
        if ws is None or ws == truth: continue
        t = fmt(ws); assert parse_answer(t) == ws and ws != truth; wl.append((t, w))
    return mc(q, a, wl, why, steps, lead='Solve, and write the answer ' + ('in inequality notation.' if fmt is fmt_ineq else 'in interval notation.'))
def text(h, *p, pg=None): b = {'t': 'text', 'h': h, 'p': list(p)}; b.update({'pg': pg} if pg else {}); return b
def rule(h, *p, pg=None): b = {'t': 'rule', 'h': h, 'p': list(p)}; b.update({'pg': pg} if pg else {}); return b
def mistakes(*items, h=None): b = {'t': 'mistakes', 'items': [list(i) for i in items]}; b.update({'h': h} if h else {}); return b
def recap(*items): return {'t': 'recap', 'items': list(items)}
def visual(kind, cap=None, h=None, **kw): b = {'t': 'visual', 'kind': kind}; b.update(kw); b.update({'cap': cap} if cap else {}); b.update({'h': h} if h else {}); return b
def balance(a, b, c, d, ops, x0, cap):
    """interactive tiles demo; the simulation here must end with x = x0"""
    L = [R(a), R(b)]; Rr = [R(c), R(d)]
    for op, tg, n in ops:
        n = R(n)
        if op in ('add', 'sub'):
            sg = 1 if op == 'add' else -1; i = 1 if tg == 'num' else 0
            L[i] += sg * n; Rr[i] += sg * n
        else:
            f = (lambda v: v * n) if op == 'mul' else (lambda v: v / n)
            L = [f(v) for v in L]; Rr = [f(v) for v in Rr]
    assert L == [1, 0] and Rr[0] == 0 and Rr[1] == x0, (L, Rr, x0)
    return visual('balance', cap, eq={'a': a, 'b': b, 'c': c, 'd': d}, ops=[list(o) for o in ops])

L = []   # lessons

# ===================================================================== 10.2
q1 = '3x \u2212 5 = 22'; x1 = solve1(q1)
q2 = '5x + 2 = 2x + 14'; x2 = solve1(q2)
q3 = '3(x + 2) = 2x + 9'; x3 = solve1(q3)
assert (x1, x2, x3) == (9, 4, 3)
qa = '4x \u2212 7 = 21'; qb = '2(x \u2212 3) = x + 5'
L.append(dict(id='a-10.2', sec='10.2', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.2', title='Solving linear equations', mins=12,
  goal='Solve any one-variable linear equation, even with parentheses and x on both sides.', book='10.2 Solving Linear Equations, p. 603',
  blocks=[
  text('What solving means', 'An equation says two expressions have the same value, like 2x + 3 = 11. To solve it, you find the number that x stands for.',
       'Picture a balanced scale. The equals sign says both sides weigh the same. If you do the same thing to both sides, the scale stays balanced. That one idea is behind every step in this lesson.'),
  balance(2, 3, 0, 11, [('sub', 'num', 3), ('div', 'num', 2)], 4, 'Each move is done to both sides, so the equation stays true. Tap the button to do the next move.'),
  rule('Undo in reverse order', 'To get x alone, undo what was done to x, in the reverse order. In 2x + 3 = 11, x was multiplied by 2 and then 3 was added.', 'So undo the adding first (subtract 3), then undo the multiplying (divide by 2). Like unwrapping a gift: last thing on is the first thing off.'),
  rule('A checklist for any linear equation', '1) Simplify each side: clear parentheses and combine like terms. 2) Get the x terms on one side and the plain numbers on the other. 3) Divide by the number in front of x. 4) Check your answer in the original equation.', pg=605),
  ex(q1, steps_lin_A(q1, 3, -5, 0, 22, x1), f'x = {fm(x1)}', h='Example 1: one x term', lead='Read the explanation under each step. The reason matters more than the answer.'),
  ex(q2, steps_lin_A(q2, 5, 2, 2, 14, x2), f'x = {fm(x2)}', h='Example 2: x on both sides'),
  ex(q3, steps_lin_B(q3, 3, 2, 2, 9, x3), f'x = {fm(x3)}', h='Example 3: parentheses'),
  try_eq(qa, [('4x + 7 = 21', 'subtracted 7 instead of adding it back'), ('4x = 21', 'ignored the 7'), ('x = 28', 'forgot to divide by 4')], steps_lin_A(qa, 4, -7, 0, 21, solve1(qa)), 'Add 7 to both sides to get 4x = 28, then divide by 4.'),
  try_eq(qb, [('2x \u2212 3 = x + 5', 'forgot to distribute to the second term'), ('2x + 6 = x + 5', 'sign error when distributing'), ('3x \u2212 6 = 5', 'added the x term instead of subtracting it')], steps_lin_B(qb, 2, -3, 1, 5, solve1(qb)), 'Distribute first: 2x \u2212 6 = x + 5. Then subtract x and add 6.'),
  mistakes(('Doing something to only one side.', 'Whatever you do to one side, do to the other.'),
           ('Not distributing to every term: 2(x \u2212 3) is 2x \u2212 6, not 2x \u2212 3.', 'The number outside multiplies everything inside the parentheses.'),
           ('Sign errors when moving a term.', 'Do the opposite operation on both sides and write each step on its own line.'),
           ('Skipping the check.', 'Substituting your answer takes ten seconds and catches most mistakes.')),
  recap('An equation is a balance: do the same thing to both sides.', 'Undo operations in reverse order to get x alone.', 'Distribute parentheses first, then combine like terms.', 'Always check by substituting back.')]))

# ===================================================================== 10.3
f1 = 'x/3 + 2 = x/4 + 5'; xf1 = solve1(f1); f2 = 'x/2 \u2212 1 = x/4 \u2212 2'; xf2 = solve1(f2); f3 = 'x/5 + 1 = x/10 + 3'; xf3 = solve1(f3)
assert (xf1, xf2, xf3) == (36, -4, 20)
L.append(dict(id='a-10.3', sec='10.3', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.3', title='Equations with fractions', mins=8,
  goal='Clear fractions with the least common denominator, then solve like any other equation.', book='10.3 Linear Equations: Clearing Fractions and Decimals, p. 612',
  blocks=[
  text('Remove the fractions first', 'Fractions slow you down and cause mistakes. The trick is to get rid of them in one move: multiply every term on both sides by a number that all the denominators divide into.',
       'After that you have an ordinary equation, and you already know how to solve those.'),
  rule('Use the least common denominator (LCD)', 'The LCD is the smallest number that every denominator divides into. For 3 and 4 it is 12. For 2 and 4 it is 4.', 'Multiply every term by the LCD, including terms that are not fractions.', pg=612),
  ex(f1, steps_frac(f1, 3, 4, 2, 5, xf1), f'x = {fm(xf1)}', h='Example 1'),
  ex(f2, steps_frac(f2, 2, 4, -1, -2, xf2), f'x = {fm(xf2)}', h='Example 2: negative numbers'),
  try_eq(f3, [('2x + 1 = x + 3', 'multiplied only the x terms by the LCD'), ('2x + 10 = x \u2212 30', 'sign error on the right-hand number'), ('3x + 10 = 30', 'added the x term instead of subtracting it')], steps_frac(f3, 5, 10, 1, 3, xf3), 'The LCD is 10. Multiply every term by 10: 2x + 10 = x + 30. Then x = 20.'),
  mistakes(('Multiplying only the fraction terms by the LCD.', 'Every term on both sides gets multiplied, even the whole numbers.'),
           ('Picking a denominator that is too small, so a fraction does not clear.', 'Check that every denominator divides evenly into your LCD.'),
           ('Forgetting to check at the end.', 'Fractions make arithmetic slips easy. Substitute back.')),
  recap('Find the LCD of all the denominators.', 'Multiply every term on both sides by the LCD.', 'Solve the ordinary equation that is left.', 'Check your answer.')]))

# ===================================================================== 10.4
w1 = 'The sum of three consecutive integers is 24. What is the smallest integer?'
w2 = '4 times a number, decreased by 11, equals 37. Find the number.'
w3 = 'A rectangle\u2019s length is 4 more than its width. Its perimeter is 36. What is the width?'
w4 = 'One number is 5 more than twice a smaller number. Their sum is 29. Find the larger number.'
assert sum(range(7, 10)) == 24 and 4 * 12 - 11 == 37 and 2 * (11 + 7) == 36 and 8 + (2 * 8 + 5) == 29
L.append(dict(id='a-10.4', sec='10.4', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.4', title='Introduction to problem solving', mins=12,
  goal='Turn a word problem into an equation, solve it, and answer the question that was asked.', book='10.4 Applications of Linear Equations: Introduction to Problem Solving, p. 621',
  blocks=[
  text('Word problems are translation problems', 'The algebra is the easy part. The hard part is turning sentences into equations. Follow the same steps every time and it gets routine.', pg=621),
  rule('The routine', '1) Read the problem twice. 2) Let x stand for the unknown. 3) Write the other quantities using x. 4) Translate the sentence into an equation. 5) Solve it. 6) Answer the question that was asked. 7) Check in the story, not just in the equation.'),
  rule('Words to symbols', 'more than \u2192 add. decreased by \u2192 subtract. times, twice \u2192 multiply. is, equals \u2192 =.', 'Careful with \u201cless than\u201d: it reverses the order. \u201c5 less than twice a number\u201d is 2x \u2212 5, not 5 \u2212 2x.', pg=622),
  ex(w1, steps_consec(7, 24), 'The smallest integer is 7.', h='Example 1: consecutive integers', lead='Consecutive integers go x, x + 1, x + 2.'),
  ex(w2, steps_twice(12, 4, 11, 37), 'The number is 12.', h='Example 2: translate piece by piece'),
  ex(w3, steps_perim(7, 4, 36), 'The width is 7.', h='Example 3: a geometry story'),
  mc(w4, '21', [('8', 'gave the smaller number'), ('24', 'forgot to divide by 3'), ('11', 'sign error on the extra')], 'Let x be the smaller number. The larger is 2x + 5. Then x + (2x + 5) = 29 gives x = 8, so the larger number is 21.', steps_sum2(5, 29, 8, 21), lead='Careful: what does the question ask for?'),
  mistakes(('Reversing the order with \u201cless than.\u201d', '\u201c5 less than a number\u201d is x \u2212 5.'),
           ('Answering with x when the question asks for something else.', 'Re-read the last sentence of the problem before you write the answer.'),
           ('Checking only in the equation.', 'Check in the original story. A wrong equation can pass its own check.')),
  recap('Define the unknown first.', 'Translate one phrase at a time.', 'Answer the question that was asked.', 'Check in the story.')]))

# ===================================================================== 10.6
def lit_ex(i, h):
    disp, var, ans, wl, steps = literal_parts(i)
    return ex(f'Solve {disp} for {var}.', steps, ans, h=h)
disp, var, ans, wl, steps = literal_parts(7)
L.append(dict(id='a-10.6', sec='10.6', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.6', title='Literal equations and formulas', mins=10,
  goal='Solve a formula for any letter by treating the other letters like numbers.', book='10.6 Formulas and Applications of Geometry, p. 640',
  blocks=[
  text('A formula is just an equation with more letters', 'A literal equation has more than one variable. A formula is a literal equation for a specific purpose, like P = 2L + 2W for the perimeter of a rectangle.', 'Sometimes you need the formula rearranged, for example to find the width when you know the perimeter and length.', pg=640),
  rule('Treat the other letters like numbers', 'Solve for the letter you want exactly as you would with numbers. Undo the operations around it, in reverse order, and do the same thing to both sides.', 'The only difference: you cannot combine unlike letters, so your answer is a formula, not a single number.'),
  lit_ex(4, 'Example 1: perimeter'), lit_ex(3, 'Example 2: area of a triangle'), lit_ex(8, 'Example 3: a line, solved for y'),
  mc(f'Solve {disp} for {var}.', ans, [(t, w) for t, w in wl], 'Subtract b from both sides to get y \u2212 b = mx, then divide the whole left side by m.', steps),
  mistakes(('Dividing only one term: x = y/m \u2212 b.', 'When you divide both sides by m, divide the WHOLE side: (y \u2212 b)/m.'),
           ('Forgetting to do the same thing to both sides.', 'Treat it like an equation with numbers.'),
           ('Stopping with the target letter still on both sides.', 'The target letter must appear only once, alone.')),
  recap('Other letters act like numbers.', 'Undo operations in reverse order on both sides.', 'Divide or multiply the whole side, not just one term.', 'Test with numbers to check.')]))

# ===================================================================== 10.7
o_q = 'Two trains leave the same station at the same time and travel in opposite directions. One travels 45 mph and the other travels at an unknown speed. After 2 hours they are 200 miles apart. How fast is the second train (mph)?'
c_q = 'A car leaves town traveling 40 mph. 2 hours later a second car leaves the same town on the same road at 60 mph. How many hours after the second car leaves does it catch up?'
m_q = 'How many liters of a 25% acid solution must be mixed with 10 liters of a 50% acid solution to make a 35% solution?'
t_q = 'A car leaves town traveling 50 mph. 2 hours later a second car leaves the same town on the same road at 60 mph. How many hours after the second car leaves does it catch up?'
assert 45 * 2 + 55 * 2 == 200 and 60 * 4 == 40 * (4 + 2) and R(25, 100) * 15 + R(50, 100) * 10 == R(35, 100) * 25 and 60 * 10 == 50 * (10 + 2)
L.append(dict(id='a-10.7', sec='10.7', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.7', title='Mixtures and uniform motion', mins=12,
  goal='Set up and solve distance-rate-time problems and mixture problems.', book='10.7 Mixture Applications and Uniform Motion, p. 651',
  blocks=[
  text('Two families of problems, one habit', 'Motion problems and mixture problems both work best with a small table: one row for each thing, and columns for the quantities. Then write one equation that says how the rows relate.', pg=651),
  rule('Distance, rate and time', 'distance = rate \u00d7 time, or d = rt. If you know two of them you can find the third.', 'Two travelers going opposite directions: their distances ADD. A later traveler catching up: their distances are EQUAL.', pg=653),
  ex(o_q, steps_opp(45, 55, 2, 200), '55 mph', h='Example 1: opposite directions'),
  ex(c_q, steps_catch(40, 60, 2, 4), '4 hours', h='Example 2: catching up', lead='The first car has been driving longer. Add its head start to its time.'),
  rule('Mixtures', 'For each part, (amount) \u00d7 (strength) gives the amount of the pure ingredient. The pure amounts of the parts add up to the pure amount in the mixture.', 'Write percents as decimals: 25% is 0.25.'),
  ex(m_q, steps_mix(25, 50, 35, 10, 15), '15 liters', h='Example 3: a mixture'),
  mc(t_q, '10', [('12', 'counted the first car\u2019s time instead'), ('5/3', 'forgot the first car keeps driving'), ('12', 'used the wrong speed for the head start'), ('11', 'arithmetic slip')], 'Equal distances: 60x = 50(x + 2), so 10x = 100 and x = 10.', steps_catch(50, 60, 2, 10)),
  mistakes(('Using the total time for both travelers in a catch-up problem.', 'The traveler who left earlier has the extra head-start time.'),
           ('Using 25 instead of 0.25 in a mixture equation.', 'Convert percents to decimals before you multiply.'),
           ('Adding the percents.', 'You add the pure AMOUNTS, never the percents.')),
  recap('Use d = rt and build a small table.', 'Opposite directions: distances add. Catch-up: distances are equal.', 'Mixtures: strength \u00d7 amount adds up.', 'Check in the story.')]))

# ===================================================================== 10.8
i1 = ineq_text(3, 7, '>=', 22); i2 = ineq_text(-4, 8, '<=', -20); i3 = '2x + 3 > 5x \u2212 6'
T1 = sp.solveset(P(i1.replace('\u2265', '>=').split('>=')[0]) >= 22, x, S.Reals)
T2 = sp.solveset(-4 * x + 8 <= -20, x, S.Reals); T3 = sp.solveset(2 * x + 3 > 5 * x - 6, x, S.Reals)
assert T1 == Interval(5, oo) and T2 == Interval(7, oo) and T3 == Interval.open(-oo, 3)
tq = '\u22123x + 4 > 19'; Tt = sp.solveset(-3 * x + 4 > 19, x, S.Reals); assert Tt == Interval.open(-oo, -5)
L.append(dict(id='a-10.8', sec='10.8', group='Test 1: Chapter 10 and 17.1, 17.3', tag='10.8', title='Linear inequalities', mins=14,
  goal='Solve linear inequalities, graph them, write interval notation, and never forget the flip rule.', book='10.8 Linear Inequalities, p. 662',
  blocks=[
  text('Inequalities have many answers', 'An equation like x + 2 = 5 has one answer. An inequality like x + 2 > 5 is true for a whole range of numbers: everything bigger than 3. So the answer is a set of numbers, and we show it on a number line.', pg=662),
  visual('numberline', 'x \u2265 2: the closed dot means 2 is included, and the shading goes on forever to the right.', iv=to_iv(Interval(2, oo)), h='Picture the answer'),
  rule('Open or closed, parentheses or brackets', 'A square bracket [ ] (or a filled dot) includes the endpoint. A parenthesis ( ) (or an open dot) excludes it. < and > use parentheses; \u2264 and \u2265 use brackets.', pg=662),
  rule('Infinity always gets a parenthesis', '\u221e and \u2212\u221e are not numbers you can reach, so they never get a bracket. x \u2265 2 is [2, \u221e), not [2, \u221e].', pg=664),
  visual('flip', 'Multiplying by \u22121 flips the number line. 2 is to the left of 5, but \u22122 is to the right of \u22125. The order reverses.', h='Why the sign flips'),
  rule('The flip rule', 'Solve an inequality like an equation, with one extra rule: when you multiply or divide both sides by a NEGATIVE number, reverse the inequality sign. Adding or subtracting never changes it.', pg=669),
  ex(i1, steps_ineq_one(i1, 3, 7, '>=', 22, 5, '>=', T1), 'x \u2265 5, or [5, \u221e)', h='Example 1: no flip'),
  ex(i2, steps_ineq_one(i2, -4, 8, '<=', -20, 7, '>=', T2), 'x \u2265 7, or [7, \u221e)', h='Example 2: dividing by a negative'),
  ex(i3, steps_ineq_both(i3, 2, 3, 5, -6, '>', -3, 3, '<', T3), 'x < 3, or (\u2212\u221e, 3)', h='Example 3: x on both sides'),
  try_set(tq, Tt, [(sp.solveset(x > -5, x, S.Reals), 'forgot to reverse the sign when dividing by a negative'), (sp.solveset(x < 5, x, S.Reals), 'sign error moving the constant'), (sp.solveset(x <= -5, x, S.Reals), 'confused open and closed endpoint')], fmt_ineq,
          steps_ineq_one(tq, -3, 4, '>', 19, -5, '<', Tt), 'Subtract 4 to get \u22123x > 15, then divide by \u22123 and reverse the sign: x < \u22125.'),
  mc('Write x \u2264 \u22122 in interval notation.', '(\u2212\u221e, \u22122]', [('(\u2212\u221e, \u22122)', 'used a parenthesis for \u2264'), ('[\u2212\u221e, \u22122]', 'put a bracket on infinity'), ('[\u22122, \u221e)', 'pointed the wrong way')], '\u2264 includes \u22122, so use a bracket there. The set runs left forever, so \u2212\u221e gets a parenthesis.'),
  mistakes(('Forgetting to reverse the sign when dividing by a negative.', 'Whenever you divide or multiply by a negative, flip it. Then test a number.'),
           ('Bracket on infinity.', '\u221e and \u2212\u221e always get parentheses.'),
           ('Mixing up open and closed.', '< and > are open (parenthesis). \u2264 and \u2265 are closed (bracket).')),
  recap('Solve like an equation.', 'Multiply or divide by a negative: reverse the sign.', 'Brackets include the endpoint, parentheses exclude it, and infinity always gets a parenthesis.', 'Test one number inside and one outside to check.')]))

# ===================================================================== 17.1
c1 = '\u22127 < 2x + 1 \u2264 9'; Tc1 = parse_ineq(c1); assert Tc1 == Interval.Lopen(-4, 4)
c2 = '\u22125 < \u22122x + 3 \u2264 9'; Tc2 = parse_ineq(c2); assert Tc2 == Interval.Ropen(-3, 4)
a1 = '2x \u2212 3 > \u221211 and 2x + 2 \u2264 18'; Ta1 = parse_ineq(a1); assert Ta1 == Interval.Lopen(-4, 8)
o1 = '3x + 1 \u2264 \u22128 or x \u2212 2 > 5'; To1 = parse_ineq(o1); assert To1 == Union(Interval(-oo, -3), Interval.open(7, oo))
ta = 'x + 2 > 1 and 3x \u2264 12'; Tta = parse_ineq(ta); assert Tta == Interval.Lopen(-1, 4)
L.append(dict(id='a-17.1', sec='17.1', group='Test 1: Chapter 10 and 17.1, 17.3', tag='17.1', title='Compound inequalities', mins=14,
  goal='Solve and graph \u201cand,\u201d \u201cor,\u201d and chain inequalities.', book='17.1 Compound Inequalities, p. 1114',
  blocks=[
  text('Two inequalities at once', 'A compound inequality joins two inequalities with \u201cand\u201d or \u201cor.\u201d You solve each piece separately, then combine the answers. The only question is how to combine them.', pg=1114),
  rule('\u201cAnd\u201d means the overlap', 'The numbers must satisfy BOTH inequalities, so you keep only where the two answers overlap (the intersection).', pg=1114),
  rule('\u201cOr\u201d means everything in either', 'The numbers only need to satisfy AT LEAST ONE inequality, so you combine both answers (the union).', pg=1114),
  visual('numberline', 'x > 1 and x \u2264 5: only the overlap is shaded, which is (1, 5].', iv=to_iv(Interval.Lopen(1, 5)), h='\u201cAnd\u201d: the overlap'),
  visual('numberline', 'x < \u22121 or x \u2265 4: everything shaded in either piece, which is (\u2212\u221e, \u22121) \u222a [4, \u221e).', iv=to_iv(Union(Interval.open(-oo, -1), Interval(4, oo))), h='\u201cOr\u201d: both pieces'),
  ex(a1, steps_and(a1, '>', '<=', -4, 8, 2, 2, Ta1, fmt_ineq), '\u22124 < x \u2264 8, or (\u22124, 8]', h='Example 1: \u201cand\u201d'),
  ex(o1, steps_or(o1, '<=', '>', -3, 7, 3, 1, To1, fmt_ineq), 'x \u2264 \u22123 or x > 7, or (\u2212\u221e, \u22123] \u222a (7, \u221e)', h='Example 2: \u201cor\u201d'),
  rule('A chain is an \u201cand\u201d in disguise', 'a < expression < b means the expression is greater than a AND less than b. Solve it by doing every step to all three parts at once.', pg=1119),
  ex(c1, steps_chain(c1, 2, 1, -4, 4, '<', '<=', -7, 9, Tc1, fmt_ineq), '\u22124 < x \u2264 4, or (\u22124, 4]', h='Example 3: a chain'),
  ex(c2, steps_chain(c2, -2, 3, -3, 4, '<', '<=', 9, -5, Tc2, fmt_ineq), '\u22123 \u2264 x < 4, or [\u22123, 4)', h='Example 4: a chain with a negative divisor', lead='When you divide by a negative, BOTH signs reverse.'),
  try_set(ta, Tta, [(S.Reals, 'treated \u201cand\u201d like \u201cor\u201d'), (Interval(-1, 4), 'confused open and closed endpoints'), (Interval.open(-1, 4), 'confused open and closed endpoints'), (Interval.Lopen(-4, 1), 'wrong endpoint')], fmt_int,
          steps_and('x + 2 > 1 and 3x \u2264 12', '>', '<=', -1, 4, 1, 3, Tta, fmt_int), 'First: x > \u22121. Second: x \u2264 4. \u201cAnd\u201d keeps the overlap: (\u22121, 4].'),
  mistakes(('Treating \u201cand\u201d like \u201cor.\u201d', '\u201cAnd\u201d = overlap (one connected piece). \u201cOr\u201d = union (often two pieces).'),
           ('Dividing a chain by a negative and reversing only one sign.', 'Reverse BOTH signs, then rewrite with the smaller number on the left.'),
           ('Confusing open and closed endpoints.', 'Keep each sign with its own inequality piece.')),
  recap('\u201cAnd\u201d: the overlap. \u201cOr\u201d: the union.', 'A chain: do every step to all three parts.', 'A negative divisor reverses both signs.', 'Test a number inside and a number outside.')]))

# ===================================================================== 17.3 (absolute value, equations and inequalities)
e1 = '|2x \u2212 1| = 5'; Te1 = sp.solveset(sp.Eq(Abs(2 * x - 1), 5), x, S.Reals); assert Te1 == FiniteSet(-2, 3)
e2 = '|2x + 1| \u2212 4 < 7'; Te2 = parse_ineq(e2); assert Te2 == Interval.open(-6, 5)
e3 = '2|x \u2212 3| \u2265 10'; Te3 = parse_ineq(e3); assert Te3 == Union(Interval(-oo, -2), Interval(8, oo))
e4 = '|x + 2| < \u22123'; Te4 = parse_ineq(e4); assert Te4 == EmptySet
e5 = '|x \u2212 1| > 4'; Te5 = parse_ineq(e5); assert Te5 == Union(Interval.open(-oo, -3), Interval.open(5, oo))
abs_pre2 = pre_isolate('plus', -4, '|2x + 1|', '<', 11); abs_pre3 = pre_isolate('times', 2, '|x \u2212 3|', '>=', 5)
L.append(dict(id='a-17.3', sec='17.3', group='Test 1: Chapter 10 and 17.1, 17.3', tag='17.3', title='Absolute value equations and inequalities', mins=16,
  goal='Solve |expression| equations and inequalities, including the isolate-first and no-solution cases.', book='17.3 Absolute Value Equations, p. 1140, and 17.4 Absolute Value Inequalities, p. 1147',
  blocks=[
  text('Absolute value is distance from zero', 'The absolute value |x| is how far x is from 0 on the number line, so it is never negative. |3| = 3 and |\u22123| = 3.', 'That one idea tells you how to solve everything in this lesson.', pg=1147),
  visual('abs', '|x| < 3 means x is within 3 units of zero: between \u22123 and 3.', a=3, kind2='lt', h='Less than: inside'),
  visual('abs', '|x| > 3 means x is more than 3 units from zero: below \u22123 or above 3.', a=3, kind2='gt', h='Greater than: outside'),
  rule('The three rules (a > 0)', '|x| = a becomes x = \u2212a or x = a.', '|x| < a becomes \u2212a < x < a (an \u201cand\u201d, between).', '|x| > a becomes x < \u2212a or x > a (an \u201cor\u201d, outside).', pg=1148),
  rule('Isolate the absolute value first', 'Get the bars alone on one side before you split into cases. Add or subtract terms, then divide out any number multiplying the bars.', pg=1148),
  ex(e1, steps_abs_eq(e1, [], 2, -1, 5, -2, 3, Te1), 'x = \u22122 or x = 3', h='Example 1: an equation'),
  ex(e2, steps_abs_lt(e2, abs_pre2, 2, 1, 11, -6, 5, '<', Te2, fmt_ineq), '\u22126 < x < 5, or (\u22126, 5)', h='Example 2: less than, isolate first'),
  ex(e3, steps_abs_gt(e3, abs_pre3, 1, -3, 5, -2, 8, '>=', Te3, fmt_ineq), 'x \u2264 \u22122 or x \u2265 8, or (\u2212\u221e, \u22122] \u222a [8, \u221e)', h='Example 3: greater than, isolate first'),
  rule('Watch for a negative on the right side', 'An absolute value is never negative. So |expression| < a negative number has NO solution, and |expression| > a negative number is true for ALL real numbers.', pg=1149),
  ex(e4, steps_abs_special(e4, 'lt', Te4, fmt_ineq, 3), 'no solution', h='Example 4: a negative on the right'),
  try_set(e5, Te5, [(Interval.open(-3, 5), 'used \u201cand\u201d (between) instead of the outside'), (Union(Interval(-oo, -3), Interval(5, oo)), 'confused open and closed endpoints'), (Union(Interval.open(-oo, -5), Interval.open(3, oo)), 'sign error'), (Interval.open(5, oo), 'only solved one case')], fmt_ineq,
          steps_abs_gt(e5, [], 1, -1, 4, -3, 5, '>', Te5, fmt_ineq), 'Greater than means outside: x \u2212 1 < \u22124 or x \u2212 1 > 4, so x < \u22123 or x > 5.'),
  mistakes(('Using \u201cand\u201d for greater than.', 'Less than is between (one chain). Greater than is outside (two cases joined by \u201cor\u201d).'),
           ('Splitting before isolating the absolute value.', 'Always get |\u2026| alone first.'),
           ('Solving only one of the two cases.', 'Every absolute value equation or greater-than inequality has two cases.')),
  recap('|x| is distance from zero, so it is never negative.', '= gives two answers. < gives a chain between. > gives two outside pieces.', 'Isolate the absolute value first.', 'Negative on the right: < has no solution, > is all real numbers.')]))

json.dump(L, open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'lessons_algebra.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('lessons:', len(L), '| blocks:', sum(len(l['blocks']) for l in L), '| examples:', sum(b['t'] == 'example' for l in L for b in l['blocks']), '| checks:', sum(b['t'] == 'try' for l in L for b in l['blocks']))
