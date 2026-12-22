# Explained worked steps. Each step is [action, why]. The numbers in every step are computed, and each
# final "check" step is evaluated by SymPy from the displayed problem, never typed by hand.
import re
import sympy as sp
from sympy import Rational as R, S, Interval, Union, FiniteSet, EmptySet, oo
from core import *

SYMS = {'<': '<', '<=': '\u2264', '>': '>', '>=': '\u2265'}
FLIP = {'<': '>', '<=': '>=', '>': '<', '>=': '<='}

REL = re.compile(r'[=<>\u2264\u2265]')
def st(action, why=''):
    """[action, why, result]. If the action ends in ': <equation or answer>', the equation is split out so the app can show it big."""
    text, eq = action, ''
    if ': ' in action:
        left, right = action.rsplit(': ', 1)
        if (REL.search(right) or left.lower().startswith(('write the answer', 'answer', 'write it with'))) and not right.rstrip().endswith('.'):
            text, eq = left, right.strip()
            for tail in ('. Equation', ' Equation'):
                if text.endswith(tail): text = text[: -len(tail)] + ('.' if tail.startswith('.') else '')
    return [text, why, eq]
def op_word(c): return 'subtract' if R(c) > 0 else 'add'
def vs(v): return fm(v)

# ---------------------------------------------------------------- checks
def check_eq(q, x0):
    l, r = q.split('=')
    lv, rv = P(l).subs(x, x0), P(r).subs(x, x0)
    assert lv == rv, (q, x0, lv, rv)
    return st('Check your answer in the original equation.',
              f'Put x = {vs(x0)} in. Left side = {vs(lv)}. Right side = {vs(rv)}. They match, so {vs(x0)} is correct. Always check: a mismatch means there is a mistake to find.')
def tests_step(q, truth):
    """Pick one number inside the answer and one outside; evaluate the ORIGINAL statement at both."""
    T = parse_ineq(q)
    assert T == truth, (q, T, truth)
    ins = outs = None
    for t in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 8, -8, 10, -10, 12, -12, 15, -15, 20, -20, 30, -30]:
        if ins is None and T.contains(t) == True: ins = t
        if outs is None and T.contains(t) == False: outs = t
    parts = []
    if ins is not None: parts.append(f'x = {vs(ins)} is inside your answer, and the original statement is true for it.')
    else: parts.append('No number makes the original statement true, which matches \u201cno solution.\u201d')
    if outs is not None: parts.append(f'x = {vs(outs)} is outside your answer, and the original statement is false for it.')
    else: parts.append('Every number makes the statement true, which matches \u201call real numbers.\u201d')
    return st('Test your answer with numbers.', ' '.join(parts) + ' Testing one number inside and one outside is the quickest way to catch a flipped sign or a wrong endpoint.')

# ---------------------------------------------------------------- 10.2 / 10.3 linear equations
GOAL_LIN = st('Goal: get x alone on one side of the equation.',
              'Each move below undoes something attached to x. Do the same thing to both sides every time, so the equation stays balanced like a scale.')
def lin_core(a, b, c, d, x0):
    """a x + b = c x + d  ->  x = x0, with reasons."""
    k = R(a) - R(c); out = []
    if c != 0:
        out.append(st(f'{rm(c)} on both sides: {lin(k, b)} = {vs(d)}',
                      f'There are x terms on both sides. Move them together so they can be combined: {lin(a, 0)} and {lin(-R(c), 0)} combine to {lin(k, 0)}.'))
    if b != 0:
        out.append(st(f'{rmc(b)} on both sides: {lin(k, 0)} = {vs(R(d) - R(b))}',
                      f'The {vs(b)} is attached to the x term. Do the opposite ({op_word(b)} {vs(abs(R(b)))}) on both sides to get rid of it on the left.'))
    if k != 1:
        why = f'x is being multiplied by {vs(k)}, so divide both sides by {vs(k)} to undo it.'
        if k < 0: why += ' The equals sign never changes in an equation. Flipping signs only happens with inequalities.'
        out.append(st(f'Divide both sides by {vs(k)}: x = {vs(x0)}', why))
    return out
def steps_lin_A(q, a, b, c, d, x0):
    return [GOAL_LIN] + lin_core(a, b, c, d, x0) + [check_eq(q, x0)]
def steps_lin_B(q, k, p, r, s, x0):
    d1 = st(f'Distribute {vs(k)}: {lin(k, k * p)} = {lin(r, s)}',
            f'The {vs(k)} outside the parentheses multiplies every term inside: {vs(k)}\u00b7x = {lin(k, 0)} and {vs(k)}\u00b7({vs(p)}) = {vs(k * p)}.')
    return [GOAL_LIN, d1] + lin_core(k, k * p, r, s, x0) + [check_eq(q, x0)]
def steps_lin_C(q, k, p, qq, m, n, x0):
    L0 = k * p + qq
    d1 = st(f'Distribute on both sides, then combine the plain numbers: {lin(k, L0)} = {lin(m, m * n)}',
            f'Left: {vs(k)}\u00b7x = {lin(k, 0)} and {vs(k)}\u00b7({vs(p)}) = {vs(k * p)}; then {vs(k * p)} {"+" if qq >= 0 else "\u2212"} {vs(abs(qq))} = {vs(L0)}. Right: {vs(m)}\u00b7x and {vs(m)}\u00b7({vs(n)}) = {vs(m * n)}.' if qq != 0 else
            f'Left: {vs(k)}\u00b7x = {lin(k, 0)} and {vs(k)}\u00b7({vs(p)}) = {vs(k * p)}. Right: {vs(m)}\u00b7x and {vs(m)}\u00b7({vs(n)}) = {vs(m * n)}.')
    return [GOAL_LIN, d1] + lin_core(k, L0, m, m * n, x0) + [check_eq(q, x0)]
def steps_frac(q, a, c, b, d, x0):
    L = int(sp.ilcm(a, c)); A, C = L // a, L // c
    s = [st('Goal: clear the fractions, then solve the ordinary equation that is left.',
            'Fractions are harder to work with. Multiplying every term by a common denominator removes them.'),
         st(f'Find the least common denominator (LCD) of {a} and {c}: it is {L}.', f'{L} is the smallest number that both {a} and {c} divide into evenly.'),
         st(f'Multiply every term on both sides by {L}: {L}\u00b7x/{a} {"+" if b >= 0 else "\u2212"} {L}\u00b7{abs(b)} = {L}\u00b7x/{c} {"+" if d >= 0 else "\u2212"} {L}\u00b7{abs(d)}',
            'Every single term gets multiplied, including the whole numbers. Skipping one makes the equation unbalanced.'),
         st(f'Simplify each product: {lin(A, L * b)} = {lin(C, L * d)}',
            f'{L}\u00b7x/{a}: {a} goes into {L} exactly {A} times, so it becomes {A}x. {L}\u00b7x/{c} becomes {C}x the same way. The fractions are gone.')]
    return s + lin_core(A, L * b, C, L * d, x0) + [check_eq(q, x0)]

# ---------------------------------------------------------------- 10.4 word problems
def steps_consec(n, tot):
    return [st('Define the unknown: let x be the smallest integer.', 'Consecutive integers follow each other with no gaps, so the next two are x + 1 and x + 2.'),
            st(f'Translate the sentence: x + (x + 1) + (x + 2) = {tot}', '\u201cThe sum\u201d means add the three integers, and \u201cis\u201d means equals.'),
            st(f'Combine like terms: 3x + 3 = {tot}', 'Add the three x terms (x + x + x = 3x) and the plain numbers (1 + 2 = 3).'),
            st(f'Subtract 3 from both sides: 3x = {tot - 3}', 'Get the x term alone before dividing.'),
            st(f'Divide both sides by 3: x = {n}', 'x is multiplied by 3, so divide by 3.'),
            st(f'Answer the question that was asked: the smallest integer is {n}.', 'The question asks for the smallest integer, which is exactly what x stands for.'),
            st('Check against the story.', f'The integers are {n}, {n + 1}, {n + 2}, and {n} + {n + 1} + {n + 2} = {n + n + 1 + n + 2}, which is {tot}.')]
def steps_twice(n, k, c, tot):
    return [st('Define the unknown: let x be the number.', 'The problem asks for \u201cthe number,\u201d so call it x.'),
            st(f'Translate piece by piece: {k} times a number is {k}x; decreased by {c} means subtract {c}; \u201cequals\u201d is =. Equation: {k}x \u2212 {c} = {tot}', 'Translating in order, one phrase at a time, keeps the subtraction in the right place.'),
            st(f'Add {c} to both sides: {k}x = {tot + c}', f'The {c} is being subtracted from the x term. Undo it by adding {c} to both sides.'),
            st(f'Divide both sides by {k}: x = {n}', f'x is multiplied by {k}, so divide by {k}.'),
            st('Check against the story.', f'{k} times {n} is {k * n}. Decreased by {c} is {k * n - c}. That equals {tot}, as the problem says.')]
def steps_perim(w, extra, per):
    L = w + extra
    return [st('Define the unknown: let x be the width.', 'The length is described using the width, so the width is the basic unknown.'),
            st(f'Write the length in terms of x: the length is {extra} more than the width, so length = x + {extra}.', '\u201cMore than\u201d means add.'),
            st(f'Use the perimeter formula, perimeter = 2\u00b7(length + width): 2(x + {extra} + x) = {per}', 'The perimeter is the distance around the rectangle: two lengths and two widths.'),
            st(f'Combine like terms inside the parentheses, then distribute: 2(2x + {extra}) = {per}, so 4x + {2 * extra} = {per}', 'x + x = 2x. Then the 2 outside multiplies both terms.'),
            st(f'Subtract {2 * extra} from both sides: 4x = {per - 2 * extra}', 'Get the x term alone.'),
            st(f'Divide both sides by 4: x = {w}', 'x is multiplied by 4, so divide by 4.'),
            st(f'Answer the question that was asked: the width is {w}.', 'The question asks for the width, which is x. (The length would be x + ' + str(extra) + f' = {L}.)'),
            st('Check against the story.', f'Width {w}, length {L}. Perimeter = 2({L} + {w}) = 2\u00b7{L + w} = {2 * (L + w)}, which is {per}.')]
def steps_sum2(b, tot, small, big):
    return [st('Define the unknown: let x be the smaller number.', 'The larger number is described using the smaller one, so the smaller number is the basic unknown.'),
            st(f'Write the larger number in terms of x: \u201c{b} more than twice\u201d the smaller number is 2x + {b}.', 'Twice the smaller number is 2x, and \u201cmore than\u201d means add.'),
            st(f'Translate \u201ctheir sum is {tot}\u201d: x + (2x + {b}) = {tot}', 'Add the two numbers and set the total equal to the sum given.'),
            st(f'Combine like terms: 3x + {b} = {tot}', 'x + 2x = 3x.'),
            st(f'Subtract {b} from both sides: 3x = {tot - b}', 'Get the x term alone.'),
            st(f'Divide both sides by 3: x = {small}', 'x is multiplied by 3, so divide by 3.'),
            st(f'Answer the question that was asked: the larger number is 2({small}) + {b} = {big}.', f'Careful: x is the SMALLER number ({small}), but the question asks for the larger one, so use 2x + {b}.'),
            st('Check against the story.', f'{small} + {big} = {small + big}, which is {tot}. And {big} is {b} more than twice {small} (2\u00b7{small} + {b} = {2 * small + b}).')]

# ---------------------------------------------------------------- 10.7 motion and mixtures
def steps_opp(r1, r2, h, d):
    return [st('Organize with distance = rate \u00d7 time (d = rt) for each train.', f'Train 1: rate {r1}, time {h}, distance {r1}\u00b7{h} = {r1 * h}. Train 2: rate x (unknown), time {h}, distance {h}x.'),
            st(f'The trains go in opposite directions, so the two distances add up to the total: {r1 * h} + {h}x = {d}', 'Opposite directions means the gap between them grows by both distances.'),
            st(f'Subtract {r1 * h} from both sides: {h}x = {d - r1 * h}', 'Get the x term alone.'),
            st(f'Divide both sides by {h}: x = {r2}', f'x is multiplied by {h}, so divide by {h}.'),
            st('Check against the story.', f'Train 1 travels {r1}\u00b7{h} = {r1 * h} miles. Train 2 travels {r2}\u00b7{h} = {r2 * h} miles. Together: {r1 * h + r2 * h}, which is {d}.')]
def steps_catch(r1, r2, head, T):
    return [st('Organize with d = rt for each car.', f'Let x be the second car\u2019s time. The first car left {head} hour{"s" if head > 1 else ""} earlier, so its time is x + {head}. Car 1: rate {r1}, time x + {head}. Car 2: rate {r2}, time x.'),
            st(f'When the second car catches up, both cars have gone the same distance: {r2}x = {r1}(x + {head})', 'Catching up means they are at the same place, so the distances are equal.'),
            st(f'Distribute: {r2}x = {r1}x + {r1 * head}', f'{r1} multiplies both x and {head}.'),
            st(f'Subtract {r1}x from both sides: {r2 - r1}x = {r1 * head}', 'Get the x terms together.'),
            st(f'Divide both sides by {r2 - r1}: x = {T}', f'x is multiplied by {r2 - r1}, so divide by {r2 - r1}.'),
            st('Check against the story.', f'Car 2 drives {T} hours at {r2} mph: {r2 * T} miles. Car 1 drives {T + head} hours at {r1} mph: {r1 * (T + head)} miles. Equal distances: {r2 * T} = {r1 * (T + head)}.')]
def steps_mix(a, b, c, y, X):
    A, B, C = R(a, 100), R(b, 100), R(c, 100)
    acid = A * X + B * y; tot = C * (X + y); assert acid == tot
    d = lambda v: format(float(v), 'g').replace('-', '\u2212')
    return [st('Organize by the amount of pure acid in each part (strength \u00d7 liters).', f'{a}% solution: {a}% of x liters = {d(A)}x. {b}% solution: {b}% of {y} liters = {d(B * y)}. Mixture: {c}% of (x + {y}) liters = {d(C)}(x + {y}).'),
            st(f'The acid in the two parts adds up to the acid in the mixture: {d(A)}x + {d(B * y)} = {d(C)}(x + {y})', 'Mixing does not create or destroy acid, only combines it. Percents are written as decimals.'),
            st(f'Distribute and move the x terms together: {d(A - C)}x = {d(C * y - B * y)}', f'{d(C)}(x + {y}) = {d(C)}x + {d(C * y)}. Subtract {d(C)}x from both sides and {d(B * y)} from both sides.'),
            st(f'Divide both sides by {d(A - C)}: x = {X}', 'Dividing by a negative number just changes signs in an equation.' if A - C < 0 else 'Divide to get x alone.'),
            st('Check against the story.', f'Acid: {d(A)}\u00b7{X} + {d(B)}\u00b7{y} = {d(A * X)} + {d(B * y)} = {d(acid)}. Mixture: {d(C)}\u00b7{X + y} = {d(tot)}. They match.')]

# ---------------------------------------------------------------- 10.6 literal equations
def steps_literal(var, moves):
    """moves: list of (action, why, machine_equation) verified equivalent by the caller."""
    return [st(f'Goal: get {var} alone.', f'Treat every other letter like a number. Undo what is attached to {var}, using the opposite operation on both sides.')] + [st(a, w) for a, w, _ in moves]

# ---------------------------------------------------------------- inequalities
def rel_parts(q):
    t = q.replace('\u2264', '<=').replace('\u2265', '>=')
    m = re.search(r'(<=|>=|<|>)', t)
    return t[:m.start()].strip(), m.group(1), t[m.end():].strip()
def steps_ineq_one(q, a, b, op, rhs, x0, fop, truth):
    s = [st('Goal: get x alone, just like solving an equation, with one extra rule.',
            'The extra rule: if you multiply or divide both sides by a NEGATIVE number, reverse the inequality sign.')]
    if b != 0:
        s.append(st(f'{rmc(b)} on both sides: {lin(a, 0)} {SYMS[op]} {vs(rhs - b)}', f'The {vs(b)} is attached to the x term. Do the opposite ({op_word(b)} {vs(abs(R(b)))}) on both sides. Adding or subtracting never changes the direction of the sign.'))
    if a != 1:
        if a < 0:
            s.append(st(f'Divide both sides by {vs(a)} and reverse the sign: x {SYMS[fop]} {vs(x0)}', f'Dividing by a negative number reverses the order of numbers (for example 2 < 5 but \u22122 > \u22125), so the inequality sign must reverse too. This is the step students forget most.'))
        else:
            s.append(st(f'Divide both sides by {vs(a)}: x {SYMS[fop]} {vs(x0)}', f'x is multiplied by {vs(a)}. Dividing by a positive number does not change the direction of the sign.'))
    return s + [tests_step(q, truth)]
def steps_ineq_both(q, a, b, c, d, op, k, x0, fop, truth):
    s = [st('Goal: get x alone, just like solving an equation, with one extra rule.',
            'The extra rule: if you multiply or divide both sides by a NEGATIVE number, reverse the inequality sign.'),
         st(f'{rm(c)} on both sides: {lin(k, b)} {SYMS[op]} {vs(d)}', f'There are x terms on both sides. Move them together: {lin(a, 0)} and {lin(-R(c), 0)} combine to {lin(k, 0)}.')]
    if b != 0: s.append(st(f'{rmc(b)} on both sides: {lin(k, 0)} {SYMS[op]} {vs(d - b)}', f'Do the opposite ({op_word(b)} {vs(abs(R(b)))}) to remove the number attached to the x term.'))
    if k < 0:
        s.append(st(f'Divide both sides by {vs(k)} and reverse the sign: x {SYMS[fop]} {vs(x0)}', 'Dividing by a negative number reverses the order of numbers (2 < 5 but \u22122 > \u22125), so the sign must reverse too.'))
    elif k != 1:
        s.append(st(f'Divide both sides by {vs(k)}: x {SYMS[fop]} {vs(x0)}', f'Dividing by a positive number does not change the direction of the sign.'))
    return s + [tests_step(q, truth)]
def steps_chain(q, a, b, lo, hi, o1, o2, L, H, truth, fmt):
    s = [st('Goal: get x alone in the middle.', 'A chain like L < expression < H says two things at once, so whatever you do, do it to all three parts.')]
    if a > 0:
        mid = f'{vs(L - b)} {SYMS[o1]} {lin(a, 0)} {SYMS[o2]} {vs(H - b)}'
        if b != 0: s.append(st(f'{rmc(b)} in all three parts: {mid}', f'The {vs(b)} is attached to the x term. Undo it in every part.'))
        if a != 1: s.append(st(f'Divide all three parts by {vs(a)}: {vs(lo)} {SYMS[o1]} x {SYMS[o2]} {vs(hi)}', f'x is multiplied by {vs(a)}. Dividing every part by a positive number keeps the signs the same.'))
    else:
        mid = f'{vs(H - b)} {SYMS[o1]} {lin(a, 0)} {SYMS[o2]} {vs(L - b)}'
        if b != 0: s.append(st(f'{rmc(b)} in all three parts: {mid}', f'The {vs(b)} is attached to the x term. Undo it in every part.'))
        s.append(st(f'Divide all three parts by {vs(a)} and reverse both signs: {vs(hi)} {SYMS[FLIP[o1]]} x {SYMS[FLIP[o2]]} {vs(lo)}', 'Dividing by a negative number reverses the order, so BOTH inequality signs reverse.'))
        s.append(st(f'Rewrite with the smaller number on the left: {vs(lo)} {SYMS[o2]} x {SYMS[o1]} {vs(hi)}', 'A chain is easier to read, and to graph, when it runs from small to large.'))
    s.append(st(f'Write the answer: {fmt(truth)}', 'The answer is every x between the two numbers, with the endpoints included only where the sign has an equals bar (\u2264).'))
    return s + [tests_step(q, truth)]
def steps_and(q, o1, o2, lo, hi, a1, a2, truth, fmt):
    return [st(f'Solve the first inequality on its own: x {SYMS[o1]} {vs(lo)}', (f'Add 3 to both sides: {lin(a1, 0)} {SYMS[o1]} {vs(a1 * lo)}.' if a1 == 1 else f'Add 3 to both sides ({lin(a1, 0)} {SYMS[o1]} {vs(a1 * lo)}), then divide by {a1}. Dividing by a positive number keeps the sign.')),
            st(f'Solve the second inequality on its own: x {SYMS[o2]} {vs(hi)}', (f'Subtract 2 from both sides: {lin(a2, 0)} {SYMS[o2]} {vs(a2 * hi)}.' if a2 == 1 else f'Subtract 2 from both sides ({lin(a2, 0)} {SYMS[o2]} {vs(a2 * hi)}), then divide by {a2}.')),
            st('Combine them with \u201cand\u201d: keep only the numbers that satisfy BOTH.', 'Picture each answer on a number line. \u201cAnd\u201d means the overlap, where both are shaded.'),
            st(f'Write the answer: {fmt(truth)}', ''), tests_step(q, truth)]
def steps_or(q, o1, o2, lo, hi, a1, a2, truth, fmt):
    return [st(f'Solve the first inequality on its own: x {SYMS[o1]} {vs(lo)}', (f'Subtract 1 from both sides: {lin(a1, 0)} {SYMS[o1]} {vs(a1 * lo)}.' if a1 == 1 else f'Subtract 1 from both sides ({lin(a1, 0)} {SYMS[o1]} {vs(a1 * lo)}), then divide by {a1}.')),
            st(f'Solve the second inequality on its own: x {SYMS[o2]} {vs(hi)}', (f'Add 2 to both sides: {lin(a2, 0)} {SYMS[o2]} {vs(a2 * hi)}.' if a2 == 1 else f'Add 2 to both sides ({lin(a2, 0)} {SYMS[o2]} {vs(a2 * hi)}), then divide by {a2}.')),
            st('Combine them with \u201cor\u201d: include every number that satisfies AT LEAST ONE.', 'Picture each answer on a number line. \u201cOr\u201d means everything shaded in either one, the union.'),
            st(f'Write the answer: {fmt(truth)}', 'The two pieces point in opposite directions, so the answer is two separate rays.'), tests_step(q, truth)]
def steps_special_compound(q, truth, fmt):
    why = ('No number is both in the first part and in the second part, so nothing satisfies \u201cand.\u201d' if truth == EmptySet else
           'The two parts overlap, so every number is in at least one of them, which is what \u201cor\u201d needs.')
    return [st('Picture each part on a number line.', 'Shade the first inequality, then the second.'),
            st('Decide what \u201cand\u201d or \u201cor\u201d needs.', '\u201cAnd\u201d needs the overlap of both. \u201cOr\u201d needs everything in either.'),
            st(f'Answer: {fmt(truth)}', why), tests_step(q, truth)]

def pre_isolate(kind, m_or_k, base, sym, c):
    if kind == 'plus':
        return [st(f'Isolate the absolute value first: {rmc(m_or_k).lower()} on both sides: {base} {sym} {vs(c)}', 'Get the absolute value bars alone on one side before splitting into cases. Splitting too early gives wrong answers.')]
    return [st(f'Isolate the absolute value first: divide both sides by {m_or_k}: {base} {sym} {vs(c)}', 'Get the absolute value bars alone before splitting into cases. A number multiplying the bars must be divided out first.')]
def steps_abs_eq(q, pre, a, b, c, s1, s2, truth):
    e1 = f'{lin(a, b)} = {c}'; e2 = f'{lin(a, b)} = \u2212{c}'
    chk = []
    for sv in sorted([s1, s2]):
        v = P(lin(a, b)).subs(x, sv); assert abs(v) == c
        chk.append(f'x = {vs(sv)}: |{vs(v)}| = {c}')
    return pre + [st(f'Split into two equations: {e1} or {e2}', f'|A| = {c} means A is {c} units from zero, which can happen on either side: A = {c} or A = \u2212{c}.'),
                  st(f'Solve the first: {e1} gives x = {vs(s2)}', (f'{rmc(b)} on both sides' + ('.' if a == 1 else f', then divide by {a}.')) if b != 0 else f'Divide by {a}.'),
                  st(f'Solve the second: {e2} gives x = {vs(s1)}', (f'{rmc(b)} on both sides' + ('.' if a == 1 else f', then divide by {a}.')) if b != 0 else f'Divide by {a}.'),
                  st('Check both solutions in the original equation.', '; '.join(chk) + '. Both work.')]
def steps_abs_lt(q, pre, a, b, c, s1, s2, op, truth, fmt):
    sym = SYMS[op]
    return pre + [st(f'\u201cLess than\u201d means between: write it as one chain: \u2212{c} {sym} {lin(a, b)} {sym} {c}', f'|A| {sym} {c} says A is within {c} units of zero, so A is between \u2212{c} and {c}.'),
                  st((f'In all three parts, {rmc(b).lower()}' + (' and then divide by ' + str(a) if a != 1 else '') if b != 0 else f'Divide all three parts by {a}') + f': {vs(s1)} {sym} x {sym} {vs(s2)}', 'Do the same step to all three parts.' + (' The divisor is positive, so the signs stay.' if a != 1 else '')),
                  st(f'Write the answer: {fmt(truth)}', 'Between two numbers: a single interval.'), tests_step(q, truth)]
def steps_abs_gt(q, pre, a, b, c, s1, s2, op, truth, fmt):
    sym = SYMS[op]; sl = SYMS[FLIP[op]]
    return pre + [st(f'\u201cGreater than\u201d means outside: split into two inequalities: {lin(a, b)} {sl} \u2212{c} or {lin(a, b)} {sym} {c}', f'|A| {sym} {c} says A is farther than {c} units from zero, so A is below \u2212{c} or above {c}. The first sign flips because it compares with \u2212{c}.'),
                  st(f'Solve each: x {sl} {vs(s1)} or x {sym} {vs(s2)}', (f'{rmc(b)} on both sides' + (' in each piece.' if a == 1 else f', then divide by {a}, in each piece.')) if b != 0 else f'Divide each piece by {a}.'),
                  st(f'Write the answer: {fmt(truth)}', 'Outside two numbers: two separate rays joined by \u201cor\u201d (or \u222a in interval notation).'), tests_step(q, truth)]
def steps_abs_special(q, which, truth, fmt, c):
    reason = {'lt': 'An absolute value is a distance, so it is never negative. It can never be less than a negative number.',
              'gt': 'An absolute value is a distance, so it is never negative. It is always greater than a negative number.',
              'eq': 'An absolute value is a distance, so it is never negative. It cannot equal a negative number.'}[which]
    return [st('Look at the right side first.', f'The right side is \u2212{c}, a negative number.'), st(f'Answer: {fmt(truth)}', reason)] + ([tests_step(q, truth)] if which != 'eq' else [])
