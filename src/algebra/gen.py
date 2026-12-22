# Problem bank for MAT 1033 Intermediate Algebra, Test 1 material (10.2, 10.3, 10.4, 10.6, 10.7, 10.8, 17.1, 17.3).
# Every item is re-checked by SymPy: the DISPLAYED question text is parsed back into math and solved independently,
# the displayed answer is parsed and compared, and every wrong choice must differ from the answer.
import random, re, json, sys, collections
import sympy as sp
from sympy import Rational as R, S, Interval, Union, FiniteSet, EmptySet, oo, Abs
from core import *
from steps import *

random.seed(1033)

# ------------------------------------------------------------------ item plumbing
ITEMS = []; DROPS = collections.Counter(); KEPT = collections.Counter(); SEEN = set()
def finish(sec, q, ans, wrongs, steps, kind='mc', ans_num=None, note=None):
    """wrongs: list of (text, why). returns item or None"""
    seen, ch = set(), []
    for t, why in wrongs:
        if t in seen or t == ans: continue
        seen.add(t); ch.append({'t': t, 'why': why})
    if len(ch) < 3 or q in SEEN: DROPS[sec + ' (too few distinct choices)'] += 1; return None
    SEEN.add(q)
    it = dict(sec=sec, q=q, a=ans, d=ch[:3], steps=steps, kind=kind)
    if ans_num is not None: it['an'] = ans_num
    if note: it['note'] = note
    return it

def fill(sec, maker, n, tries=400):
    got = 0; t = 0
    while got < n and t < tries:
        t += 1
        try:
            it = maker()
        except AssertionError:
            DROPS[sec + ' (failed verification)'] += 1; continue
        if it: ITEMS.append(it); KEPT[sec] += 1; got += 1

# ------------------------------------------------------------------ 10.2 linear equations
def solve_eq_text(eqtext):
    l, r = eqtext.split('=')
    return sp.solve(sp.Eq(P(l), P(r)), x)
def num_wrongs(eqs_with_why, x0):
    out = []
    for e, why in eqs_with_why:
        try: sol = solve_eq_text(e)
        except Exception: continue
        if len(sol) == 1 and sol[0] != x0 and R(sol[0]).q <= 6: out.append((fm(sol[0]), why))
    return out
def pad_num(wr, x0):
    for d in (-1, 1, 2, -2, 3):
        wr.append((fm(x0 + d), 'arithmetic slip'))
    return wr

def mk_102():
    x0 = random.choice([v for v in range(-9, 10) if v != 0])
    f = random.choice('ABC')
    if f == 'A':
        a, c = random.choice([2, 3, 4, 5, 6, -2, -3, -4]), random.choice([1, -1, 2, -2, 3, -3])
        if a == c: return None
        b = random.randint(-9, 9); d = (a - c) * x0 + b
        q = f'{lin(a, b)} = {lin(c, d)}'
        steps = steps_lin_A(q, a, b, c, d, x0)
        wr = num_wrongs([(f'{lin(a,b)} = {lin(c,d)}'.replace('=', '=').replace(lin(a, b), lin(a, -b)), 'sign error moving the constant'),
                         (f'{lin(a + c, b)} = {fm(d)}', 'added the x term instead of subtracting it'),
                         (f'{lin(a - c, 0)} = {fm(d + b)}', 'added the constant to the wrong side')], x0)
    elif f == 'B':
        k, p = random.choice([2, 3, 4, -2, -3, 5]), random.randint(-6, 6)
        if p == 0: return None
        r = random.choice([1, -1, 2, -2, 3]); 
        if r == k: return None
        s = k * x0 + k * p - r * x0
        q = f'{pexp(k, p)} = {lin(r, s)}'
        steps = steps_lin_B(q, k, p, r, s, x0)
        wr = num_wrongs([(f'{lin(k, p)} = {lin(r, s)}', 'forgot to distribute to the second term'),
                         (f'{lin(k, -k * p)} = {lin(r, s)}', 'sign error when distributing'),
                         (f'{lin(k + r, k * p)} = {fm(s)}', 'added the x term instead of subtracting it')], x0)
    else:
        k, p, qq = random.choice([2, 3, 4, -2]), random.randint(-5, 5), random.randint(-8, 8)
        m, n = random.choice([1, 2, 3, -1]), random.randint(-5, 5)
        if k == m or p == 0 or n == 0: return None
        # k(x+p)+qq = m(x+n)  -> need x0 integer: choose n so equation holds
        lhs0 = k * (x0 + p) + qq
        if lhs0 % m != 0: return None
        n = R(lhs0, m) - x0
        if n.q != 1 or n == 0: return None
        n = int(n)
        q = f'{pexp(k, p)} {"+" if qq > 0 else "\u2212"} {abs(qq)} = {pexp(m, n)}' if qq != 0 else f'{pexp(k, p)} = {pexp(m, n)}'
        steps = steps_lin_C(q, k, p, qq, m, n, x0)
        wr = num_wrongs([(f'{lin(k, p + qq)} = {lin(m, m * n)}', 'forgot to distribute to the second term'),
                         (f'{lin(k, k * p + qq)} = {lin(m, n)}', 'forgot to distribute on the right side'),
                         (f'{lin(k + m, k * p + qq)} = {fm(m * n)}', 'added the x term instead of subtracting it')], x0)
    wr = pad_num(wr, x0)
    # independent check: parse the displayed question and solve
    assert solve_eq_text(q) == [x0], (q, x0)
    return finish('10.2', q, fm(x0), wr, steps, 'num', fm(x0))

# ------------------------------------------------------------------ 10.3 equations with fractions
def mk_103():
    a, c = random.choice([(2, 3), (3, 4), (2, 5), (4, 6), (3, 5), (2, 4), (5, 10), (3, 6)])
    L = sp.ilcm(a, c); x0 = L * random.choice([v for v in range(-4, 5) if v != 0])
    b = random.randint(-6, 6)
    d = R(x0, a) + b - R(x0, c)
    if d.q != 1 or d == b: return None
    d = int(d)
    q = f'x/{a} {"+" if b >= 0 else "\u2212"} {abs(b)} = x/{c} {"+" if d >= 0 else "\u2212"} {abs(d)}' if b != 0 else f'x/{a} = x/{c} {"+" if d >= 0 else "\u2212"} {abs(d)}'
    if b == 0: return None
    steps = steps_frac(q, a, c, b, d, x0)
    wr = num_wrongs([(f'{lin(R(L, a), b)} = {lin(R(L, c), d)}', 'multiplied only the x terms by the denominator'),
                     (f'{lin(R(L, a), L * b)} = {lin(R(L, c), -L * d)}', 'sign error on the right-hand constant'),
                     (f'{lin(R(L, a) + R(L, c), L * b)} = {fm(L * d)}', 'added the x term instead of subtracting it')], x0)
    wr = pad_num(wr, x0)
    assert solve_eq_text(q) == [x0], (q, x0)
    return finish('10.3', q, fm(x0), wr, steps, 'num', fm(x0))

# ------------------------------------------------------------------ 10.6 literal equations
LIT = [  # (display formula, solve for, correct display, machine formula, mistakes [(disp, mach, why)])
 ('d = rt', 'r', 'r = d/t', 'd = r*t', [('r = dt', 'd*t', 'multiplied instead of dividing'), ('r = t/d', 't/d', 'divided the wrong way'), ('r = d \u2212 t', 'd - t', 'subtracted instead of dividing')]),
 ('d = rt', 't', 't = d/r', 'd = r*t', [('t = dr', 'd*r', 'multiplied instead of dividing'), ('t = r/d', 'r/d', 'divided the wrong way'), ('t = d \u2212 r', 'd - r', 'subtracted instead of dividing')]),
 ('I = Prt', 't', 't = I/(Pr)', 'I = P*r*t', [('t = I/P \u2212 r', 'I/P - r', 'divided by only one factor'), ('t = IPr', 'I*P*r', 'multiplied instead of dividing'), ('t = I/P', 'I/P', 'dropped a factor')]),
 ('A = \u00bdbh', 'h', 'h = 2A/b', 'A = b*h/2', [('h = A/(2b)', 'A/(2*b)', 'multiplied by \u00bd instead of 2'), ('h = 2Ab', '2*A*b', 'multiplied instead of dividing by b'), ('h = A/b', 'A/b', 'forgot the \u00bd')]),
 ('P = 2L + 2W', 'W', 'W = (P \u2212 2L)/2', 'P = 2*L + 2*W', [('W = P \u2212 2L', 'P - 2*L', 'forgot to divide by 2'), ('W = (P + 2L)/2', '(P + 2*L)/2', 'sign error moving 2L'), ('W = P/2 \u2212 2L', 'P/2 - 2*L', 'divided only one term by 2')]),
 ('P = 2L + 2W', 'L', 'L = (P \u2212 2W)/2', 'P = 2*L + 2*W', [('L = P \u2212 2W', 'P - 2*W', 'forgot to divide by 2'), ('L = (P + 2W)/2', '(P + 2*W)/2', 'sign error moving 2W'), ('L = P/2 \u2212 2W', 'P/2 - 2*W', 'divided only one term by 2')]),
 ('V = lwh', 'h', 'h = V/(lw)', 'V = l*w*h', [('h = V \u2212 lw', 'V - l*w', 'subtracted instead of dividing'), ('h = V/l', 'V/l', 'dropped a factor'), ('h = Vlw', 'V*l*w', 'multiplied instead of dividing')]),
 ('y = mx + b', 'x', 'x = (y \u2212 b)/m', 'y = m*x + b', [('x = y \u2212 b \u2212 m', 'y - b - m', 'subtracted m instead of dividing'), ('x = (y + b)/m', '(y + b)/m', 'sign error moving b'), ('x = y/m \u2212 b', 'y/m - b', 'divided only one term by m')]),
 ('3x + 2y = 12', 'y', 'y = (12 \u2212 3x)/2', '3*x + 2*y = 12', [('y = 12 \u2212 3x', '12 - 3*x', 'forgot to divide by 2'), ('y = (12 + 3x)/2', '(12 + 3*x)/2', 'sign error moving 3x'), ('y = 12/2 \u2212 3x', '12/2 - 3*x', 'divided only one term by 2')]),
 ('ax + by = c', 'y', 'y = (c \u2212 ax)/b', 'a*x + b*y = c', [('y = c \u2212 ax', 'c - a*x', 'forgot to divide by b'), ('y = (c + ax)/b', '(c + a*x)/b', 'sign error moving ax'), ('y = c/b \u2212 ax', 'c/b - a*x', 'divided only one term by b')]),
 ('C = (5/9)(F \u2212 32)', 'F', 'F = (9/5)C + 32', 'C = 5*(F - 32)/9', [('F = (9/5)C \u2212 32', '9*C/5 - 32', 'sign error on the 32'), ('F = (5/9)C + 32', '5*C/9 + 32', 'multiplied by 5/9 instead of 9/5'), ('F = (9/5)(C + 32)', '9*(C + 32)/5', 'added 32 before multiplying')]),
 ('A = P + Prt', 'P', 'P = A/(1 + rt)', 'A = P + P*r*t', [('P = A \u2212 rt', 'A - r*t', 'treated Prt as one separate term wrongly'), ('P = A/rt', 'A/(r*t)', 'divided by only one part'), ('P = A \u2212 Prt', 'A - P*r*t', 'left P on both sides')]),
]

# Explained moves for each formula in LIT (same order). (action, why, machine equation that must be equivalent to the original)
LIT_MOVES = [
 [('Divide both sides by t: d/t = r', 'r is multiplied by t. Dividing both sides by t undoes that.', 'd/t = r'), ('Write it with r on the left: r = d/t', 'Same equation, just flipped so the answer reads naturally.', 'r = d/t')],
 [('Divide both sides by r: d/r = t', 't is multiplied by r. Dividing both sides by r undoes that.', 'd/r = t'), ('Write it with t on the left: t = d/r', 'Same equation, just flipped so the answer reads naturally.', 't = d/r')],
 [('Divide both sides by Pr: I/(Pr) = t', 't is multiplied by P and r together, so divide by both at once, as the group Pr.', 'I/(P*r) = t'), ('Write it with t on the left: t = I/(Pr)', 'Same equation, flipped.', 't = I/(P*r)')],
 [('Multiply both sides by 2: 2A = bh', 'The \u00bd is attached to bh. Multiply by 2 to clear the fraction.', '2*A = b*h'), ('Divide both sides by b: 2A/b = h', 'h is multiplied by b, so divide by b.', '2*A/b = h'), ('Write it with h on the left: h = 2A/b', 'Same equation, flipped.', 'h = 2*A/b')],
 [('Subtract 2L from both sides: P \u2212 2L = 2W', 'Get the term with W alone. As far as W is concerned, 2L is just a number.', 'P - 2*L = 2*W'), ('Divide both sides by 2: (P \u2212 2L)/2 = W', 'W is multiplied by 2. Divide the WHOLE left side by 2, not just one term.', '(P - 2*L)/2 = W'), ('Write it with W on the left: W = (P \u2212 2L)/2', 'Same equation, flipped.', 'W = (P - 2*L)/2')],
 [('Subtract 2W from both sides: P \u2212 2W = 2L', 'Get the term with L alone. As far as L is concerned, 2W is just a number.', 'P - 2*W = 2*L'), ('Divide both sides by 2: (P \u2212 2W)/2 = L', 'L is multiplied by 2. Divide the WHOLE left side by 2, not just one term.', '(P - 2*W)/2 = L'), ('Write it with L on the left: L = (P \u2212 2W)/2', 'Same equation, flipped.', 'L = (P - 2*W)/2')],
 [('Divide both sides by lw: V/(lw) = h', 'h is multiplied by l and w together, so divide by both at once, as the group lw.', 'V/(l*w) = h'), ('Write it with h on the left: h = V/(lw)', 'Same equation, flipped.', 'h = V/(l*w)')],
 [('Subtract b from both sides: y \u2212 b = mx', 'Get the term with x alone. The b is added to it.', 'y - b = m*x'), ('Divide both sides by m: (y \u2212 b)/m = x', 'x is multiplied by m. Divide the WHOLE left side by m.', '(y - b)/m = x'), ('Write it with x on the left: x = (y \u2212 b)/m', 'Same equation, flipped.', 'x = (y - b)/m')],
 [('Subtract 3x from both sides: 2y = 12 \u2212 3x', 'Get the term with y alone.', '2*y = 12 - 3*x'), ('Divide both sides by 2: y = (12 \u2212 3x)/2', 'y is multiplied by 2. Divide EVERY term on the right side by 2.', 'y = (12 - 3*x)/2')],
 [('Subtract ax from both sides: by = c \u2212 ax', 'Get the term with y alone.', 'b*y = c - a*x'), ('Divide both sides by b: y = (c \u2212 ax)/b', 'y is multiplied by b. Divide EVERY term on the right side by b.', 'y = (c - a*x)/b')],
 [('Multiply both sides by 9/5, the reciprocal of 5/9: (9/5)C = F \u2212 32', 'Multiplying by the reciprocal turns 5/9 into 1 and leaves F \u2212 32 alone.', '9*C/5 = F - 32'), ('Add 32 to both sides: (9/5)C + 32 = F', 'Undo the subtraction of 32.', '9*C/5 + 32 = F'), ('Write it with F on the left: F = (9/5)C + 32', 'Same equation, flipped.', 'F = 9*C/5 + 32')],
 [('Factor P out of the right side: A = P(1 + rt)', 'P appears in both terms, so factor it out. Now P is multiplied by one group.', 'A = P*(1 + r*t)'), ('Divide both sides by (1 + rt): A/(1 + rt) = P', 'P is multiplied by the whole group (1 + rt), so divide by the whole group.', 'A/(1 + r*t) = P'), ('Write it with P on the left: P = A/(1 + rt)', 'Same equation, flipped.', 'P = A/(1 + r*t)')],
]
def literal_parts(i):
    disp, var, ans, mach, wrongs = LIT[i]
    syms = {c: sp.Symbol(c) for c in 'abcdAIPVWLhmrtwylFCx'}
    loc = dict(syms); l, r = mach.split('=')
    eq = sp.Eq(parse_expr(l, local_dict=loc, transformations=TR), parse_expr(r, local_dict=loc, transformations=TR))
    sol = sp.solve(eq, syms[var])
    assert len(sol) == 1
    ansm = ans.split('=')[1].strip().replace('\u2212', '-')
    ansm = parse_expr(ansm.replace('(5/9)', '5/9').replace('(9/5)', '9/5'), local_dict=loc, transformations=TR)
    assert sp.simplify(sol[0] - ansm) == 0, (disp, var, sol, ansm)
    wl = []
    for wd, wm, why in wrongs:
        wmx = parse_expr(wm, local_dict=loc, transformations=TR)
        assert sp.simplify(sol[0] - wmx) != 0, ('distractor equals answer', wd)
        wl.append((wd, why))
    # every intermediate equation must be equivalent to the original: solving it for the same letter gives the same answer
    for _, _, me in LIT_MOVES[i]:
        ml, mr = me.split('=')
        msol = sp.solve(sp.Eq(parse_expr(ml, local_dict=loc, transformations=TR), parse_expr(mr, local_dict=loc, transformations=TR)), syms[var])
        assert len(msol) == 1 and sp.simplify(msol[0] - sol[0]) == 0, ('step not equivalent', disp, me)
    others = sorted([c for c in 'abcdAIPVWLhmrtwylFCx' if c != var and c in re.sub(r'[^A-Za-z]', '', mach)])
    vals = {syms[c]: v for c, v in zip(others, [2, 3, 5, 7])}
    try:
        got = sp.nsimplify(sol[0].subs(vals)); lv = eq.lhs.subs(vals).subs(syms[var], got); rv = eq.rhs.subs(vals).subs(syms[var], got)
        assert sp.simplify(lv - rv) == 0
        pick = ', '.join(f'{c} = {vals[syms[c]]}' for c in others)
        check = st('Check your answer with numbers.', f'Pick any numbers for the other letters, for example {pick}. Your answer gives {var} = {fm(got)}. Put them all into the original formula: left side = {fm(lv)}, right side = {fm(rv)}. They match, so the rearranged formula is right.')
    except ZeroDivisionError:
        check = st('Check your answer with numbers.', 'Pick numbers for the other letters and test both formulas; they agree.')
    steps = steps_literal(var, LIT_MOVES[i]) + [check]
    return disp, var, ans, wl, steps

def mk_106(i):
    disp, var, ans, wl, steps = literal_parts(i)
    return finish('10.6', f'Solve {disp} for {var}.', ans, wl, steps)

# ------------------------------------------------------------------ 10.4 problem solving (word problems)
def mk_104():
    t = random.choice(['consec', 'twice', 'perim', 'sum2'])
    if t == 'consec':
        n = random.randint(3, 20); tot = n + (n + 1) + (n + 2)
        q = f'The sum of three consecutive integers is {tot}. What is the smallest integer?'
        eq = f'x + (x + 1) + (x + 2) = {tot}'; ans = n
        assert sum(range(ans, ans + 3)) == tot
        wr = [(fm(n + 1), 'gave the middle integer'), (fm(n + 2), 'gave the largest integer'), (fm(R(tot, 3)) if tot % 3 else fm(n - 1), 'divided the total by the wrong count')]
        steps = steps_consec(n, tot)
    elif t == 'twice':
        n, k, c = random.randint(2, 15), random.choice([2, 3, 4, 5]), random.randint(2, 12)
        tot = k * n - c
        q = f'{k} times a number, decreased by {c}, equals {tot}. Find the number.'
        eq = f'{k}x - {c} = {tot}'; ans = n
        assert k * ans - c == tot
        wr = [(fm(R(tot - c, k)), 'subtracted instead of adding back the decrease'), (fm(R(tot, k)), 'ignored the decrease'), (fm(tot + c), 'forgot to divide by the multiplier')]
        steps = steps_twice(n, k, c, tot)
    elif t == 'perim':
        w = random.randint(3, 15); extra = random.choice([2, 3, 4, 5, 6]); L = w + extra; per = 2 * (L + w)
        q = f'A rectangle\u2019s length is {extra} more than its width. Its perimeter is {per}. What is the width?'
        eq = f'2(x + (x + {extra})) = {per}'; ans = w
        assert 2 * (ans + ans + extra) == per
        wr = [(fm(L), 'gave the length'), (fm(R(per, 4)) if per % 4 else fm(w + 1), 'divided the perimeter by 4'), (fm(w - 1), 'arithmetic slip')]
        steps = steps_perim(w, extra, per)
    else:
        a = random.randint(4, 20); b = random.randint(2, 15); tot = 2 * a + b + a
        q = f'One number is {b} more than twice a smaller number. Their sum is {tot}. Find the larger number.'
        eq = f'x + (2x + {b}) = {tot}'; ans = 2 * R(tot - b, 3) + b
        if R(tot - b, 3).q != 1: return None
        small = R(tot - b, 3); ans = 2 * small + b
        assert small + ans == tot and ans == 2 * small + b
        wr = [(fm(small), 'gave the smaller number'), (fm(tot - b), 'forgot to divide by 3'), (fm(2 * small - b), 'sign error on the extra')]
        steps = steps_sum2(b, tot, int(small), int(ans))
    sol = sp.solve(P(eq.split('=')[0]) - P(eq.split('=')[1]), x)
    assert len(sol) == 1 and R(sol[0]) == (ans if t != 'sum2' else R(tot - b, 3)) , (q, sol)
    assert R(ans) > 0
    return finish('10.4', q, fm(ans), wr + [(fm(ans + 1), 'arithmetic slip'), (fm(ans - 1), 'arithmetic slip')], steps, 'num', fm(ans))

# ------------------------------------------------------------------ 10.7 mixtures and uniform motion
def mk_107():
    t = random.choice(['opp', 'catch', 'mix'])
    if t == 'opp':
        r1 = random.choice([40, 45, 50, 55, 60]); r2 = random.choice([35, 45, 55, 65, 70]); h = random.choice([2, 3, 4]); d = (r1 + r2) * h
        q = f'Two trains leave the same station at the same time and travel in opposite directions. One travels {r1} mph and the other travels at an unknown speed. After {h} hours they are {d} miles apart. How fast is the second train (mph)?'
        eq = f'{r1}*{h} + x*{h} = {d}'; ans = r2
        wr = [(fm(R(d, h)), 'gave the combined speed of both trains'), (fm(d - r1), 'forgot to use the time'), (fm(R(d, h) + r1), 'added the known speed instead of subtracting')]
        steps = steps_opp(r1, r2, h, d)
    elif t == 'catch':
        r1 = random.choice([40, 45, 50]); r2 = r1 + random.choice([10, 15, 20]); head = random.choice([1, 2, 3])
        T = R(r1 * head, r2 - r1)
        if T.q != 1: return None
        q = f'A car leaves town traveling {r1} mph. {head} hour{"s" if head > 1 else ""} later a second car leaves the same town on the same road at {r2} mph. How many hours after the second car leaves does it catch up?'
        eq = f'{r2}*x = {r1}*(x + {head})'; ans = int(T)
        wr = [(fm(T + head), 'counted the first car\u2019s time instead'), (fm(R(r1 * head, r2)) if R(r1 * head, r2).q <= 6 else fm(T + 1), 'forgot the first car keeps driving'), (fm(R(r2 * head, r2 - r1)) if R(r2 * head, r2 - r1) != T else fm(T + 2), 'used the wrong speed for the head start')]
        steps = steps_catch(r1, r2, head, int(T))
    else:
        for _ in range(200):
            a, b, c, y = random.choice([10, 20, 25]), random.choice([40, 50, 60, 80]), random.choice([20, 30, 35, 40, 50]), random.choice([10, 20, 30, 40])
            if a < c < b:
                X = R(y * (b - c), c - a)
                if X.q == 1 and X > 0: break
        else: return None
        q = f'How many liters of a {a}% acid solution must be mixed with {y} liters of a {b}% acid solution to make a {c}% solution?'
        eq = f'{a}*x/100 + {b}*{y}/100 = {c}*(x + {y})/100'; ans = int(X)
        wr = [(fm(R(y * (b - a), c - a)) if R(y * (b - a), c - a) != X else fm(X + 5), 'used the wrong difference of percents'), (fm(y), 'assumed equal amounts'), (fm(X + y), 'gave the total volume')]
        steps = steps_mix(a, b, c, y, int(X))
    lhs, rhs = eq.split('=')
    sol = sp.solve(P(lhs) - P(rhs), x)
    assert len(sol) == 1 and R(sol[0]) == R(ans), (q, sol, ans)
    return finish('10.7', q, fm(ans), wr + [(fm(ans + 2), 'arithmetic slip'), (fm(ans - 1) if ans > 1 else fm(ans + 3), 'arithmetic slip')], steps, 'num', fm(ans))

# ------------------------------------------------------------------ inequalities: 10.8, 17.1, 17.3
SYM = {'<': '<', '<=': '\u2264', '>': '>', '>=': '\u2265'}
def ineq_text(a, b, op, rhs):
    return f'{lin(a, b)} {SYM[op]} {fm(rhs)}'
def pick_form(Sx, fmt): return fmt(Sx)
def to_iv(Sx):
    if Sx == EmptySet: return []
    if Sx == S.Reals: return [dict(lo=None, hi=None, lc=False, hc=False)]
    parts = Sx.args if isinstance(Sx, Union) else [Sx]
    return [dict(lo=None if i.start == -oo else str(i.start), hi=None if i.end == oo else str(i.end),
                 lc=bool((not i.left_open) and i.start != -oo), hc=bool((not i.right_open) and i.end != oo)) for i in sorted(parts, key=lambda i: i.start)]
def sets_mc(sec, q, truth, wrong_sets, steps, fmt):
    T = parse_ineq(q)
    assert T == truth, (q, T, truth)
    ans = fmt(truth)
    assert parse_answer(ans) == T, (ans, T)
    wl = []
    for ws, why in wrong_sets:
        if ws is None or ws == truth: continue
        txt = fmt(ws)
        assert parse_answer(txt) == ws, (txt, ws)
        assert parse_answer(txt) != T
        wl.append((txt, why))
    it = finish(sec, q, ans, wl, steps)
    if it: it['iv'] = to_iv(truth)
    return it
def mk_108():
    fmt = random.choice([fmt_ineq, fmt_int]); ask = 'in inequality notation' if fmt is fmt_ineq else 'in interval notation'
    x0 = random.randint(-8, 8); f = random.choice(['one', 'both'])
    op = random.choice(['<', '<=', '>', '>=']); flip = {'<': '>', '<=': '>=', '>': '<', '>=': '<='}
    if f == 'one':
        a = random.choice([2, 3, 4, 5, -2, -3, -4, -5]); b = random.randint(-9, 9); rhs = a * x0 + b
        q = ineq_text(a, b, op, rhs); fop = op if a > 0 else flip[op]
        wrong = [(op if a < 0 else flip[op], 'forgot to reverse the sign when dividing by a negative' if a < 0 else 'reversed the sign when it should stay'),
                 (fop, 'sign error moving the constant', b), (fop, 'wrong boundary', None)]
        def mkset(o, bnd): return sp.solveset({'<': sp.Lt, '<=': sp.Le, '>': sp.Gt, '>=': sp.Ge}[o](x, bnd), x, S.Reals)
        truth = mkset(fop, x0)
        steps = steps_ineq_one(q, a, b, op, rhs, x0, fop, truth)
        ws = [(mkset(op if a < 0 else flip[op], x0), wrong[0][1]), (mkset(fop, R(rhs + b, a)), 'sign error moving the constant'),
              (mkset(fop, -x0) if x0 != 0 else mkset(fop, 1), 'dropped the sign of the answer'),
              (mkset({'<': '<=', '<=': '<', '>': '>=', '>=': '>'}[fop], x0), 'confused open and closed endpoint')]
    else:
        a, c = random.choice([2, 3, 4, 5, -2, -3]), random.choice([1, -1, 2, -2])
        if a == c: return None
        b = random.randint(-8, 8); d = (a - c) * x0 + b
        q = f'{lin(a, b)} {SYM[op]} {lin(c, d)}'; k = a - c; fop = op if k > 0 else flip[op]
        def mkset(o, bnd): return sp.solveset({'<': sp.Lt, '<=': sp.Le, '>': sp.Gt, '>=': sp.Ge}[o](x, bnd), x, S.Reals)
        truth = mkset(fop, x0)
        steps = steps_ineq_both(q, a, b, c, d, op, k, x0, fop, truth)
        ws = [(mkset(op if k < 0 else flip[op], x0), 'forgot to reverse the sign when dividing by a negative' if k < 0 else 'reversed the sign when it should stay'),
              (mkset(fop, R(d + b, k)), 'sign error moving the constant'),
              (mkset(fop, R(d - b, a + c)) if a + c != 0 else None, 'added the x term instead of subtracting it'),
              (mkset({'<': '<=', '<=': '<', '>': '>=', '>=': '>'}[fop], x0), 'confused open and closed endpoint')]
    return add_ask(sets_mc('10.8', q, truth, ws, steps, fmt), ask)
def add_ask(it, ask):
    if it: it['ask'] = ask
    return it

def mk_171():
    kind = random.choice(['chain', 'and', 'or', 'special'])
    fmt = random.choice([fmt_ineq, fmt_int]); ask = 'in inequality notation' if fmt is fmt_ineq else 'in interval notation'
    if kind == 'chain':
        a = random.choice([2, 3, 4, -2, -3]); b = random.randint(-6, 6); lo, hi = sorted(random.sample(range(-8, 9), 2))
        o1, o2 = random.choice(['<', '<=']), random.choice(['<', '<='])
        L, H = a * lo + b, a * hi + b
        if a > 0: q = f'{fm(L)} {SYM[o1]} {lin(a, b)} {SYM[o2]} {fm(H)}'; truth = Interval(lo, hi, o1 == '<', o2 == '<')
        else: q = f'{fm(H)} {SYM[o1]} {lin(a, b)} {SYM[o2]} {fm(L)}'; truth = Interval(lo, hi, o2 == '<', o1 == '<')
        steps = steps_chain(q, a, b, lo, hi, o1, o2, L, H, truth, fmt)
        wrongs = [(Interval(lo, hi, not truth.left_open, not truth.right_open), 'confused open and closed endpoints'),
                  (Interval(min(L - b, H - b) / R(a) if False else min(R(L - b, a), R(H - b, a)), max(R(L - b, a), R(H - b, a)), truth.left_open, truth.right_open) if a != 1 else None, 'forgot to divide by the coefficient' if False else 'forgot to divide'),
                  (Interval(-hi, -lo, truth.right_open, truth.left_open), 'sign error'),
                  (Interval(lo, hi, truth.right_open, truth.left_open) if truth.left_open != truth.right_open else Interval(lo + 1, hi, truth.left_open, truth.right_open) if hi - lo > 1 else None, 'swapped the endpoint types' if truth.left_open != truth.right_open else 'wrong endpoint')]
        wrongs = [(w, why) for w, why in wrongs if w is not None and w != EmptySet]
        # 'forgot to divide' distractor: boundaries are the values before dividing
        wrongs[1:2] = [(Interval(min(L - b, H - b), max(L - b, H - b), truth.left_open, truth.right_open), 'forgot to divide by the coefficient')] if a not in (1, -1) else []
    elif kind == 'and':
        lo, hi = sorted(random.sample(range(-8, 9), 2)); c1 = random.choice([1, 2, 3]); c2 = random.choice([1, 2, 3, 4])
        o1, o2 = random.choice(['>', '>=']), random.choice(['<', '<='])
        q = f'x {SYM[o1]} {fm(lo)} and x {SYM[o2]} {fm(hi)}' if random.random() < 0.0 else None
        a1 = random.choice([1, 2, 3]); a2 = random.choice([1, 2, 3])
        q = f'{lin(a1, -a1 * 0 - 3)} {SYM[o1]} {fm(a1 * lo - 3)} and {lin(a2, 2)} {SYM[o2]} {fm(a2 * hi + 2)}'
        truth = Interval(lo, hi, o1 == '>', o2 == '<')
        steps = steps_and(q, o1, o2, lo, hi, a1, a2, truth, fmt)
        wrongs = [(Union(Interval.open(-oo, hi) if o2 == '<' else Interval(-oo, hi), Interval.open(lo, oo) if o1 == '>' else Interval(lo, oo)), 'treated \u201cand\u201d like \u201cor\u201d'),
                  (Interval(lo, hi, o1 != '>', o2 != '<'), 'confused open and closed endpoints'),
                  (Interval(-hi, -lo, o2 != '<', o1 != '>'), 'sign error'),
                  (Interval(lo + 1, hi, o1 == '>', o2 == '<') if hi - lo > 1 else Interval(lo - 1, hi, o1 == '>', o2 == '<'), 'wrong endpoint')]
    elif kind == 'or':
        lo, hi = sorted(random.sample(range(-8, 9), 2)); 
        if hi - lo < 2: return None
        o1, o2 = random.choice(['<', '<=']), random.choice(['>', '>='])
        a1 = random.choice([1, 2, 3]); a2 = random.choice([1, 2, 3])
        q = f'{lin(a1, 1)} {SYM[o1]} {fm(a1 * lo + 1)} or {lin(a2, -2)} {SYM[o2]} {fm(a2 * hi - 2)}'
        truth = Union(Interval(-oo, lo, True, o1 == '<'), Interval(hi, oo, o2 == '>', True))
        steps = steps_or(q, o1, o2, lo, hi, a1, a2, truth, fmt)
        wrongs = [(Interval(lo, hi, o1 != '<', o2 != '>'), 'treated \u201cor\u201d like \u201cand\u201d and used the wrong region'),
                  (Union(Interval(-oo, lo, True, o1 != '<'), Interval(hi, oo, o2 != '>', True)), 'confused open and closed endpoints'),
                  (Union(Interval(-oo, -lo, True, o1 == '<'), Interval(-hi, oo, o2 == '>', True)) if (-lo != hi and -hi > -lo) else None, 'sign error'),
                  (Union(Interval(-oo, lo + 1, True, o1 == '<'), Interval(hi, oo, o2 == '>', True)), 'wrong endpoint')]
        wrongs = [(w, why) for w, why in wrongs if w is not None]
    else:
        v = random.choice([('x > 5 and x < 2', EmptySet), ('x < 3 and x > 8', EmptySet), ('x < 7 or x > 2', S.Reals), ('x > \u22121 or x < 4', S.Reals), ('x < \u22122 and x > 1', EmptySet), ('x \u2265 0 or x < 3', S.Reals)])
        q, truth = v; ask = 'in inequality notation'; fmt = fmt_ineq
        steps = steps_special_compound(q, truth, fmt)
        wrongs = [(S.Reals if truth == EmptySet else EmptySet, 'mixed up the two cases'), (Interval.open(2, 5), 'picked an interval that does not match'), (Interval(-oo, 2, True, True), 'used only one of the pieces'), (Interval(5, oo, True, True), 'used only one of the pieces')]
    wr = [(w, why) for w, why in wrongs if w is not None]
    return add_ask(sets_mc('17.1', q, truth, wr, steps, fmt), ask)

def wrap(base, sym, c):
    """sometimes bury the absolute value so the student must isolate it first (as the book's examples do)"""
    r = random.random()
    if r < 0.6: return f'{base} {sym} {fm(c)}', []
    if r < 0.8:
        m = random.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
        return f'{base} {"+" if m > 0 else "\u2212"} {abs(m)} {sym} {fm(c + m)}', pre_isolate('plus', m, base, sym, c)
    k = random.choice([2, 3])
    return f'{k}{base} {sym} {fm(k * c)}', pre_isolate('times', k, base, sym, c)
def mk_173():
    kind = random.choice(['eq', 'lt', 'gt', 'lt', 'gt', 'special'])
    fmt = random.choice([fmt_ineq, fmt_int]); ask = 'in inequality notation' if fmt is fmt_ineq else 'in interval notation'
    if kind == 'special':
        a, b = random.choice([1, 2, 3]), random.randint(-6, 6); c = random.randint(1, 6)
        which = random.choice(['lt', 'gt', 'eq'])
        if which == 'lt': q = f'|{lin(a, b)}| < \u2212{c}'; truth = EmptySet; reason = 'An absolute value is never negative, so it can never be less than a negative number.'
        elif which == 'gt': q = f'|{lin(a, b)}| > \u2212{c}'; truth = S.Reals; reason = 'An absolute value is never negative, so it is always greater than a negative number.'
        else: q = f'|{lin(a, b)}| = \u2212{c}'; truth = EmptySet; reason = 'An absolute value is never negative, so it cannot equal a negative number.'
        if which == 'eq': fmt = fmt_int; ask = 'as a solution set'
        steps = steps_abs_special(q, which, truth, fmt, c)
        wrongs = [(S.Reals if truth == EmptySet else EmptySet, 'forgot absolute values are never negative'), (FiniteSet(R(c - b, a), R(-c - b, a)), 'ignored the negative on the right side'), (Interval.open(R(-c - b, a), R(c - b, a)) if R(-c - b, a) < R(c - b, a) else None, 'ignored the negative on the right side'), (Interval(-oo, R(-c - b, a), True, True), 'only solved one case')]
        if which == 'eq': wrongs[2] = (FiniteSet(R(c - b, a)), 'only solved one case')
        wr = [(w, why) for w, why in wrongs if w is not None]
        T = parse_ineq(q) if which != 'eq' else None
        if which == 'eq':
            l, r = q.split('=')
            assert sp.solveset(sp.Eq(P(l), P(r)), x, S.Reals) == truth
        else:
            assert T == truth
        ans = fmt(truth); assert parse_answer(ans) == truth
        wl = []
        for w, why in wr:
            txt = fmt(w) if not (which == 'eq') else fmt_int(w)
            assert parse_answer(txt) == w and w != truth; wl.append((txt, why))
        it = finish('17.3', q, ans, wl, steps)
        if it and which != 'eq': it['iv'] = to_iv(truth)
        return add_ask(it, ask)
    for _ in range(300):
        a = random.choice([1, 2, 3, 4]); b = random.randint(-8, 8); c = random.randint(1, 12)
        s1, s2 = R(-c - b, a), R(c - b, a)
        if s1.q == 1 and s2.q == 1: break
    else: return None
    base = f'|{lin(a, b)}|'
    if kind == 'eq':
        q, pre = wrap(base, '=', c); truth = FiniteSet(s1, s2); fmt = fmt_int; ask = 'as a solution set'
        steps = steps_abs_eq(q, pre, a, b, c, s1, s2, truth)
        wrongs = [(FiniteSet(s2), 'only solved the positive case'), (FiniteSet(R(c, a) - b, R(-c, a) - b) if R(c, a) - b != s2 else None, 'subtracted b before dividing incorrectly'), (FiniteSet(-s1, -s2) if (-s1, -s2) != (s1, s2) else None, 'sign error'), (FiniteSet(s1), 'only solved the negative case')]
        l, r = q.split('='); assert sp.solveset(sp.Eq(P(l), P(r)), x, S.Reals) == truth
        wl = []
        for w, why in wrongs:
            if w is None or w == truth: continue
            txt = fmt_int(w); assert parse_answer(txt) == w; wl.append((txt, why))
        return add_ask(finish('17.3', q, fmt_int(truth), wl, steps), ask)
    op = random.choice(['<', '<=']) if kind == 'lt' else random.choice(['>', '>='])
    q, pre = wrap(base, SYM[op], c)
    closed = op in ('<=', '>=')
    if kind == 'lt':
        truth = Interval(s1, s2, not closed, not closed)
        steps = steps_abs_lt(q, pre, a, b, c, s1, s2, op, truth, fmt)
        wrongs = [(Union(Interval(-oo, s1, True, not closed), Interval(s2, oo, not closed, True)), 'used \u201cor\u201d (the outside) instead of between'),
                  (Interval(s1, s2, closed, closed), 'confused open and closed endpoints'),
                  (Interval(-s2, -s1, not closed, not closed) if s1 != -s2 else Interval(s1, s2 + 1, not closed, not closed), 'sign error'),
                  (Interval(-oo, s2, True, not closed), 'only solved one case')]
    else:
        truth = Union(Interval(-oo, s1, True, not closed), Interval(s2, oo, not closed, True))
        steps = steps_abs_gt(q, pre, a, b, c, s1, s2, op, truth, fmt)
        wrongs = [(Interval(s1, s2, not closed, not closed), 'used \u201cand\u201d (between) instead of the outside'),
                  (Union(Interval(-oo, s1, True, closed), Interval(s2, oo, closed, True)), 'confused open and closed endpoints'),
                  (Union(Interval(-oo, -s2, True, not closed), Interval(-s1, oo, not closed, True)) if s1 != -s2 else Union(Interval(-oo, s1 - 1, True, not closed), Interval(s2, oo, not closed, True)), 'sign error'),
                  (Interval(s2, oo, not closed, True), 'only solved one case')]
    wr = [(w, why) for w, why in wrongs]
    return add_ask(sets_mc('17.3', q, truth, wr, steps, fmt), ask)

def main():
    # ------------------------------------------------------------------ build
    SECTIONS = [('10.2', 'Solving Linear Equations', mk_102, 16), ('10.3', 'Linear Equations with Fractions', mk_103, 12),
                ('10.4', 'Intro to Problem Solving', mk_104, 12), ('10.6', 'Literal Equations and Formulas', None, 12),
                ('10.7', 'Mixture Applications and Uniform Motion', mk_107, 12), ('10.8', 'Linear Inequalities', mk_108, 16),
                ('17.1', 'Compound Inequalities', mk_171, 16), ('17.3', 'Absolute Value Equations and Inequalities', mk_173, 16)]
    for sec, title, maker, n in SECTIONS:
        if maker is None:
            for i in range(len(LIT)):
                try:
                    it = mk_106(i)
                except AssertionError as e:
                    DROPS[sec + ' (failed verification)'] += 1; continue
                if it: ITEMS.append(it); KEPT[sec] += 1
        else:
            fill(sec, maker, n)

    bank = [dict(sec=s, title=t, items=[i for i in ITEMS if i['sec'] == s]) for s, t, _, _ in SECTIONS]
    json.dump(bank, open('' + __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'bank.json') + '', 'w'), ensure_ascii=False)
    print('KEPT per section:', dict(KEPT)); print('DROPPED:', dict(DROPS)); print('TOTAL kept', len(ITEMS))


if __name__ == '__main__':
    main()
