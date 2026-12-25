# Problem bank, Test 2 material, part 2: Chapter 12 (12.1 to 12.4) and 17.5.
# Systems are displayed one equation per line (q holds the lines). Every item is built from a chosen answer, then the DISPLAYED text
# is parsed back and solved independently; every wrong choice is confirmed wrong (for systems: it must fail at least one equation).
import random, re, json, os, collections, math
import sympy as sp
from sympy import Rational as R
from core import fm, num
from core2 import *
import gen2
from gen2 import S_, finish as _finish, rnz, paren, ratio, pt
random.seed(3033)
ITEMS = []; DROPS = collections.Counter(); KEPT = collections.Counter(); SEEN = set()
def finish(*a, **k):
    gen2.SEEN = SEEN
    return _finish(*a, **k)
def fill(sec, maker, n, tries=800):
    got = 0; t = 0
    while got < n and t < tries:
        t += 1
        try: it = maker()
        except AssertionError: DROPS[sec + ' (failed verification)'] += 1; continue
        if it: ITEMS.append(it); KEPT[sec] += 1; got += 1

# ------------------------------------------------------------------ systems: build, parse, solve
def sys_lines(q): return [l for l in q.split('\n') if '=' in l or '<' in l or '>' in l or '\u2264' in l or '\u2265' in l]
def sys_eqs(q): return [eq_of(l) for l in q.split('\n') if '=' in l and not any(c in l for c in '<>\u2264\u2265')]
def solve_sys(eqs):
    """('one', (x, y)) | ('none', None) | ('many', None)"""
    A = [coeffs(e) for e in eqs]
    (a1, b1, c1), (a2, b2, c2) = A
    det = a1 * b2 - a2 * b1
    if det != 0: return 'one', ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
    same = (a1, b1, c1) == (a2, b2, c2)
    return ('many' if same else 'none'), None
def sat(eqs, p): return all(holds(e, p[0], p[1]) for e in eqs)
def xform(k, c):
    """x = ky + c"""
    k, c = R(k), R(c); s = 'x = ' + coef(k, 'y')
    return add_term(s, c) if c != 0 else s
def fails_system(eqs, text): return not sat(eqs, parse_pair(text))
def pair_wrongs(eqs, px, py, e1_line, e2_line):
    """distractor pairs that fail the system, each with a reason"""
    out = [((py, px), 'swapped x and y')]
    for d in (1, -1, 2, -2):
        x2_ = px + d
        for e, nm in ((eqs[0], 'only checked the first equation'), (eqs[1], 'only checked the second equation')):
            sol = sp.solve(e.subs(X, x2_), Y)
            if len(sol) == 1 and R(sol[0]).q == 1: out.append(((x2_, int(sol[0])), nm))
    out += [((-px, py), 'sign error on x'), ((px, -py), 'sign error on y'), ((px, py + 1), 'arithmetic slip finding the second variable'), ((px + 1, py), 'arithmetic slip finding the first variable')]
    res = []
    for (a, b), why in out:
        if (a, b) != (px, py) and not sat(eqs, (a, b)): res.append((pt(a, b), why))
    return res
def sys_text(l1, l2): return l1 + '\n' + l2
def pair_ans(px, py): return pt(px, py)

def make_system(style):
    """returns (line1, line2, px, py) with an integer solution; style: 'sub' (one eq isolated) | 'elim' | 'mixed'"""
    px, py = random.randint(-6, 6), random.randint(-6, 6)
    if px == 0 and py == 0: return None
    if style == 'sub':
        if random.random() < .55:
            m = random.choice([-3, -2, -1, 1, 2, 3, 4]); b = py - m * px
            if abs(b) > 12 or b == 0: return None
            l1 = slint(m, b)
        else:
            k = random.choice([-3, -2, -1, 1, 2, 3]); c = px - k * py
            if abs(c) > 12: return None
            l1 = xform(k, c)
        A, B = rnz(-5, 5), rnz(-5, 5)
        l2 = std(A, B, A * px + B * py)
        if abs(A * px + B * py) > 40: return None
        return l1, l2, px, py
    A1, B1, A2, B2 = rnz(-5, 5), rnz(-5, 5), rnz(-5, 5), rnz(-5, 5)
    C1, C2 = A1 * px + B1 * py, A2 * px + B2 * py
    if A1 * B2 - A2 * B1 == 0 or abs(C1) > 40 or abs(C2) > 40: return None
    return std(A1, B1, C1), std(A2, B2, C2), px, py

def check_system_item(q, ans_pair):
    eqs = sys_eqs(q); kind, sol = solve_sys(eqs); assert kind == 'one' and sol == ans_pair, (q, kind, sol)
    return eqs

# ===================================================================== 12.1 Solving systems by graphing
def mk_121_pair():
    r = make_system('mixed') if random.random() < .6 else make_system('sub')
    if not r: return None
    l1, l2, px, py = r; q = f'Which ordered pair is a solution of the system?\n{l1}\n{l2}'
    eqs = sys_eqs(q); assert solve_sys(eqs) == ('one', (px, py))
    wr = pair_wrongs(eqs, px, py, l1, l2)
    if len(wr) < 3: return None
    def sb(l, a_, b_): left = l.split(' = ')[0]; return f'{gen2.sub_left(left, a_, b_)} = {fm(rawc(l)[0] * a_ + rawc(l)[1] * b_)}'
    steps = [S_('Goal: find the pair that works in BOTH equations.', 'A solution of a system is an ordered pair that is a solution of every equation in the system. On a graph, it is the point where the lines cross.'),
             S_(f'Test {pt(px, py)} in the first equation', f'Replace x with {fm(px)} and y with {fm(py)}. The left side becomes the same number as the right side, {fm(rawc(l1)[2])}.', sb(l1, px, py)),
             S_(f'Test {pt(px, py)} in the second equation', f'Do the same in the second equation. The left side again matches the right side, {fm(rawc(l2)[2])}.', sb(l2, px, py)),
             S_('A pair that works in only one equation is not a solution of the system', f'For example {wr[0][0]} fails at least one of the two equations. A solution must satisfy both.'),
             S_(f'Check: {pt(px, py)} satisfies both equations', 'The lines cross exactly at this point.')]
    return finish('12.1', q, pt(px, py), wr, steps, pr='Check each pair in both equations:')

def mk_121_count():
    t = random.choice(['one', 'none', 'many', 'one', 'none', 'many'])
    if t == 'one':
        r = make_system('mixed')
        if not r: return None
        l1, l2, px, py = r
    else:
        a, b, c = rnz(-4, 4), rnz(-4, 4), rnz(-9, 9)
        if abs(a) == abs(b): return None
        l1 = std(a, b, c)
        k = random.choice([2, 3, -1, -2, 3])
        if t == 'many': l2 = std(a * k, b * k, c * k)
        else:
            c2 = c * k + random.choice([1, 2, -1, -2, 3])
            if c2 == c * k: return None
            l2 = std(a * k, b * k, c2)
        if abs(a * k) > 12: return None
    q = f'How many solutions does the system have?\n{l1}\n{l2}'
    kind, sol = solve_sys(sys_eqs(q)); assert kind == t
    LAB = {'one': 'Exactly one solution', 'none': 'No solution', 'many': 'Infinitely many solutions'}
    why = {'one': 'the lines have different slopes, so they cross once', 'none': 'the lines are parallel, so they never cross', 'many': 'the lines are the same line, so every point on it is a solution'}
    wr = [(LAB[k], 'the slopes and intercepts say otherwise: ' + why[t]) for k in LAB if k != t] + [('Exactly two solutions', 'two different lines can cross at most once')]
    A1, B1, C1 = coeffs(eq_of(l1)); A2, B2, C2 = coeffs(eq_of(l2)); s1, s2 = slope_of(l1), slope_of(l2)
    steps = [S_('Goal: compare the two lines.', 'Two lines in a plane can cross once, never cross (parallel), or lie on top of each other (the same line).'),
             S_('Write each line in slope-intercept form', 'Solve each equation for y so the slope and the y-intercept can be read off.', f'{slint(s1, yint_of(l1)) if s1 is not None else l1}\n{slint(s2, yint_of(l2)) if s2 is not None else l2}'),
             S_('Compare slopes and intercepts', {'one': 'The slopes are different, so the lines are not parallel. They cross at exactly one point.', 'none': 'The slopes are the same but the y-intercepts are different. The lines are parallel and never meet.', 'many': 'The slopes and the y-intercepts are both the same. It is one line written twice.'}[t]),
             S_(f'Answer: {LAB[t].lower()}', {'one': 'Consistent system with independent equations.', 'none': 'The system is called inconsistent.', 'many': 'The equations are called dependent, and the system is consistent.'}[t]),
             S_('Check: two different lines meet at most once', 'So \u201cexactly two solutions\u201d can never be right for a system of two linear equations.')]
    return finish('12.1', q, LAB[t], wr, steps, pr='Look at the slopes and intercepts:')

def mk_121_graph():
    """Solve by graphing: lines given in slope-intercept form, answer is the crossing point"""
    px, py = random.randint(-4, 4), random.randint(-4, 4)
    m1, m2 = random.choice([-3, -2, -1, 1, 2, 3, R(1, 2), R(-1, 2)]), random.choice([-3, -2, -1, 1, 2, 3, R(1, 2), R(-1, 2)])
    m1, m2 = R(m1), R(m2)
    if m1 == m2: return None
    b1, b2 = py - m1 * px, py - m2 * px
    if b1.q != 1 or b2.q != 1 or abs(b1) > 6 or abs(b2) > 6: return None
    l1, l2 = slint(m1, b1), slint(m2, b2)
    q = f'Solve the system by graphing.\n{l1}\n{l2}'
    eqs = sys_eqs(q); assert solve_sys(eqs) == ('one', (px, py))
    wr = [(pt(b1, b2) if (b1, b2) != (px, py) else pt(b2, b1), 'used the two y-intercepts as the answer'), (pt(py, px), 'swapped x and y')]
    wr += pair_wrongs(eqs, px, py, l1, l2)
    steps = [S_('Goal: graph both lines. The solution is the point where they cross.', 'Each equation is a line. A point on both lines satisfies both equations.'),
             S_(f'Graph line 1 using its y-intercept (0, {fm(b1)}) and slope {fm(m1)}', f'Start on the y-axis at {fm(b1)}. Rise over run is {fm(m1)}, so go {"up" if m1 > 0 else "down"} {abs(m1.p)} and right {m1.q}.', l1),
             S_(f'Graph line 2 using its y-intercept (0, {fm(b2)}) and slope {fm(m2)}', f'Start on the y-axis at {fm(b2)}. Rise over run is {fm(m2)}.', l2),
             S_(f'Read the crossing point: {pt(px, py)}', 'The two lines cross at one point. Read its coordinates from the grid.'),
             S_('Check: substitute into both equations', f'Line 1: y = {fm(m1)}({fm(px)}) + ({fm(b1)}) = {fm(m1 * px + b1)}. Line 2: y = {fm(m2)}({fm(px)}) + ({fm(b2)}) = {fm(m2 * px + b2)}. Both equal {fm(py)}.')]
    return finish('12.1', q, pt(px, py), wr, steps, pr='Find where the lines cross:')

# ===================================================================== 12.2 Substitution
def rawc(l):
    e = eq_of(l); ex = sp.expand(e.lhs - e.rhs); return R(ex.coeff(X, 1)), R(ex.coeff(Y, 1)), R(-ex.subs({X: 0, Y: 0}))
def lead(c): return '' if c == 1 else MINUS if c == -1 else fm(c)
def with_paren(s, c, expr):
    """append  + c(expr)  to s (or start with it)"""
    if not s: return f'{lead(c)}({expr})'
    return f'{s} {"+" if c > 0 else MINUS} {"" if abs(c) == 1 else fm(abs(c))}({expr})'
def subst_into(l, var, expr):
    """the displayed equation l with `var` replaced by (expr), shown before simplifying"""
    A, B, C = rawc(l)
    if var == 'y': s = coef(A, 'x') if A else ''; s = with_paren(s, B, expr)
    else:
        s = with_paren('', A, expr); s = add_term(s, B, 'y') if B else s
    return f'{s} = {fm(C)}'
def sub_steps(l1, l2, px, py):
    A2, B2, C2 = rawc(l2); isx = l1.startswith('x ='); expr = l1.split('= ', 1)[1]
    v_iso, v_other = ('x', 'y') if isx else ('y', 'x'); iso_val, other_val = (px, py) if isx else (py, px)
    a, b, c = rawc(l1)
    if isx: k, c0 = R(-b) / a, R(c) / a; Ay = A2 * k + B2; rhs = C2 - A2 * c0
    else: m, b0 = R(-a) / b, R(c) / b; Ay = B2 * m + A2; rhs = C2 - B2 * b0
    steps = [S_('Goal: turn two equations into one equation with one variable.', 'Substitution works when one variable is already alone, or easy to get alone. We replace it in the other equation.'),
             S_(f'Equation 1 already has {v_iso} alone: {l1}', f'So {v_iso} is exactly equal to the expression on the right. Anything equal to {v_iso} can take its place.', l1),
             S_(f'Substitute {expr} for {v_iso} in equation 2', 'Put the expression in parentheses. Now the equation has only one variable.', subst_into(l2, v_iso, expr)),
             S_('Distribute and combine like terms', 'Multiply out the parentheses, then collect the terms that have the variable and the plain numbers.', f'{coef(Ay, v_other)} = {fm(rhs)}'),
             S_(f'Solve for {v_other}', f'Divide both sides by {fm(Ay)}.', f'{v_other} = {fm(other_val)}'),
             S_(f'Substitute {v_other} = {fm(other_val)} back into equation 1 to find {v_iso}', f'Use the equation where {v_iso} is alone, since it is the easiest one to use.', f'{v_iso} = {expr.replace(v_other, "(" + fm(other_val) + ")")} = {fm(iso_val)}'),
             S_(f'Write the solution as an ordered pair: {pt(px, py)}', 'The answer is the pair (x, y). Solve for both variables, not just one.'),
             S_('Check: substitute in BOTH original equations', f'Equation 1: {fm(py) if not isx else fm(px)} matches. Equation 2: {fm(A2 * px + B2 * py)} = {fm(C2)}.')]
    return steps

def mk_122():
    r = make_system('sub')
    if not r: return None
    l1, l2, px, py = r
    if '=' in l2 and (l2.startswith('x =') or l2.startswith('y =')): return None
    q = f'{l1}\n{l2}'; eqs = check_system_item(q, (px, py))
    wr = pair_wrongs(eqs, px, py, l1, l2)
    if len(wr) < 3: return None
    return finish('12.2', q, pt(px, py), wr, sub_steps(l1, l2, px, py), pr='Solve the system by substitution:')

def mk_122_special():
    t = random.choice(['none', 'many'])
    m = R(random.choice([-2, -1, 2, 3, R(1, 2), -3])); b = rnz(-6, 6); den = m.q
    l1 = slint(m, b); A, B, C = int(-m * den), int(den), int(b * den)
    l2 = std(A, B, C) if t == 'many' else std(A, B, C + random.choice([2, 3, -2, -4, 5]))
    q = f'{l1}\n{l2}'; kind, sol = solve_sys(sys_eqs(q)); assert kind == t
    LAB = {'none': 'No solution', 'many': 'Infinitely many solutions'}
    other_pt = pt(2, 2 * m + b) if (2 * m + b).q == 1 else pt(0, b)
    if t == 'none': wr = [(LAB['many'], 'the other special case'), ('Exactly one solution', 'parallel lines never cross, so there is no single crossing point'), (pt(0, b), 'a point on the first line only; it fails the second equation'), (other_pt, 'a point on the first line only; it fails the second equation')]
    else: wr = [(LAB['none'], 'the other special case'), ('Exactly one solution', 'both equations are the same line, so every point on it works'), ('Exactly two solutions', 'two different lines cross at most once, and these are the same line')]
    A2, B2, C2 = rawc(l2); expr = l1.split('= ', 1)[1]; left = C2 - B2 * b
    if t == 'none': tail = ('The variables cancel and the result is a false statement.', 'A false statement such as 0 = 5 means the lines are parallel: the system is inconsistent and has no solution.')
    else: tail = ('The variables cancel and the result is a true statement.', 'A true statement such as 0 = 0 means both equations describe the same line: the equations are dependent, and every point on the line is a solution.')
    steps = [S_('Goal: substitute, and watch what happens to the variables.', 'Sometimes both variables disappear. What is left tells us the type of system.'),
             S_(f'Substitute {expr} for y in equation 2', 'Put the expression in parentheses.', subst_into(l2, 'y', expr)),
             S_('Distribute and combine like terms', 'The x terms cancel, leaving only numbers.', f'0 = {fm(left)}' if t == 'none' else '0 = 0'), S_(tail[0], tail[1]),
             S_(f'Answer: {LAB[t].lower()}', 'Check by comparing slopes and intercepts: ' + ('same slope, different y-intercepts.' if t == 'none' else 'same slope and the same y-intercept.'))]
    return finish('12.2', q, LAB[t], wr, steps, pr='Solve the system by substitution:')

# ===================================================================== 12.3 Addition (elimination)
def elim_steps(l1, l2, px, py):
    A1, B1, C1 = [R(v) for v in coeffs(eq_of(l1))]; A2, B2, C2 = [R(v) for v in coeffs(eq_of(l2))]
    # display coefficients as typed (strip normalisation): parse the text coefficients directly
    def raw(l):
        e = eq_of(l); ex = sp.expand(e.lhs - e.rhs); return R(ex.coeff(X, 1)), R(ex.coeff(Y, 1)), R(-ex.subs({X: 0, Y: 0}))
    A1, B1, C1 = raw(l1); A2, B2, C2 = raw(l2)
    # eliminate the variable whose coefficients are easier: try y, else x
    def plan(a, b):
        if a + b == 0: return (1, 1)
        L = abs(a) * abs(b) // math.gcd(int(abs(a)), int(abs(b)))
        m1 = L // abs(a); m2 = L // abs(b)
        if a * b > 0: m2 = -m2        # same sign: make one negative
        return (m1 if a > 0 or True else m1, m2)
    use_y = abs(B1) != 0 and abs(B2) != 0 and (abs(B1) == abs(B2) or True)
    var = 'y' if (abs(B1 * B2) <= abs(A1 * A2) or abs(B1) == abs(B2)) else 'x'
    a, b = (B1, B2) if var == 'y' else (A1, A2)
    # multipliers so the chosen variable gets opposite coefficients
    L = abs(a) * abs(b) // math.gcd(int(abs(a)), int(abs(b)))
    k1 = R(L) / abs(a) * (1 if a > 0 else -1); k2 = R(L) / abs(b) * (-1 if b > 0 else 1)
    if a * k1 + b * k2 != 0: k2 = -k2
    assert a * k1 + b * k2 == 0
    # reduce a needless pair of -1 multipliers
    nA1, nB1, nC1 = A1 * k1, B1 * k1, C1 * k1; nA2, nB2, nC2 = A2 * k2, B2 * k2, C2 * k2
    sA, sB, sC = nA1 + nA2, nB1 + nB2, nC1 + nC2
    other = 'x' if var == 'y' else 'y'
    oval = (sC / (sA if var == 'y' else sB))
    steps = [S_('Goal: add the equations so one variable cancels.', 'If two coefficients are opposites (like 3 and \u22123), adding the equations makes that variable disappear. Whatever we do must keep both equations true.'),
             S_('Both equations are already in standard form' if True else '', 'Write each as Ax + By = C so the like terms line up in columns.', f'{l1}\n{l2}')]
    if (k1, k2) != (1, 1):
        mult = []
        if k1 != 1: mult.append(f'equation 1 by {fm(k1)}')
        if k2 != 1: mult.append(f'equation 2 by {fm(k2)}')
        steps.append(S_(f'Multiply {" and ".join(mult)} so the {var} coefficients are opposites', f'The {var} coefficients become {fm(B1 * k1 if var == "y" else A1 * k1)} and {fm(B2 * k2 if var == "y" else A2 * k2)}, which add to 0. Multiply EVERY term, including the right side.', f'{std(nA1, nB1, nC1)}\n{std(nA2, nB2, nC2)}'))
    steps += [S_(f'Add the two equations', f'The {var} terms cancel, leaving one equation with only {other}.', (f'{coef(sA, "x")} = {fm(sC)}' if var == 'y' else f'{coef(sB, "y")} = {fm(sC)}')),
              S_(f'Solve for {other}', f'Divide both sides by {fm(sA if var == "y" else sB)}.', f'{other} = {fm(px if var == "y" else py)}'),
              S_(f'Substitute {other} = {fm(px if var == "y" else py)} into either original equation to find {var}', 'Pick the equation with the easier numbers, then solve like Chapter 10.', f'{var} = {fm(py if var == "y" else px)}'),
              S_(f'Write the solution as an ordered pair: {pt(px, py)}', 'Give both coordinates.'),
              S_('Check: substitute in BOTH original equations', f'Equation 1: {fm(A1 * px + B1 * py)} = {fm(C1)}. Equation 2: {fm(A2 * px + B2 * py)} = {fm(C2)}.')]
    assert oval == (px if var == 'y' else py)
    return steps

def mk_123():
    r = make_system('elim')
    if not r: return None
    l1, l2, px, py = r; q = f'{l1}\n{l2}'; eqs = check_system_item(q, (px, py))
    wr = pair_wrongs(eqs, px, py, l1, l2)
    if len(wr) < 3: return None
    return finish('12.3', q, pt(px, py), wr, elim_steps(l1, l2, px, py), pr='Solve the system by the addition method:')

def mk_123_special():
    t = random.choice(['none', 'many']); a, b, c = rnz(-5, 5), rnz(-5, 5), rnz(-12, 12)
    if abs(a) == abs(b): return None
    k = random.choice([2, 3, -2, -3]); l1 = std(a, b, c)
    l2 = std(a * k, b * k, c * k) if t == 'many' else std(a * k, b * k, c * k + random.choice([3, -4, 5, 6]))
    if abs(a * k) > 15 or abs(b * k) > 15: return None
    q = f'{l1}\n{l2}'; kind, sol = solve_sys(sys_eqs(q)); assert kind == t
    LAB = {'none': 'No solution', 'many': 'Infinitely many solutions'}
    wr = [(LAB['many' if t == 'none' else 'none'], 'the other special case'), ('Exactly one solution', 'the variables cancelled, so there is no single crossing point'), ('(0, 0)', 'guessed a point that does not work in both equations')]
    wr = [(w_, y_) for w_, y_ in wr if w_ != LAB[t]]
    steps = [S_('Goal: eliminate a variable, and watch what is left.', 'If both variables cancel, the remaining statement tells us whether the lines are parallel or the same.'),
             S_(f'Multiply equation 1 by {fm(-k)}', f'That makes the x coefficients opposites: {fm(-k * a)} and {fm(k * a)}. Multiply every term.', f'{std(-k * a, -k * b, -k * c)}\n{l2}'),
             S_('Add the equations', 'Both the x terms and the y terms cancel.', '0 = 0' if t == 'many' else f'0 = {fm(coeffs_orig(l2)[2] - k * c)}'),
             S_('True statement: the lines are the same' if t == 'many' else 'False statement: the lines are parallel', 'A true statement like 0 = 0 means the equations are dependent: every point on the line is a solution.' if t == 'many' else 'A false statement like 0 = 5 means the system is inconsistent: there is no solution.'),
             S_(f'Answer: {LAB[t].lower()}', 'Cross-check with slopes: ' + ('the two equations have the same slope and intercept.' if t == 'many' else 'the lines have the same slope but different intercepts.'))]
    return finish('12.3', q, LAB[t], wr, steps, pr='Solve the system by the addition method:')
def coeffs_orig(l):
    e = eq_of(l); ex = sp.expand(e.lhs - e.rhs); return R(ex.coeff(X, 1)), R(ex.coeff(Y, 1)), R(-ex.subs({X: 0, Y: 0}))

# ===================================================================== 12.4 Applications of systems
def wp_item(q, ans, wr, steps, check):
    assert check(); return finish('12.4', q, fm(ans), [(fm(v), w) for v, w in wr if R(v) != ans and R(v).q == 1 and R(v) >= 0], steps, 'num', fm(ans), pr=None)
def steps_two(names, eq1, eq2, solve_note, vals, ask, check_note):
    return [S_('Goal: define two variables, write two equations, then solve the system.', 'Two unknowns need two equations. Each sentence of the story gives one equation.'),
            S_(f'Let {names[0]} and {names[1]} be the two unknowns', 'Write down exactly what each letter stands for, with units.'),
            S_('Write the first equation from the story', eq1[1], eq1[0]), S_('Write the second equation from the story', eq2[1], eq2[0]),
            S_('Solve the system', solve_note, f'{names[0][0]} = {fm(vals[0])},  {names[1][0]} = {fm(vals[1])}'),
            S_(f'Answer the question that was asked: {ask}', 'Re-read the question. The system gives both unknowns; give the one requested, with its units.'),
            S_('Check in the story', check_note)]
def mk_124_tickets():
    a_n, c_n = random.randint(20, 90), random.randint(10, 80); pa, pc = random.choice([(8, 5), (10, 6), (12, 7), (9, 4), (15, 8), (6, 3)]); total = a_n * pa + c_n * pc; n = a_n + c_n
    ask_adult = random.random() < .5
    q = f'A theater sold {n} tickets for one show. Adult tickets cost ${pa} and child tickets cost ${pc}. Total sales were ${total}. How many {"adult" if ask_adult else "child"} tickets were sold?'
    nums = [int(v) for v in re.findall(r'\d+', q.split('How many')[0])]; n_, pa_, pc_, t_ = nums
    xa, xc = sp.symbols('xa xc'); sol = sp.solve([xa + xc - n_, pa_ * xa + pc_ * xc - t_], [xa, xc])
    assert sol[xa] == a_n and sol[xc] == c_n
    ans = R(a_n if ask_adult else c_n); other = R(c_n if ask_adult else a_n)
    wr = [(other, 'gave the other kind of ticket'), (n - ans, 'subtracted from the total number of tickets'), (R(total, pa if ask_adult else pc), 'divided the total money by one price'), (ans + 10, 'arithmetic slip')]
    steps = steps_two(('a', 'c'), (f'a + c = {n}', f'The number of adult tickets plus the number of child tickets is the total number of tickets, {n}.'), (f'{pa}a + {pc}c = {total}', f'Adult money ({pa} dollars each) plus child money ({pc} dollars each) is the total sales, {total} dollars.'),
                      f'Use substitution or addition. For example, c = {n} \u2212 a, so {pa}a + {pc}({n} \u2212 a) = {total}.', (a_n, c_n), f'{"adult" if ask_adult else "child"} tickets', f'{a_n} + {c_n} = {n} tickets, and {pa}\u00b7{a_n} + {pc}\u00b7{c_n} = {pa * a_n} + {pc * c_n} = {total} dollars. Both facts match the story.')
    return wp_item(q, ans, wr, steps, lambda: a_n + c_n == n_ and pa_ * a_n + pc_ * c_n == t_)
def mk_124_numbers():
    big, small = random.randint(10, 60), random.randint(1, 40)
    if big <= small: return None
    S_, D_ = big + small, big - small; ask = random.choice(['larger', 'smaller'])
    q = f'The sum of two numbers is {S_}. Their difference is {D_}. Find the {ask} number.'
    nums = [int(v) for v in re.findall(r'\d+', q.split('Find')[0])]; s_, d_ = nums
    xx, yy = sp.symbols('xx yy'); sol = sp.solve([xx + yy - s_, xx - yy - d_], [xx, yy]); assert sol[xx] == big and sol[yy] == small
    ans = R(big if ask == 'larger' else small)
    wr = [(small if ask == 'larger' else big, 'gave the other number'), (R(S_, 2), 'halved the sum, which only works if the numbers are equal'), (R(D_, 2), 'halved the difference'), (ans + 2, 'arithmetic slip')]
    steps = steps_two(('x', 'y'), (f'x + y = {S_}', 'The sum of the two numbers is given.'), (f'x \u2212 y = {D_}', 'Let x be the larger number. The difference, larger minus smaller, is given.'),
                      'Add the equations: the y terms cancel. 2x equals the sum plus the difference, so x = (sum + difference)/2.', (big, small), f'the {ask} number', f'{big} + {small} = {S_} and {big} \u2212 {small} = {D_}.')
    return wp_item(q, ans, wr, steps, lambda: big + small == s_ and big - small == d_)
def mk_124_cost():
    pen, nb = random.randint(1, 5), random.randint(2, 9); a1, b1 = random.randint(2, 5), random.randint(1, 4); a2, b2 = random.randint(1, 4), random.randint(2, 6)
    if a1 * b2 - a2 * b1 == 0: return None
    T1, T2 = a1 * pen + b1 * nb, a2 * pen + b2 * nb
    ask = random.choice(['pen', 'notebook'])
    q = f'{a1} pens and {b1} notebooks cost ${T1}. {a2} pens and {b2} notebooks cost ${T2}. How much does one {ask} cost, in dollars?'
    n_ = [int(v) for v in re.findall(r'\d+', q.split('How much')[0])]
    p_, k_ = sp.symbols('p k'); sol = sp.solve([n_[0] * p_ + n_[1] * k_ - n_[2], n_[3] * p_ + n_[4] * k_ - n_[5]], [p_, k_]); assert sol[p_] == pen and sol[k_] == nb
    ans = R(pen if ask == 'pen' else nb)
    wr = [(nb if ask == 'pen' else pen, 'gave the price of the other item'), (R(T1, a1 + b1), 'divided by the number of items, which treats a pen and a notebook as equal'), (T1 - T2, 'subtracted the two totals'), (ans + 1, 'arithmetic slip')]
    steps = steps_two(('p', 'n'), (f'{a1}p + {b1}n = {T1}', 'Pens times the pen price plus notebooks times the notebook price is the first total.'), (f'{a2}p + {b2}n = {T2}', 'The same idea for the second purchase.'),
                      'Use the addition method: multiply to make one variable cancel, add, solve, then substitute back.', (pen, nb), f'the price of one {ask}', f'{a1}\u00b7{pen} + {b1}\u00b7{nb} = {T1} and {a2}\u00b7{pen} + {b2}\u00b7{nb} = {T2}.')
    return wp_item(q, ans, wr, steps, lambda: a1 * pen + b1 * nb == T1 and a2 * pen + b2 * nb == T2)
def mk_124_rect():
    W_, k = random.randint(3, 20), random.randint(2, 12); L_ = W_ + k; P_ = 2 * (L_ + W_)
    ask = random.choice(['length', 'width'])
    q = f'The perimeter of a rectangle is {P_} feet. The length is {k} feet more than the width. Find the {ask}, in feet.'
    n_ = [int(v) for v in re.findall(r'\d+', q.split('Find')[0])]; l_, w_ = sp.symbols('l w'); sol = sp.solve([2 * l_ + 2 * w_ - n_[0], l_ - w_ - n_[1]], [l_, w_]); assert sol[l_] == L_ and sol[w_] == W_
    ans = R(L_ if ask == 'length' else W_)
    wr = [(W_ if ask == 'length' else L_, 'gave the other dimension'), (R(P_, 4), 'divided the perimeter by 4, which only works for a square'), (R(P_, 2), 'used half the perimeter, which is length plus width'), (ans + 2, 'arithmetic slip')]
    steps = steps_two(('l', 'w'), (f'2l + 2w = {P_}', 'The perimeter is two lengths plus two widths.'), (f'l = w + {k}', f'The length is {k} more than the width.'),
                      f'Substitute w + {k} for l in the first equation, then solve for w. Then l = w + {k}.', (L_, W_), f'the {ask}', f'2({L_}) + 2({W_}) = {P_} and {L_} is {k} more than {W_}.')
    return wp_item(q, ans, wr, steps, lambda: 2 * L_ + 2 * W_ == n_[0] and L_ - W_ == n_[1])
def mk_124_mix():
    x20, x50 = random.choice([(10, 20), (20, 10), (15, 15), (5, 25), (25, 5), (12, 18)]); tot = x20 + x50
    c1, c2 = random.choice([(20, 50), (10, 40), (30, 60)]); amount = R(c1 * x20 + c2 * x50, 100)
    if amount.q != 1: return None
    ratio_ = R(c1 * x20 + c2 * x50, tot)
    if ratio_.q != 1: return None
    ask = random.choice(['weaker', 'stronger'])
    q = f'A chemist mixes a {c1}% acid solution with a {c2}% acid solution to make {tot} liters of a {ratio_}% solution. How many liters of the {c1 if ask == "weaker" else c2}% solution are needed?'
    n_ = [int(v) for v in re.findall(r'\d+', q.split('How many')[0])]; a_, b_, tot_, r_ = sp.symbols('a b tot r'); sol = sp.solve([a_ + b_ - n_[2], R(n_[0], 100) * a_ + R(n_[1], 100) * b_ - R(n_[3], 100) * n_[2]], [a_, b_]); assert sol[a_] == x20 and sol[b_] == x50
    ans = R(x20 if ask == 'weaker' else x50)
    wr = [(x50 if ask == 'weaker' else x20, 'gave the other solution'), (R(tot, 2), 'assumed equal amounts of each solution'), (R(ratio_ * tot, 100), 'found the liters of pure acid instead'), (ans + 5, 'arithmetic slip')]
    steps = steps_two(('a', 'b'), (f'a + b = {tot}', f'The liters of the {c1}% solution plus the liters of the {c2}% solution make {tot} liters.'), (f'0.{c1:02d}a + 0.{c2:02d}b = 0.{int(ratio_):02d}({tot})'.replace('0.100', '1'), 'The acid added by each solution (percent as a decimal times liters) equals the acid in the mixture.'),
                      'Multiply the second equation by 100 to clear the decimals, then use substitution or addition.', (x20, x50), f'the liters of the {c1 if ask == "weaker" else c2}% solution', f'{x20} + {x50} = {tot} liters. Acid: {c1}% of {x20} plus {c2}% of {x50} is {fm(R(c1 * x20 + c2 * x50, 100))} liters, which is {ratio_}% of {tot}.')
    return wp_item(q, ans, wr, steps, lambda: x20 + x50 == tot and R(c1 * x20 + c2 * x50, 100) == R(ratio_ * tot, 100))
def mk_124_boat():
    b, c = random.randint(8, 20), random.randint(1, 6)
    if c >= b - 2: return None
    t1, t2 = random.choice([(2, 3), (3, 4), (2, 4), (1, 2), (3, 5)])
    d = (b + c) * t1
    if (b - c) * t2 != d: 
        # choose times that make both trips the same distance: t2 = d/(b-c)
        if R(d, b - c).q != 1: return None
        t2 = int(R(d, b - c))
    ask = random.choice(['boat', 'current'])
    q = f'A boat goes {d} miles downstream in {t1} hours and returns the same {d} miles upstream in {t2} hours. What is the speed of the {"boat in still water" if ask == "boat" else "current"}, in miles per hour?'
    n_ = [int(v) for v in re.findall(r'\d+', q.split('What')[0])]; bb, cc = sp.symbols('bb cc'); sol = sp.solve([(bb + cc) * n_[1] - n_[0], (bb - cc) * n_[3] - n_[2]], [bb, cc])   # the story reads: d miles, t1 hours, d miles, t2 hours; assert sol[bb] == b and sol[cc] == c
    ans = R(b if ask == 'boat' else c)
    wr = [(c if ask == 'boat' else b, 'gave the other speed'), (R(d, t1), 'gave the downstream speed (boat plus current)'), (R(d, t2), 'gave the upstream speed (boat minus current)'), (ans + 1, 'arithmetic slip')]
    steps = steps_two(('b', 'c'), (f'{t1}(b + c) = {d}', f'Downstream the current helps, so the speed is b + c. Distance = rate \u00d7 time = (b + c)\u00b7{t1}.'), (f'{t2}(b \u2212 c) = {d}', f'Upstream the current slows the boat, so the speed is b \u2212 c. Distance = (b \u2212 c)\u00b7{t2}.'),
                      f'Divide to get b + c = {R(d, t1)} and b \u2212 c = {R(d, t2)}, then add the equations.', (b, c), f'the speed of the {"boat" if ask == "boat" else "current"}', f'Downstream speed {b} + {c} = {b + c}, and {b + c}\u00b7{t1} = {d}. Upstream speed {b} \u2212 {c} = {b - c}, and {b - c}\u00b7{t2} = {d}.')
    return wp_item(q, ans, wr, steps, lambda: (b + c) * t1 == d and (b - c) * t2 == d)
def mk_124_angles():
    if random.random() < .5:
        small = random.randint(30, 55); k = 180 - 3 * small; big = 2 * small + k
        q = f'Two angles are supplementary. One is {k}\u00b0 more than twice the other. Find the measure of the larger angle, in degrees.'
        rel = lambda sm, bg, kk: bg == 2 * sm + kk
        e2 = (f'b = 2s + {k}', f'The larger angle is {k} more than twice the smaller.', f'Substitute 2s + {k} for b: s + 2s + {k} = 180, so 3s = {180 - k}.')
    else:
        small = random.randint(46, 55); k = 4 * small - 180; big = 3 * small - k
        if big <= small: return None
        q = f'Two angles are supplementary. One is {k}\u00b0 less than three times the other. Find the measure of the larger angle, in degrees.'
        rel = lambda sm, bg, kk: bg == 3 * sm - kk
        e2 = (f'b = 3s \u2212 {k}', f'The larger angle is {k} less than three times the smaller.', f'Substitute 3s \u2212 {k} for b: s + 3s \u2212 {k} = 180, so 4s = {180 + k}.')
    if big + small != 180 or not (0 < k < 100): return None
    n_ = [int(v) for v in re.findall(r'\d+', q.split('Find')[0])]; a_, b_ = sp.symbols('a b')
    eq2 = (b_ - 2 * a_ - n_[0]) if 'more than twice' in q else (b_ - 3 * a_ + n_[0])
    sol = sp.solve([a_ + b_ - 180, eq2], [a_, b_]); assert sol[b_] == big and sol[a_] == small
    ans = R(big)
    wr = [(small, 'gave the smaller angle'), (90, 'assumed the angles are equal'), (180 - small - k, 'subtracted the extra degrees at the wrong step'), (ans + 10, 'arithmetic slip')]
    steps = steps_two(('s', 'b'), ('s + b = 180', 'Supplementary angles add to 180 degrees.'), (e2[0], e2[1]), e2[2], (small, big), 'the larger angle', f'{small} + {big} = 180 and the relationship in the story holds for {small} and {big}.')
    return wp_item(q, ans, wr, steps, lambda: small + big == 180 and rel(small, big, k))

# ===================================================================== 17.5 Linear inequalities in two variables
OPS = ['<', '\u2264', '>', '\u2265']
def ineq_text(A, B, C, op): return std(A, B, C).replace(' = ', f' {op} ')
def holds_ineq(text, px, py):
    t = text.replace('\u2264', '<=').replace('\u2265', '>=')
    m = re.match(r'^(.*?) (<=|>=|<|>) (.*)$', t.replace(MINUS, '-')); lhs, op, rhs = m.groups()
    v = P2(lhs).subs({X: px, Y: py}) - P2(rhs).subs({X: px, Y: py})
    return {'<': v < 0, '<=': v <= 0, '>': v > 0, '>=': v >= 0}[op]
def mk_175_pair():
    A, B = rnz(-4, 4), rnz(-4, 4); C = rnz(-12, 12); op = random.choice(OPS)
    t = ineq_text(A, B, C, op); q = f'Which ordered pair is a solution of {t}?'
    cands = [(a_, b_) for a_ in range(-5, 6) for b_ in range(-5, 6)]
    yes = [p for p in cands if holds_ineq(t, *p)]; no = [p for p in cands if not holds_ineq(t, *p)]
    boundary = [p for p in cands if A * p[0] + B * p[1] == C]
    if not yes or len(no) < 3: return None
    px, py = random.choice(yes)
    # distractors: on the boundary (matters for strict inequalities) and clearly wrong
    wr = []
    if op in ('<', '>') and boundary:
        b_ = random.choice(boundary); wr.append((pt(*b_), 'it lies on the boundary line, and a strict inequality does not include the boundary'))
    random.shuffle(no)
    for p in no:
        if len(wr) >= 3: break
        if pt(*p) not in [w for w, _ in wr] and A * p[0] + B * p[1] != C: wr.append((pt(*p), 'it makes the inequality false when substituted'))
    left = std(A, B, 0).split(' = ')[0]
    steps = [S_('Goal: find the pair that makes the inequality true.', 'A solution of an inequality in two variables is an ordered pair that makes it a true statement.'),
             S_(f'Substitute {pt(px, py)}', 'Replace x and y, using parentheses, and simplify the left side.', f'{left.replace("x", "(" + fm(px) + ")").replace("y", "(" + fm(py) + ")")} = {fm(A * px + B * py)}'),
             S_(f'Compare with {fm(C)} using {op}', f'{fm(A * px + B * py)} {op} {fm(C)} is a true statement.', f'{fm(A * px + B * py)} {op} {fm(C)}  \u2713'),
             S_('A wrong choice fails', f'For example {wr[0][0]} gives {fm(A * parse_pair(wr[0][0])[0] + B * parse_pair(wr[0][0])[1])}, and {fm(A * parse_pair(wr[0][0])[0] + B * parse_pair(wr[0][0])[1])} {op} {fm(C)} is false.'),
             S_(f'Check: the answer is {pt(px, py)}', 'It is on the shaded side of the boundary line.')]
    assert holds_ineq(t, px, py) and all(not holds_ineq(t, *parse_pair(w)) for w, _ in wr) and len(wr) >= 3
    return finish('17.5', q, pt(px, py), wr, steps, pr='Substitute each pair:')
def mk_175_graph():
    A, B = rnz(-4, 4), rnz(-4, 4, avoid=(0,)); C = rnz(-12, 12); op = random.choice(OPS)
    t = ineq_text(A, B, C, op); q = f'Describe the graph of {t}.'
    solid = op in ('\u2264', '\u2265')
    # independent check: test a point just above and just below the boundary line at x = 0
    y0 = R(C, B); ya, yb = math.floor(y0) + 1, math.ceil(y0) - 1; above = holds_ineq(t, 0, ya); below = holds_ineq(t, 0, yb); assert above != below and ya > y0 > yb
    side = 'above' if above else 'below'
    def d(s, sd): return f'{"Solid" if s else "Dashed"} boundary line, shade {sd} the line'
    ans = d(solid, side); other = 'below' if side == 'above' else 'above'
    wr = [(d(not solid, side), 'the boundary is ' + ('included for \u2264 and \u2265 (solid)' if solid else 'not included for < and > (dashed)')), (d(solid, other), 'shaded the wrong side'), (d(not solid, other), 'two mistakes: line style and side')]
    m = R(-A, B); b = R(C, B)
    flip = B < 0
    steps = [S_('Goal: draw the boundary line, then decide the line style and which side to shade.', 'The boundary is the line you get by replacing the inequality sign with =. The inequality tells us whether the line is part of the answer and which side.'),
             S_('Replace the inequality symbol with = and graph that line', f'This is the boundary line. Its slope is {fm(m)} and its y-intercept is {pt(0, b)}.', std(A, B, C)),
             S_(f'Line style: {op} means {"solid" if solid else "dashed"}', 'Solid when the boundary is included (\u2264 or \u2265). Dashed when it is not (< or >).'),
             S_('Pick a test point on one side', f'The point {pt(0, ya)} is above the line at x = 0. Substitute it into {t}: it makes the inequality {"true" if above else "false"}.', f'{fm(B * ya)} {op} {fm(C)}  is {"true" if above else "false"}'),
             S_(f'So shade {side} the line', f'{"True" if above else "False"} at a point above the line means the {side} side is the solution side.' + (' (Dividing by a negative number when solving for y flips the inequality, which is why this is easy to get backwards. A test point avoids that trap.)' if flip else '')),
             S_('Check with a test point on the other side', f'The point {pt(0, yb)} below the line gives the opposite result: {fm(B * yb)} {op} {fm(C)} is {"false" if above else "true"}.')]
    return finish('17.5', q, ans, wr, steps, pr='Decide line style and shading:')
def mk_175_system():
    A1, B1, C1 = rnz(-3, 3), rnz(-3, 3), rnz(-8, 8); A2, B2, C2 = rnz(-3, 3), rnz(-3, 3), rnz(-8, 8)
    o1, o2 = random.choice(OPS), random.choice(OPS)
    t1, t2 = ineq_text(A1, B1, C1, o1), ineq_text(A2, B2, C2, o2)
    q = f'Which ordered pair is a solution of the system?\n{t1}\n{t2}'
    cands = [(a_, b_) for a_ in range(-5, 6) for b_ in range(-5, 6)]
    both = [p for p in cands if holds_ineq(t1, *p) and holds_ineq(t2, *p)]; only1 = [p for p in cands if holds_ineq(t1, *p) and not holds_ineq(t2, *p)]; only2 = [p for p in cands if holds_ineq(t2, *p) and not holds_ineq(t1, *p)]
    if not both or not only1 or not only2: return None
    p = random.choice(both); w1, w2 = random.choice(only1), random.choice(only2)
    none_ = [c for c in cands if not holds_ineq(t1, *c) and not holds_ineq(t2, *c)]
    if not none_: return None
    w3 = random.choice(none_)
    wr = [(pt(*w1), 'it satisfies only the first inequality'), (pt(*w2), 'it satisfies only the second inequality'), (pt(*w3), 'it satisfies neither inequality')]
    v1 = A1 * p[0] + B1 * p[1]; v2 = A2 * p[0] + B2 * p[1]
    steps = [S_('Goal: the pair must make BOTH inequalities true.', 'A solution of a system of inequalities is in the overlap of the two shaded regions.'),
             S_(f'Test {pt(*p)} in the first inequality', f'{fm(v1)} {o1} {fm(C1)} is true.', f'{fm(v1)} {o1} {fm(C1)}  \u2713'), S_(f'Test {pt(*p)} in the second inequality', f'{fm(v2)} {o2} {fm(C2)} is true.', f'{fm(v2)} {o2} {fm(C2)}  \u2713'),
             S_('Other choices fail one of the tests', f'For example {wr[0][0]} works in the first inequality but fails the second, or the reverse.'), S_(f'Check: the answer is {pt(*p)}', 'It passes both tests.')]
    assert holds_ineq(t1, *p) and holds_ineq(t2, *p) and all(not (holds_ineq(t1, *parse_pair(w)) and holds_ineq(t2, *parse_pair(w))) for w, _ in wr)
    return finish('17.5', q, pt(*p), wr, steps, pr='Test each pair in both inequalities:')

SECTIONS3 = [('12.1', 'Solving Systems by Graphing', [(mk_121_pair, 5), (mk_121_count, 5), (mk_121_graph, 5)]),
             ('12.2', 'Solving Systems by Substitution', [(mk_122, 11), (mk_122_special, 4)]),
             ('12.3', 'Solving Systems by the Addition Method', [(mk_123, 11), (mk_123_special, 4)]),
             ('12.4', 'Applications of Systems of Equations', [(mk_124_tickets, 3), (mk_124_numbers, 2), (mk_124_cost, 2), (mk_124_rect, 2), (mk_124_mix, 2), (mk_124_boat, 2), (mk_124_angles, 2)]),
             ('17.5', 'Linear Inequalities in Two Variables', [(mk_175_pair, 6), (mk_175_graph, 7), (mk_175_system, 3)])]

def main():
    for sec, title, makers in SECTIONS3:
        for mk, n in makers: fill(sec, mk, n)
    return [dict(sec=s, title=t, items=[i for i in ITEMS if i['sec'] == s]) for s, t, _ in SECTIONS3]

if __name__ == '__main__':
    bank = main(); here = os.path.dirname(os.path.abspath(__file__))
    json.dump(bank, open(os.path.join(here, 'bank2_ch12.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('KEPT per section:', dict(KEPT)); print('DROPPED:', dict(DROPS)); print('TOTAL kept', len(ITEMS))
