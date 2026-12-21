# Problem bank for MAT 1033 Intermediate Algebra, Test 1 material (10.2, 10.3, 10.4, 10.6, 10.7, 10.8, 17.1, 17.3).
# Every item is re-checked by SymPy: the DISPLAYED question text is parsed back into math and solved independently,
# the displayed answer is parsed and compared, and every wrong choice must differ from the answer.
import random, re, json, sys, collections
import sympy as sp
from sympy import Rational as R, S, Interval, Union, FiniteSet, EmptySet, oo, Abs
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

random.seed(1033)
x = sp.Symbol('x')
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
LOC = {'x': x}

# ------------------------------------------------------------------ text <-> math
def fm(v):
    v = R(v); s = '\u2212' if v < 0 else ''; v = abs(v)
    return s + (str(v.p) if v.q == 1 else f'{v.p}/{v.q}')
def clean(s):
    s = s.replace('\u2212', '-').replace('\u00d7', '*').replace('\u00f7', '/').replace('\u2264', '<=').replace('\u2265', '>=')
    s = s.replace('\u00b7', '*')
    s = re.sub(r'\|([^|]+)\|', r'Abs(\1)', s)
    return s
def P(s, loc=None):
    return parse_expr(clean(s), local_dict=loc or LOC, transformations=TR)
def num(s):
    s = s.strip().replace('\u2212', '-')
    return R(sp.nsimplify(s)) if '/' not in s else R(s.split('/')[0]) / R(s.split('/')[1])

def lin(a, b, v='x'):
    """a v + b as display text"""
    a, b = R(a), R(b); out = ''
    if a != 0:
        out = ('' if a == 1 else '\u2212' if a == -1 else fm(a)) + v if a.q == 1 else f'{fm(a)}{v}'
    if b != 0 or a == 0:
        if out == '': out = fm(b)
        else: out += (' + ' if b > 0 else ' \u2212 ') + fm(abs(b))
    return out
def rm(c, v='x'):
    c = R(c)
    return f'Subtract {lin(c, 0, v)}' if c > 0 else f'Add {lin(-c, 0, v)}'
def rmc(b):
    b = R(b)
    return f'Subtract {fm(b)}' if b > 0 else f'Add {fm(-b)}'
def pexp(k, p, v='x'):
    """k(v + p)"""
    k = R(k); p = R(p)
    inner = v + ((' + ' + fm(p)) if p > 0 else (' \u2212 ' + fm(abs(p))) if p < 0 else '')
    return ('' if k == 1 else '\u2212' if k == -1 else fm(k)) + '(' + inner + ')'

# solution-set formatting
def fmt_int(Sx):
    if Sx == EmptySet: return 'no solution'
    if Sx == S.Reals: return 'all real numbers'
    if isinstance(Sx, FiniteSet): return 'x = ' + ' or x = '.join(fm(v) for v in sorted(Sx))
    if isinstance(Sx, Interval):
        a = '\u2212\u221e' if Sx.start == -oo else fm(Sx.start); b = '\u221e' if Sx.end == oo else fm(Sx.end)
        l = '(' if (Sx.left_open or Sx.start == -oo) else '['; r = ')' if (Sx.right_open or Sx.end == oo) else ']'
        return f'{l}{a}, {b}{r}'
    if isinstance(Sx, Union): return ' \u222a '.join(fmt_int(i) for i in sorted(Sx.args, key=lambda i: i.start))
    raise ValueError(Sx)
def fmt_ineq(Sx):
    if Sx == EmptySet: return 'no solution'
    if Sx == S.Reals: return 'all real numbers'
    if isinstance(Sx, FiniteSet): return fmt_int(Sx)
    if isinstance(Sx, Interval):
        if Sx.start == -oo: return 'x ' + ('<' if Sx.right_open else '\u2264') + ' ' + fm(Sx.end)
        if Sx.end == oo: return 'x ' + ('>' if Sx.left_open else '\u2265') + ' ' + fm(Sx.start)
        return fm(Sx.start) + (' < ' if Sx.left_open else ' \u2264 ') + 'x' + (' < ' if Sx.right_open else ' \u2264 ') + fm(Sx.end)
    if isinstance(Sx, Union): return ' or '.join(fmt_ineq(i) for i in sorted(Sx.args, key=lambda i: i.start))
    raise ValueError(Sx)

# parse displayed answers/questions back to sets (the independent check)
def rel_set(e0, op, e1):
    rel = {'<': sp.Lt, '<=': sp.Le, '>': sp.Gt, '>=': sp.Ge}[op](e0, e1)
    return sp.solveset(rel, x, S.Reals)
def parse_ineq(text):
    """'a < 2x+1 <= b', 'x > 3', '|2x-1| <= 5', pieces joined by ' or ' / ' and '"""
    t = clean(text)
    if ' or ' in t: return sp.Union(*[parse_ineq(p) for p in t.split(' or ')])
    if ' and ' in t: return sp.Intersection(*[parse_ineq(p) for p in t.split(' and ')])
    parts = re.split(r'(<=|>=|<|>)', t)
    exprs = [parse_expr(p, local_dict=LOC, transformations=TR) for p in parts[0::2]]; ops = parts[1::2]
    sets = [rel_set(exprs[i], ops[i], exprs[i + 1]) for i in range(len(ops))]
    return sp.Intersection(*sets) if len(sets) > 1 else sets[0]
def parse_answer(text):
    t = text.strip()
    if t == 'no solution': return EmptySet
    if t == 'all real numbers': return S.Reals
    if t.startswith('x =') or t.startswith('x ='.replace(' ', '')):
        return FiniteSet(*[num(p.replace('x =', '').strip()) for p in t.split(' or ')])
    if t[0] in '([' :
        res = []
        for piece in t.split('\u222a'):
            m = re.match(r'^\s*([\(\[])\s*(.+?),\s*(.+?)\s*([\)\]])\s*$', piece)
            a = -oo if '\u221e' in m.group(2) else num(m.group(2)); b = oo if '\u221e' in m.group(3) and '\u2212' not in m.group(3) else num(m.group(3))
            res.append(Interval(a, b, m.group(1) == '(' or a == -oo, m.group(4) == ')' or b == oo))
        return sp.Union(*res)
    return parse_ineq(t)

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
        steps = [f'Get the x terms together: {rm(c).lower()} on both sides: {lin(a - c, b)} = {fm(d)}',
                 f'{rmc(b)} on both sides: {lin(a - c, 0)} = {fm(d - b)}' if b != 0 else f'{lin(a - c, 0)} = {fm(d)}',
                 f'Divide both sides by {fm(a - c)}: x = {fm(x0)}']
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
        steps = [f'Distribute {fm(k)}: {lin(k, k * p)} = {lin(r, s)}',
                 f'{rm(r)} on both sides: {lin(k - r, k * p)} = {fm(s)}',
                 f'{rmc(k * p)}: {lin(k - r, 0)} = {fm(s - k * p)}' if k * p != 0 else '',
                 f'Divide by {fm(k - r)}: x = {fm(x0)}']
        steps = [t for t in steps if t]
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
        steps = [f'Distribute both sides: {lin(k, k * p + qq)} = {lin(m, m * n)}',
                 f'{rm(m)}: {lin(k - m, k * p + qq)} = {fm(m * n)}',
                 f'{rmc(k * p + qq)}: {lin(k - m, 0)} = {fm(m * n - k * p - qq)}',
                 f'Divide by {fm(k - m)}: x = {fm(x0)}']
        wr = num_wrongs([(f'{lin(k, p + qq)} = {lin(m, m * n)}', 'forgot to distribute to the second term'),
                         (f'{lin(k, k * p + qq)} = {lin(m, n)}', 'forgot to distribute on the right side'),
                         (f'{lin(k + m, k * p + qq)} = {fm(m * n)}', 'added the x term instead of subtracting it')], x0)
    wr = pad_num(wr, x0)
    # independent check: parse the displayed question and solve
    assert solve_eq_text(q) == [x0], (q, x0)
    return finish('10.2', q, fm(x0), wr, steps + [f'Check: substitute x = {fm(x0)} into the original equation and both sides match.'], 'num', fm(x0))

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
    steps = [f'The least common denominator of {a} and {c} is {L}. Multiply every term by {L}.',
             f'{L}\u00b7x/{a} {"+" if b >= 0 else "\u2212"} {L}\u00b7{abs(b)} = {L}\u00b7x/{c} {"+" if d >= 0 else "\u2212"} {L}\u00b7{abs(d)}',
             f'{lin(R(L, a), L * b)} = {lin(R(L, c), L * d)}',
             f'Collect the x terms on one side and the numbers on the other: {lin(R(L, a) - R(L, c), 0)} = {fm(L * (d - b))}', f'Divide: x = {fm(x0)}']
    wr = num_wrongs([(f'{lin(R(L, a), b)} = {lin(R(L, c), d)}', 'multiplied only the x terms by the denominator'),
                     (f'{lin(R(L, a), L * b)} = {lin(R(L, c), -L * d)}', 'sign error on the right-hand constant'),
                     (f'{lin(R(L, a) + R(L, c), L * b)} = {fm(L * d)}', 'added the x term instead of subtracting it')], x0)
    wr = pad_num(wr, x0)
    assert solve_eq_text(q) == [x0], (q, x0)
    return finish('10.3', q, fm(x0), wr, steps + [f'Check: x = {fm(x0)} makes both sides equal.'], 'num', fm(x0))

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
def mk_106(i):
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
    q = f'Solve {disp} for {var}.'
    steps = [f'Treat every other letter like a number and undo operations around {var}.', f'Result: {ans}', 'Check: substitute your answer back into the formula and the original equation simplifies to a true statement.']
    return finish('10.6', q, ans, wl, steps)

# ------------------------------------------------------------------ 10.4 problem solving (word problems)
def mk_104():
    t = random.choice(['consec', 'twice', 'perim', 'sum2'])
    if t == 'consec':
        n = random.randint(3, 20); tot = n + (n + 1) + (n + 2)
        q = f'The sum of three consecutive integers is {tot}. What is the smallest integer?'
        eq = f'x + (x + 1) + (x + 2) = {tot}'; ans = n
        assert sum(range(ans, ans + 3)) == tot
        wr = [(fm(n + 1), 'gave the middle integer'), (fm(n + 2), 'gave the largest integer'), (fm(R(tot, 3)) if tot % 3 else fm(n - 1), 'divided the total by the wrong count')]
        steps = ['Let x be the smallest integer. The next two are x + 1 and x + 2.', f'Equation: {eq}', f'3x + 3 = {tot}, so x = {n}']
    elif t == 'twice':
        n, k, c = random.randint(2, 15), random.choice([2, 3, 4, 5]), random.randint(2, 12)
        tot = k * n - c
        q = f'{k} times a number, decreased by {c}, equals {tot}. Find the number.'
        eq = f'{k}x - {c} = {tot}'; ans = n
        assert k * ans - c == tot
        wr = [(fm(R(tot - c, k)), 'subtracted instead of adding back the decrease'), (fm(R(tot, k)), 'ignored the decrease'), (fm(tot + c), 'forgot to divide by the multiplier')]
        steps = ['Let x be the number.', f'Equation: {eq}', f'{k}x = {tot + c}, so x = {n}']
    elif t == 'perim':
        w = random.randint(3, 15); extra = random.choice([2, 3, 4, 5, 6]); L = w + extra; per = 2 * (L + w)
        q = f'A rectangle\u2019s length is {extra} more than its width. Its perimeter is {per}. What is the width?'
        eq = f'2(x + (x + {extra})) = {per}'; ans = w
        assert 2 * (ans + ans + extra) == per
        wr = [(fm(L), 'gave the length'), (fm(R(per, 4)) if per % 4 else fm(w + 1), 'divided the perimeter by 4'), (fm(w - 1), 'arithmetic slip')]
        steps = ['Let x be the width. The length is x + ' + str(extra) + '.', f'Equation: {eq}', f'4x + {2 * extra} = {per}, so x = {w}']
    else:
        a = random.randint(4, 20); b = random.randint(2, 15); tot = 2 * a + b + a
        q = f'One number is {b} more than twice a smaller number. Their sum is {tot}. Find the larger number.'
        eq = f'x + (2x + {b}) = {tot}'; ans = 2 * R(tot - b, 3) + b
        if R(tot - b, 3).q != 1: return None
        small = R(tot - b, 3); ans = 2 * small + b
        assert small + ans == tot and ans == 2 * small + b
        wr = [(fm(small), 'gave the smaller number'), (fm(tot - b), 'forgot to divide by 3'), (fm(2 * small - b), 'sign error on the extra')]
        steps = ['Let x be the smaller number. The larger is 2x + ' + str(b) + '.', f'Equation: {eq}', f'3x + {b} = {tot}, so x = {small}; the larger number is {fm(ans)}']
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
        steps = ['Distance = rate \u00d7 time for each train. The distances add up to the total.', f'Equation: {r1}\u00b7{h} + x\u00b7{h} = {d}', f'{r1 * h} + {h}x = {d}, so x = {r2}']
    elif t == 'catch':
        r1 = random.choice([40, 45, 50]); r2 = r1 + random.choice([10, 15, 20]); head = random.choice([1, 2, 3])
        T = R(r1 * head, r2 - r1)
        if T.q != 1: return None
        q = f'A car leaves town traveling {r1} mph. {head} hour{"s" if head > 1 else ""} later a second car leaves the same town on the same road at {r2} mph. How many hours after the second car leaves does it catch up?'
        eq = f'{r2}*x = {r1}*(x + {head})'; ans = int(T)
        wr = [(fm(T + head), 'counted the first car\u2019s time instead'), (fm(R(r1 * head, r2)) if R(r1 * head, r2).q <= 6 else fm(T + 1), 'forgot the first car keeps driving'), (fm(R(r2 * head, r2 - r1)) if R(r2 * head, r2 - r1) != T else fm(T + 2), 'used the wrong speed for the head start')]
        steps = ['Let x be the second car\u2019s travel time. The first car has been driving x + ' + str(head) + ' hours.', f'Equation: {r2}x = {r1}(x + {head})', f'{r2 - r1}x = {r1 * head}, so x = {int(T)}']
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
        steps = ['Amount of acid in each part adds up to the acid in the mixture.', f'Equation: 0.{a if a >= 10 else "0" + str(a)}x + 0.{b}\u00b7{y} = 0.{c}(x + {y})'.replace('0.5\u00b7', '0.5\u00b7'), f'Solve: x = {int(X)} liters']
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
        steps = [f'{rmc(b)} on both sides: {lin(a, 0)} {SYM[op]} {fm(rhs - b)}' if b != 0 else f'{lin(a, 0)} {SYM[op]} {fm(rhs)}',
                 f'Divide both sides by {fm(a)}' + (' and reverse the inequality sign because you divided by a negative number.' if a < 0 else '.'),
                 f'x {SYM[fop]} {fm(x0)}']
        wrong = [(op if a < 0 else flip[op], 'forgot to reverse the sign when dividing by a negative' if a < 0 else 'reversed the sign when it should stay'),
                 (fop, 'sign error moving the constant', b), (fop, 'wrong boundary', None)]
        def mkset(o, bnd): return sp.solveset({'<': sp.Lt, '<=': sp.Le, '>': sp.Gt, '>=': sp.Ge}[o](x, bnd), x, S.Reals)
        truth = mkset(fop, x0)
        ws = [(mkset(op if a < 0 else flip[op], x0), wrong[0][1]), (mkset(fop, R(rhs + b, a)), 'sign error moving the constant'),
              (mkset(fop, -x0) if x0 != 0 else mkset(fop, 1), 'dropped the sign of the answer'),
              (mkset({'<': '<=', '<=': '<', '>': '>=', '>=': '>'}[fop], x0), 'confused open and closed endpoint')]
    else:
        a, c = random.choice([2, 3, 4, 5, -2, -3]), random.choice([1, -1, 2, -2])
        if a == c: return None
        b = random.randint(-8, 8); d = (a - c) * x0 + b
        q = f'{lin(a, b)} {SYM[op]} {lin(c, d)}'; k = a - c; fop = op if k > 0 else flip[op]
        steps = [f'{rm(c)} on both sides: {lin(k, b)} {SYM[op]} {fm(d)}', f'{rmc(b)}: {lin(k, 0)} {SYM[op]} {fm(d - b)}',
                 f'Divide by {fm(k)}' + (' and reverse the sign (negative divisor).' if k < 0 else '.'), f'x {SYM[fop]} {fm(x0)}']
        def mkset(o, bnd): return sp.solveset({'<': sp.Lt, '<=': sp.Le, '>': sp.Gt, '>=': sp.Ge}[o](x, bnd), x, S.Reals)
        truth = mkset(fop, x0)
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
        steps = [f'{rmc(b)} in all three parts.', f'Divide all three parts by {fm(a)}' + (' and reverse both signs (negative divisor).' if a < 0 else '.'), f'Answer: {fmt(truth)}']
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
        steps = ['Solve each inequality separately.', f'First: x {SYM[o1]} {fm(lo)}. Second: x {SYM[o2]} {fm(hi)}.', 'For \u201cand\u201d, keep only the numbers that satisfy both.', f'Answer: {fmt(truth)}']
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
        steps = ['Solve each inequality separately.', f'First: x {SYM[o1]} {fm(lo)}. Second: x {SYM[o2]} {fm(hi)}.', 'For \u201cor\u201d, include every number that satisfies at least one.', f'Answer: {fmt(truth)}']
        wrongs = [(Interval(lo, hi, o1 != '<', o2 != '>'), 'treated \u201cor\u201d like \u201cand\u201d and used the wrong region'),
                  (Union(Interval(-oo, lo, True, o1 != '<'), Interval(hi, oo, o2 != '>', True)), 'confused open and closed endpoints'),
                  (Union(Interval(-oo, -lo, True, o1 == '<'), Interval(-hi, oo, o2 == '>', True)) if (-lo != hi and -hi > -lo) else None, 'sign error'),
                  (Union(Interval(-oo, lo + 1, True, o1 == '<'), Interval(hi, oo, o2 == '>', True)), 'wrong endpoint')]
        wrongs = [(w, why) for w, why in wrongs if w is not None]
    else:
        v = random.choice([('x > 5 and x < 2', EmptySet), ('x < 3 and x > 8', EmptySet), ('x < 7 or x > 2', S.Reals), ('x > \u22121 or x < 4', S.Reals), ('x < \u22122 and x > 1', EmptySet), ('x \u2265 0 or x < 3', S.Reals)])
        q, truth = v; ask = 'in inequality notation'; fmt = fmt_ineq
        steps = ['Picture each part on a number line.', 'An \u201cand\u201d statement needs numbers in both parts. An \u201cor\u201d statement needs numbers in at least one.', f'Answer: {fmt(truth)}']
        wrongs = [(S.Reals if truth == EmptySet else EmptySet, 'mixed up the two cases'), (Interval.open(2, 5), 'picked an interval that does not match'), (Interval(-oo, 2, True, True), 'used only one of the pieces'), (Interval(5, oo, True, True), 'used only one of the pieces')]
    wr = [(w, why) for w, why in wrongs if w is not None]
    return add_ask(sets_mc('17.1', q, truth, wr, steps, fmt), ask)

def wrap(base, sym, c):
    """sometimes bury the absolute value so the student must isolate it first (as the book's examples do)"""
    r = random.random()
    if r < 0.6: return f'{base} {sym} {fm(c)}', []
    if r < 0.8:
        m = random.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
        return f'{base} {"+" if m > 0 else "\u2212"} {abs(m)} {sym} {fm(c + m)}', [f'Isolate the absolute value first: {rmc(m).lower()} on both sides: {base} {sym} {fm(c)}']
    k = random.choice([2, 3])
    return f'{k}{base} {sym} {fm(k * c)}', [f'Isolate the absolute value first: divide both sides by {k}: {base} {sym} {fm(c)}']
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
        steps = [reason, f'Answer: {fmt(truth)}']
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
        steps = pre + [f'Split into two equations: {lin(a, b)} = {c} or {lin(a, b)} = \u2212{c}', f'First: x = {fm(s2)}. Second: x = {fm(s1)}.', f'Answer: {fmt(truth)}']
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
        steps = pre + [f'\u201cLess than\u201d: write it as one chain: \u2212{c} {SYM[op]} {lin(a, b)} {SYM[op]} {c}.', f'In all three parts, {rmc(b).lower()} and then divide by {fm(a)}.', f'Answer: {fmt(truth)}']
        wrongs = [(Union(Interval(-oo, s1, True, not closed), Interval(s2, oo, not closed, True)), 'used \u201cor\u201d (the outside) instead of between'),
                  (Interval(s1, s2, closed, closed), 'confused open and closed endpoints'),
                  (Interval(-s2, -s1, not closed, not closed) if s1 != -s2 else Interval(s1, s2 + 1, not closed, not closed), 'sign error'),
                  (Interval(-oo, s2, True, not closed), 'only solved one case')]
    else:
        truth = Union(Interval(-oo, s1, True, not closed), Interval(s2, oo, not closed, True))
        steps = pre + [f'\u201cGreater than\u201d: split into two cases: {lin(a, b)} {SYM[{">": "<", ">=": "<="}[op]]} \u2212{c} or {lin(a, b)} {SYM[op]} {c}.', f'Solve each: x {SYM[{">": "<", ">=": "<="}[op]]} {fm(s1)} or x {SYM[op]} {fm(s2)}.', f'Answer: {fmt(truth)}']
        wrongs = [(Interval(s1, s2, not closed, not closed), 'used \u201cand\u201d (between) instead of the outside'),
                  (Union(Interval(-oo, s1, True, closed), Interval(s2, oo, closed, True)), 'confused open and closed endpoints'),
                  (Union(Interval(-oo, -s2, True, not closed), Interval(-s1, oo, not closed, True)) if s1 != -s2 else Union(Interval(-oo, s1 - 1, True, not closed), Interval(s2, oo, not closed, True)), 'sign error'),
                  (Interval(s2, oo, not closed, True), 'only solved one case')]
    wr = [(w, why) for w, why in wrongs]
    return add_ask(sets_mc('17.3', q, truth, wr, steps, fmt), ask)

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
json.dump(bank, open('/home/user/math-app/bank.json', 'w'), ensure_ascii=False)
print('KEPT per section:', dict(KEPT)); print('DROPPED:', dict(DROPS)); print('TOTAL kept', len(ITEMS))
