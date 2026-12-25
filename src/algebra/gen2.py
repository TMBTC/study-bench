# Problem bank, Test 2 material, part 1: Chapter 11 (11.2, 11.3, 11.4, 11.5).
# Same rules as Test 1: every item is built from chosen numbers, then the DISPLAYED text is parsed back and checked
# independently with SymPy; every wrong choice is confirmed wrong (not just different text).
import random, re, json, os, collections, math
import sympy as sp
from sympy import Rational as R
from core import fm, num
from core2 import *

random.seed(2033)
ITEMS = []; DROPS = collections.Counter(); KEPT = collections.Counter(); SEEN = set()

def S_(a, w='', e=''): return [a, w, e]
def finish(sec, q, ans, wrongs, steps, kind='mc', an=None, pr=None, note=None):
    seen, ch = set(), []
    for t, why in wrongs:
        if t in seen or t == ans: continue
        seen.add(t); ch.append({'t': t, 'why': why})
    if len(ch) < 3 or q in SEEN: DROPS[sec + ' (too few distinct choices)'] += 1; return None
    SEEN.add(q)
    it = dict(sec=sec, q=q, a=ans, d=ch[:3], steps=steps, kind=kind)
    if an is not None: it['an'] = an
    if pr: it['pr'] = pr
    if note: it['note'] = note
    return it
def fill(sec, maker, n, tries=600):
    got = 0; t = 0
    while got < n and t < tries:
        t += 1
        try: it = maker()
        except AssertionError: DROPS[sec + ' (failed verification)'] += 1; continue
        if it: ITEMS.append(it); KEPT[sec] += 1; got += 1
def rnz(lo, hi, avoid=()):
    return random.choice([v for v in range(lo, hi + 1) if v != 0 and v not in avoid])
def sub_left(expr, px, py):
    """left side text with x and y replaced by (px) and (py)"""
    return expr.replace('x', f'({fm(px)})').replace('y', f'({fm(py)})')
def slip_nums(wr, v, ds=(1, -1, 2, -2)):
    for d in ds: wr.append((fm(R(v) + d), 'arithmetic slip'))
    return wr
def ok_slope(v): return v is None or R(v).q <= 6 and abs(R(v)) <= 12
def lines_text(x1, y1, x2, y2): return f'{pt(x1, y1)} and {pt(x2, y2)}'

# ===================================================================== 11.2 Linear equations in two variables
def mk_112_pair():
    px, py = rnz(-6, 6), random.randint(-6, 6)
    A, B = rnz(-5, 5), rnz(-5, 5); C = A * px + B * py
    if C == 0 or abs(A) == abs(B) and random.random() < .5: return None
    e = std(A, B, C); q = f'Which ordered pair is a solution of {e}?'
    cand = [(py, px, 'swapped x and y'), (-px, py, 'sign error on x'), (px, -py, 'sign error on y'), (px + 1, py, 'checked only one coordinate'), (px, py + 2, 'checked only one coordinate'), (-px, -py, 'sign errors')]
    wr = []
    for a, b, why in cand:
        if (a, b) != (px, py) and not holds(eq_of(e), a, b): wr.append((pt(a, b), why))
    left = e.split(' = ')[0]
    steps = [S_('Goal: find the pair that makes the equation true.', 'A solution of an equation in two variables is an ordered pair (x, y). Put x first and y second, then see if both sides match.'),
             S_(f'Substitute {pt(px, py)} into the left side', f'Replace x with {fm(px)} and y with {fm(py)}, using parentheses so signs stay right.', f'{sub_left(left, px, py)} = {fm(C)}'),
             S_('Compare with the right side', f'The left side comes out to {fm(C)} and the right side is {fm(C)}. They match, so this pair is a solution.', f'{fm(C)} = {fm(C)}')]
    for a, b, why in cand[:2]:
        if (a, b) != (px, py) and not holds(eq_of(e), a, b):
            v = A * a + B * b
            steps.append(S_(f'Try {pt(a, b)} for contrast', f'Left side = {fm(v)}, but the right side is {fm(C)}. They do not match, so {pt(a, b)} is not a solution.', f'{sub_left(left, a, b)} = {fm(v)}')); break
    steps.append(S_(f'Check: the answer is {pt(px, py)}', 'Only one choice makes both sides equal. The order matters: (x, y) is not the same as (y, x).'))
    # independent check
    eq = eq_of(e); assert holds(eq, px, py) and all(not holds(eq, *parse_pair(t)) for t, _ in wr) and len(wr) >= 3
    return finish('11.2', q, pt(px, py), wr, steps)

def mk_112_missing():
    px, py = rnz(-6, 6), random.randint(-6, 6)
    A, B = rnz(-5, 5), rnz(-5, 5); C = A * px + B * py
    if C == 0: return None
    e = std(A, B, C); ask_y = random.random() < .6
    q = f'{e}   and   {"x = " + fm(px) if ask_y else "y = " + fm(py)}.   Find {"y" if ask_y else "x"}.'
    if ask_y:
        ans = R(py)
        wr = [((C + A * px) / R(B), 'added the x term instead of subtracting it'), (R(C - A * px), 'forgot to divide by the coefficient of y'), (-R(C - A * px) / B, 'sign error when dividing'), ((R(C) / B) - px, 'subtracted x instead of A times x')]
        steps = [S_('Goal: find y when x is known.', 'Substitute the given x, then solve the one-variable equation that is left, exactly like Chapter 10.'),
                 S_(f'Substitute x = {fm(px)}', 'Replace x with its value in parentheses.', std_sub(A, B, C, px, None)),
                 S_('Simplify the x part', f'{fm(A)}·({fm(px)}) = {fm(A * px)}.', (fm(A * px) + ' ' + (('+ ' if B > 0 else MINUS + ' ') + (fm(abs(B)) if abs(B) != 1 else '') + 'y')) + f' = {fm(C)}'),
                 S_(f'{"Subtract" if A * px > 0 else "Add"} {fm(abs(A * px))} on both sides', 'Get the y term alone.', f'{coef(B, "y")} = {fm(C - A * px)}'),
                 S_(f'Divide both sides by {fm(B)}', 'Undo the multiplication on y.', f'y = {fm(py)}'),
                 S_(f'Check: the pair is {pt(px, py)}', f'Substitute both numbers into the original equation: left side = {fm(A * px + B * py)}, right side = {fm(C)}.')]
        chk = lambda: sp.solve(eq_of(e).subs(X, px), Y) == [py]
    else:
        ans = R(px)
        wr = [((C + B * py) / R(A), 'added the y term instead of subtracting it'), (R(C - B * py), 'forgot to divide by the coefficient of x'), (-R(C - B * py) / A, 'sign error when dividing'), ((R(C) / A) - py, 'subtracted y instead of B times y')]
        steps = [S_('Goal: find x when y is known.', 'Substitute the given y, then solve the one-variable equation that is left.'),
                 S_(f'Substitute y = {fm(py)}', 'Replace y with its value in parentheses.', std_sub(A, B, C, None, py)),
                 S_('Simplify the y part', f'{fm(B)}·({fm(py)}) = {fm(B * py)}.', f'{coef(A, "x")} {"+" if B * py > 0 else MINUS} {fm(abs(B * py))} = {fm(C)}'),
                 S_(f'{"Subtract" if B * py > 0 else "Add"} {fm(abs(B * py))} on both sides', 'Get the x term alone.', f'{coef(A, "x")} = {fm(C - B * py)}'),
                 S_(f'Divide both sides by {fm(A)}', 'Undo the multiplication on x.', f'x = {fm(px)}'),
                 S_(f'Check: the pair is {pt(px, py)}', f'Substitute both numbers into the original equation: left side = {fm(A * px + B * py)}, right side = {fm(C)}.')]
        chk = lambda: sp.solve(eq_of(e).subs(Y, py), X) == [px]
    wr = [(fm(v), w) for v, w in wr if R(v).q <= 6]
    slip_nums(wr, ans)
    assert chk()
    return finish('11.2', q, fm(ans), wr, steps, 'num', fm(ans), pr='Find the missing coordinate:')
def std_sub(A, B, C, px, py):
    s = coef(A, '(' + fm(px) + ')') if px is not None else coef(A, 'x')
    if px is not None: s = (fm(A) if abs(A) != 1 else ('' if A == 1 else MINUS)) + f'({fm(px)})'
    t = coef(B, 'y') if py is None else ((fm(B) if abs(B) != 1 else ('' if B == 1 else MINUS)) + f'({fm(py)})')
    if py is not None: s = coef(A, 'x')
    return f'{s} {"+" if B > 0 else MINUS} {t.lstrip(MINUS)} = {fm(C)}'

def mk_112_int():
    xi, yi = rnz(-8, 8), rnz(-8, 8)
    A, B = yi, xi; C = xi * yi
    g = math.gcd(math.gcd(abs(A), abs(B)), abs(C)); A, B, C = A // g, B // g, C // g
    if A < 0: A, B, C = -A, -B, -C
    if abs(A) > 9 or abs(B) > 9 or abs(C) > 40: return None
    e = std(A, B, C); want_x = random.random() < .5
    if want_x:
        q = f'Find the x-intercept of the line {e}.'; ans = pt(xi, 0)
        wr = [(pt(0, yi), 'that is the y-intercept (x = 0)'), (pt(0, xi), 'swapped the coordinates'), (pt(-xi, 0), 'sign error'), (pt(yi, 0), 'used the y value')]
        steps = [S_('Goal: find where the line crosses the x-axis.', 'Every point on the x-axis has y = 0. So set y = 0 and solve for x.'),
                 S_('Substitute y = 0', 'The y term disappears.', f'{coef(A, "x")} = {fm(C)}'),
                 S_(f'Divide both sides by {fm(A)}', 'Undo the multiplication on x.', f'x = {fm(xi)}'),
                 S_(f'Write the answer as a point: {pt(xi, 0)}', 'An intercept is a point, so give both coordinates. The x-intercept always has y-coordinate 0.'),
                 S_('Check: substitute the point back', f'{fm(A)}·({fm(xi)}) + {fm(B)}·(0) = {fm(A * xi)}, and the right side is {fm(C)}.')]
        got = sp.solve(eq_of(e).subs(Y, 0), X)
        assert got == [xi] and parse_pair(ans) == (xi, 0)
    else:
        q = f'Find the y-intercept of the line {e}.'; ans = pt(0, yi)
        wr = [(pt(xi, 0), 'that is the x-intercept (y = 0)'), (pt(yi, 0), 'swapped the coordinates'), (pt(0, -yi), 'sign error'), (pt(0, xi), 'used the x value')]
        steps = [S_('Goal: find where the line crosses the y-axis.', 'Every point on the y-axis has x = 0. So set x = 0 and solve for y.'),
                 S_('Substitute x = 0', 'The x term disappears.', f'{coef(B, "y")} = {fm(C)}'),
                 S_(f'Divide both sides by {fm(B)}', 'Undo the multiplication on y.', f'y = {fm(yi)}'),
                 S_(f'Write the answer as a point: {pt(0, yi)}', 'An intercept is a point, so give both coordinates. The y-intercept always has x-coordinate 0.'),
                 S_('Check: substitute the point back', f'{fm(A)}·(0) + {fm(B)}·({fm(yi)}) = {fm(B * yi)}, and the right side is {fm(C)}.')]
        got = sp.solve(eq_of(e).subs(X, 0), Y)
        assert got == [yi] and parse_pair(ans) == (0, yi)
    wr = [(t, w) for t, w in wr if t != ans]
    return finish('11.2', q, ans, wr, steps)

def mk_112_hv():
    k = rnz(-9, 9); vertical = random.random() < .5; var = 'x' if vertical else 'y'
    form = random.choice(['plain', 'plain', 'scaled'])
    if form == 'scaled':
        a = random.choice([2, 3, 4, 5, -2, -3]); e = f'{a}{var} = {fm(a * k)}'
    else: e = f'{var} = {fm(k)}'
    q = f'Describe the graph of {e}.'
    def desc(v, c): return ('Vertical' if v == 'x' else 'Horizontal') + f' line through ' + (pt(c, 0) if v == 'x' else pt(0, c))
    ans = desc(var, k); other = 'y' if vertical else 'x'
    wr = [(desc(other, k), 'mixed up which axis the line crosses'), (('Vertical' if not vertical else 'Horizontal') + ' line through ' + (pt(0, k) if vertical else pt(k, 0)), 'mixed up horizontal and vertical'), (desc(var, -k), 'sign error'), (desc(other, -k), 'two mistakes')]
    # independent check: which variable appears, and what constant it equals
    eq = eq_of(e); fs = eq.free_symbols; assert len(fs) == 1
    v = list(fs)[0]; sol = sp.solve(eq, v); assert sol == [k] and str(v) == var
    kk = k
    steps = [S_('Goal: decide whether the equation gives a vertical or a horizontal line.', 'An equation with only x describes a vertical line. An equation with only y describes a horizontal line.'),
             ] + ([S_(f'Divide both sides by {a} to get {var} alone', f'{a}{var} = {fm(a * k)} is the same as {var} = {fm(k)}.', f'{var} = {fm(k)}')] if form == 'scaled' else []) + [
             S_(f'Read it: {var} = {fm(k)}', f'Every point on the line has {var}-coordinate {fm(k)}, and the other coordinate can be anything.', f'{var} = {fm(k)}'),
             S_(f'{"Vertical" if vertical else "Horizontal"} line, crossing the {"x" if vertical else "y"}-axis at {fm(k)}', f'The line crosses the {"x" if vertical else "y"}-axis at {pt(k, 0) if vertical else pt(0, k)}.'),
             S_('Check with two points', f'Points such as {pt(k, 0) if vertical else pt(0, k)} and {pt(k, 1) if vertical else pt(1, k)} both satisfy the equation.')]
    return finish('11.2', q, ans, wr, steps)

# ===================================================================== 11.3 Slope
def two_points():
    x1, y1 = random.randint(-6, 6), random.randint(-6, 6)
    while True:
        x2, y2 = random.randint(-6, 6), random.randint(-6, 6)
        if x2 != x1 and y2 != y1: return x1, y1, x2, y2

def mk_113_slope():
    kind = random.choice(['n', 'n', 'n', 'n', 'zero', 'undef'])
    x1, y1, x2, y2 = two_points()
    if kind == 'zero': y2 = y1
    if kind == 'undef': x2 = x1
    if (x1, y1) == (x2, y2): return None
    q = f'Find the slope of the line through {lines_text(x1, y1, x2, y2)}.'
    dy, dx = y2 - y1, x2 - x1
    m = None if dx == 0 else R(dy, dx)
    if not ok_slope(m): return None
    labels = S_('Label the points', f'Call the first point (x₁, y₁) = {pt(x1, y1)} and the second (x₂, y₂) = {pt(x2, y2)}.')
    sub = S_('Substitute into the slope formula', 'Slope = change in y over change in x. Put the y values on top. Subtract in the same order on top and bottom.', f'm = ({fm(y2)} − {paren(y1)})/({fm(x2)} − {paren(x1)})')
    steps = [S_('Goal: slope = rise over run, which is the change in y divided by the change in x.', 'The slope tells how steep the line is and which way it leans.', 'm = (y₂ − y₁)/(x₂ − x₁)'), labels, sub,
             S_('Simplify the top and bottom separately', 'Do each subtraction, being careful with negatives.', f'm = {ratio(dy, dx)}')]
    if kind == 'undef':
        steps += [S_('The bottom is 0, so the slope is undefined', 'Dividing by zero is not allowed. Both points have the same x, so the line is vertical.'), S_('Check: the line is x = ' + fm(x1), f'Both points lie on the vertical line x = {fm(x1)}. Vertical lines have undefined slope.')]
        ans = 'undefined'; wr = [('0', 'confused zero with undefined: a vertical line has no slope, while a horizontal line has slope 0'), ('1', 'a vertical line is not slope 1'), (fm(dy), 'forgot to divide'), (fm(-dy), 'sign error')]
        assert dx == 0 and parse_slope(ans) is None
        return finish('11.3', q, ans, wr, steps)
    if kind == 'zero':
        steps += [S_('The top is 0, so the slope is 0', 'Zero divided by any nonzero number is 0. Both points have the same y, so the line is horizontal.'), S_('Check: the line is y = ' + fm(y1), f'Both points lie on the horizontal line y = {fm(y1)}. Horizontal lines have slope 0.')]
        ans = '0'; wr = [('undefined', 'confused zero with undefined: a horizontal line has slope 0'), ('1', 'a horizontal line is not slope 1'), (fm(dx), 'used the change in x'), (fm(-dx), 'sign error')]
        assert dy == 0 and m == 0
        return finish('11.3', q, ans, wr, steps)
    steps.append(S_('Reduce the fraction' if R(dy, dx).q != abs(dx) or dx < 0 or math.gcd(abs(dy), abs(dx)) > 1 else 'This fraction is already in lowest terms', 'Divide top and bottom by their greatest common factor. Keep any negative sign in front.', f'm = {fm(m)}'))
    steps.append(S_('Check: rise over run on a graph', f'From {pt(x1, y1)} go {"up" if dy > 0 else "down"} {abs(dy)} and {"right" if dx > 0 else "left"} {abs(dx)} to reach {pt(x2, y2)}. {"Up and right, or down and left, means a positive slope." if (dy > 0) == (dx > 0) else "Up and left, or down and right, means a negative slope."}'))
    wr = [(fm(1 / m), 'flipped the fraction (run over rise)'), (fm(-m), 'subtracted in a different order on top and bottom'), (fm(R(-1) / m), 'flipped the fraction and changed the sign'), (fm(R(y2 + y1, x2 + x1)) if x2 + x1 != 0 else fm(m + 1), 'added the coordinates instead of subtracting')]
    ans = fm(m)
    # independent check
    p1, p2 = parse_pair(pt(x1, y1)), parse_pair(pt(x2, y2)); assert R(p2[1] - p1[1], p2[0] - p1[0]) == m
    wr = [(t, w) for t, w in wr if t != ans]; slip_nums(wr, m, (1, -1, R(1, 2)))
    return finish('11.3', q, ans, wr, steps, 'num', ans, pr='Find the slope:')
def paren(v): return f'({fm(v)})' if R(v) < 0 else fm(v)
def ratio(n, d): return f'{paren(n)}/{paren(d)}'

def mk_113_pp():
    m = random.choice([R(2), R(3), R(-2), R(-3), R(1, 2), R(-1, 2), R(2, 3), R(-2, 3), R(3, 4), R(-3, 4), R(4, 5), R(-5, 2), R(5), R(-4), R(0), R(3, 2)])
    par = random.random() < .5
    q = f'A line has slope {fm(m)}. Find the slope of a line {"parallel" if par else "perpendicular"} to it.'
    if par:
        ans = fm(m); wr = [(sl(None if m == 0 else -1 / m), 'that is the perpendicular slope'), (fm(-m), 'changed the sign only'), (fm(0 if m != 0 else 1), 'not related to the given slope'), (fm(m + 1), 'changed the slope')]
        steps = [S_('Goal: use the rule for parallel lines.', 'Parallel lines never meet, because they lean exactly the same way. That means they have the same slope.', 'parallel → m₂ = m₁'),
                 S_(f'Copy the slope: {fm(m)}', 'Do not flip or change anything.', f'm₂ = {fm(m)}'),
                 S_('Check: two lines with the same slope', f'For example y = {fm(m)}x and y = {fm(m)}x + 5 are the same steepness, shifted up 5. They never cross.')]
        want = m
    else:
        want = None if m == 0 else -1 / m
        ans = sl(want)
        wr = [(fm(m), 'that is the parallel slope'), (fm(-m), 'changed the sign only, forgot to flip'), (fm(1 / m) if m != 0 else '0', 'flipped but forgot to change the sign') if m != 0 else ('0', 'zero is the slope of a horizontal line'), (fm(m + 1), 'changed the slope')]
        if m == 0:
            steps = [S_('Goal: use the rule for perpendicular lines.', 'Perpendicular lines meet at a right angle.'), S_('A slope of 0 is a horizontal line', 'Its perpendicular line must be vertical, straight up and down.'), S_('A vertical line has undefined slope', 'Dividing by zero is not allowed.', 'm₂ is undefined'), S_('Check: the product rule does not apply here', 'For nonzero slopes, m₁·m₂ = −1. A horizontal and a vertical line are perpendicular even though one slope is undefined.')]
        else:
            steps = [S_('Goal: use the rule for perpendicular lines.', 'Perpendicular lines meet at a right angle. Their slopes are negative reciprocals: flip the fraction and change the sign.', 'perpendicular → m₂ = −1/m₁'),
                     S_(f'Flip {fm(m)} to get {fm(1 / m)}', 'The reciprocal swaps the numerator and denominator (a whole number is over 1).', f'1/m₁ = {fm(1 / m)}'),
                     S_('Change the sign', 'The slopes of perpendicular lines have opposite signs.', f'm₂ = {fm(want)}'),
                     S_('Check: multiply the two slopes', f'The product of perpendicular slopes is −1: {fm(m)} · {paren(want)} = {fm(m * want)}.', f'{fm(m)} · {paren(want)} = −1')]
            assert m * want == -1
    mm = num(re.search(r'slope (\S+)\.', q).group(1)); assert mm == m
    wr = [(t, w) for t, w in wr if t != ans]
    kind = 'mc' if (m == 0 and not par) else 'num'
    slip = [(fm(R(want if want is not None else 1) + 1), 'arithmetic slip'), (fm(R(want if want is not None else 1) - 1), 'arithmetic slip')]
    wr += slip
    return finish('11.3', q, ans, wr, steps, kind, ans if kind == 'num' else None, pr='Find the slope:')

LBL = ['Parallel', 'Perpendicular', 'Neither', 'The same line']
def classify_steps(m1, m2, ans, p1, p2):
    s = [S_('Goal: find each slope, then compare them.', 'Parallel lines have equal slopes. Perpendicular lines have slopes that multiply to −1. Otherwise the lines are neither.'),
         S_('Slope of Line 1', f'Rise over run between its two points.', f'm₁ = {sl(m1)}'), S_('Slope of Line 2', f'Rise over run between its two points.', f'm₂ = {sl(m2)}')]
    if ans == 'Parallel': s.append(S_('The slopes are equal', f'{fm(m1)} = {fm(m2)}, so the lines lean the same way and never meet.', f'm₁ = m₂ = {fm(m1)}'))
    elif ans == 'Perpendicular':
        s.append(S_('Multiply the slopes', 'If the product is −1 the lines are perpendicular (negative reciprocals).', f'{fm(m1)} · {paren(m2)} = {fm(m1 * m2)}'))
    else: s.append(S_('Compare the slopes', f'{fm(m1)} and {fm(m2)} are not equal, and their product is {fm(m1 * m2)}, not −1. So the lines are neither parallel nor perpendicular.', f'{fm(m1)} · {paren(m2)} = {fm(m1 * m2)}'))
    s.append(S_(f'Check: the answer is {ans.lower()}', 'The two points given for each line were enough to find each slope. The lines are different lines, not one line drawn twice.'))
    return s
def cls_of(m1, m2, same):
    if same: return 'The same line'
    if m1 is None or m2 is None: return 'Perpendicular' if (m1 == 0 or m2 == 0) and not (m1 is None and m2 is None) else ('Parallel' if m1 is None and m2 is None else 'Neither')
    if m1 == m2: return 'Parallel'
    if m1 * m2 == -1: return 'Perpendicular'
    return 'Neither'

def mk_113_cls():
    want = random.choice(['Parallel', 'Perpendicular', 'Neither', 'Parallel', 'Perpendicular'])
    m1 = random.choice([R(2), R(-3), R(1, 2), R(3, 2), R(-2, 3), R(3), R(-1), R(1)])
    m2 = m1 if want == 'Parallel' else (-1 / m1 if want == 'Perpendicular' else random.choice([m1 + 1, -m1, 2 * m1, m1 / 2 + 1]))
    if want == 'Neither' and (m2 == m1 or m1 * m2 == -1): return None
    def mkpts(m, off):
        dx = m.q * random.choice([1, 1, 2]); dy = int(m * dx)
        x1 = random.randint(-4, 2); y1 = random.randint(-5, 5) + off
        return x1, y1, x1 + dx, y1 + dy
    a = mkpts(m1, 0); b = mkpts(m2, random.choice([3, -3, 4]))
    if any(abs(v) > 9 for v in a + b): return None
    q = f'Line 1 passes through {lines_text(*a)}. Line 2 passes through {lines_text(*b)}. Are the lines parallel, perpendicular, or neither?'
    # independent check from the displayed points
    pa = [parse_pair(t) for t in re.findall(r'\([^)]*\)', q)]
    s1 = R(pa[1][1] - pa[0][1], pa[1][0] - pa[0][0]); s2 = R(pa[3][1] - pa[2][1], pa[3][0] - pa[2][0])
    # not the same line: Line 2's first point is off Line 1
    on1 = (pa[2][1] - pa[0][1]) == s1 * (pa[2][0] - pa[0][0]); assert not on1
    truth = cls_of(s1, s2, False); assert truth == want, (truth, want)
    wr = [(l, {'Parallel': 'the slopes are not equal', 'Perpendicular': 'the slopes do not multiply to −1', 'Neither': 'the slopes show a relationship', 'The same line': 'the lines would have to share every point, and these do not'}[l]) for l in LBL if l != want]
    return finish('11.3', q, want, wr, classify_steps(s1, s2, want, a, b), pr='Compare the slopes:')

CTX = [('A town had {a} residents in {x1} and {b} residents in {x2}.', 'people per year', 'the average rate of change of the population', (1990, 1995, 2000, 2005)),
       ('A gym charged ${a} total after {x1} months and ${b} total after {x2} months.', 'dollars per month', 'the average rate of change of the total cost', (0, 2, 4, 6)),
       ('A hiker was {a} feet above sea level after {x1} minutes and {b} feet after {x2} minutes.', 'feet per minute', 'the average rate of change of the hiker\u2019s height', (0, 5, 10, 20)),
       ('A tank held {a} gallons at {x1} minutes and {b} gallons at {x2} minutes.', 'gallons per minute', 'the average rate of change of the water in the tank', (0, 2, 4, 5))]
def mk_113_rate():
    ctx, unit, what, starts = random.choice(CTX)
    x1 = random.choice(starts); dx = random.choice([2, 3, 4, 5, 10]); x2 = x1 + dx
    r = random.choice([R(v) for v in (-6, -4, -3, -2, 2, 3, 4, 5, 7, 8, 12, 15)]); a = random.choice([100, 150, 200, 300, 500, 1000]) if r > 0 else random.choice([600, 800, 1200, 2000])
    b = a + int(r * dx)
    if b < 0: return None
    q = ctx.format(a=a, b=b, x1=x1, x2=x2) + f' Find {what}, in {unit}.'
    dy = b - a; m = R(dy, dx)
    steps = [S_('Goal: the rate of change is the slope between the two data points.', 'Each fact gives a point (time, amount). The slope tells how much the amount changes for each 1 unit of time.', 'rate = (change in amount)/(change in time)'),
             S_('Write the two points', f'Time first, amount second.', f'({x1}, {a}) and ({x2}, {b})'),
             S_('Subtract in the same order on top and bottom', 'Top: second amount minus first amount. Bottom: second time minus first time.', f'({fm(b)} − {paren(a)})/({fm(x2)} − {paren(x1)})'),
             S_('Simplify', f'{b} − {a} = {dy} and {x2} − {x1} = {dx}.', f'{ratio(dy, dx)} = {fm(m)}'),
             S_(f'Answer: {fm(m)} {unit}', 'The sign matters: a negative rate means the amount is going down.'),
             S_('Check: use the rate to get back to the second amount', f'Starting at {a} and adding {fm(m)} for each of {dx} units gives {a} + {fm(m)}·{dx} = {fm(a + m * dx)}, which is the second amount {b}.')]
    assert a + m * dx == b
    wr = [(fm(-m), 'subtracted in a different order on top and bottom'), (fm(dy), 'forgot to divide by the change in time'), (fm(R(dx, dy)) if dy != 0 else '0', 'flipped the fraction'), (fm(R(b + a, dx)), 'added instead of subtracting')]
    wr = [(t, w) for t, w in wr if t != fm(m)]; slip_nums(wr, m)
    assert R(dy, dx) == m
    return finish('11.3', q, fm(m), wr, steps, 'num', fm(m), pr=None)

# ===================================================================== 11.4 Slope-intercept form
def mk_114_read():
    f = random.choice(['slint', 'std_slope', 'std_int'])
    if f == 'slint':
        m = random.choice([R(2), R(-3), R(1, 2), R(-2, 3), R(3, 4), R(-5), R(4, 3), R(-1)]); b = rnz(-8, 8)
        e = slint(m, b); q = f'State the slope and the y-intercept of the line {e}.'
        ans = f'slope {fm(m)}, y-intercept {pt(0, b)}'
        wr = [(f'slope {fm(b)}, y-intercept {pt(0, m)}' if R(m).q == 1 else f'slope {fm(b)}, y-intercept {pt(0, b + 1)}', 'swapped the slope and the intercept'), (f'slope {fm(-m)}, y-intercept {pt(0, b)}', 'sign error on the slope'), (f'slope {fm(m)}, y-intercept {pt(b, 0)}', 'wrote the intercept with its coordinates reversed'), (f'slope {fm(m)}, y-intercept {pt(0, -b)}', 'sign error on the intercept')]
        steps = [S_('Goal: read the slope and y-intercept straight from the equation.', 'The equation is already in slope-intercept form, y = mx + b. The number multiplying x is the slope m, and the constant b is where the line crosses the y-axis.', 'y = mx + b'),
                 S_('The slope is the coefficient of x', 'Include its sign. A fraction coefficient is the slope as a fraction.', f'm = {fm(m)}'),
                 S_('The y-intercept is the constant term', f'It is the y value when x = 0, so as a point it is (0, b).', f'b = {fm(b)}  →  {pt(0, b)}'),
                 S_('Check: put x = 0 into the equation', f'y = {fm(m)}·(0) + ({fm(b)}) = {fm(b)}, so the line passes through {pt(0, b)}.')]
        assert slope_of(e) == m and yint_of(e) == b
        wr = [(t, w) for t, w in wr if t != ans]
        return finish('11.4', q, ans, wr, steps)
    A, B = rnz(-6, 6), rnz(-6, 6, avoid=(1, -1)) if random.random() < .7 else rnz(-6, 6); xi = rnz(-5, 5)
    # make C a multiple of B so b is an integer when asked for the intercept
    b0 = rnz(-6, 6); C = B * b0
    if A == B or A == -B: return None
    e = std(A, B, C)
    m = R(-A, B)
    if not ok_slope(m) or abs(C) > 36: return None
    steps = [S_('Goal: rewrite as y = mx + b by solving for y.', 'Then the slope and y-intercept can be read off. Use the same balance moves as Chapter 10.', e),
             S_(f'{"Subtract" if A > 0 else "Add"} {coef(abs(A), "x")} on both sides', 'Move the x term to the right side so y has only its coefficient left.', f'{coef(B, "y")} = {coef(-A, "x")} {"+" if C > 0 else MINUS} {fm(abs(C))}'.replace(f'= {coef(-A, "x")} {MINUS} 0', f'= {coef(-A, "x")}')),
             S_(f'Divide every term by {fm(B)}', 'Dividing only some terms is a common mistake. The coefficient of y must become 1.', slint(m, R(C, B))),
             ]
    if f == 'std_slope':
        q = f'Find the slope of the line {e}.'; ans = fm(m)
        steps += [S_(f'The slope is the coefficient of x: {fm(m)}', 'In y = mx + b, the number multiplying x is m.', f'm = {fm(m)}'), S_('Check with the shortcut m = −A/B', f'For Ax + By = C, the slope is −A/B = −({fm(A)})/({fm(B)}) = {fm(m)}.')]
        wr = [(fm(-m), 'forgot to change the sign when moving the x term'), (fm(R(A, B)) if False else fm(-1 / m) if m != 0 else '0', 'flipped the fraction'), (fm(R(C, B)), 'gave the intercept instead of the slope'), (fm(A), 'used the coefficient of x without dividing by B')]
        assert slope_of(e) == m
        wr = [(t, w) for t, w in wr if t != ans]; slip_nums(wr, m, (1, -1))
        return finish('11.4', q, ans, wr, steps, 'num', ans, pr='Find the slope:')
    q = f'Find the y-intercept of the line {e}.'; ans = pt(0, R(C, B))
    steps += [S_(f'The constant term is {fm(R(C, B))}', 'In y = mx + b, b is the y value where x = 0, so the intercept is the point (0, b).', f'{pt(0, R(C, B))}'), S_('Check: substitute x = 0 in the original equation', f'{fm(A)}(0) + {fm(B)}y = {fm(C)} gives y = {fm(R(C, B))}.')]
    wr = [(pt(0, -R(C, B)), 'sign error'), (pt(R(C, B), 0), 'wrote the coordinates reversed'), (pt(0, C), 'forgot to divide by the coefficient of y'), (pt(0, m), 'gave the slope instead of the intercept')]
    assert yint_of(e) == R(C, B)
    wr = [(t, w) for t, w in wr if t != ans]
    return finish('11.4', q, ans, wr, steps)

def mk_114_write():
    m = random.choice([R(2), R(-3), R(1, 2), R(-2, 3), R(3, 4), R(-5), R(4), R(-1, 2), R(5, 3)]); b = rnz(-8, 8)
    q = f'Write the equation of the line with slope {fm(m)} and y-intercept {pt(0, b)}.'
    ans = slint(m, b)
    wr = [(slint(b, m) if R(m).q == 1 else slint(m, -b), 'swapped the slope and the intercept' if R(m).q == 1 else 'sign error on the intercept'), (slint(-m, b), 'sign error on the slope'), (slint(m, -b), 'sign error on the intercept'), (slint(1 / m, b), 'used the reciprocal of the slope')]
    steps = [S_('Goal: use y = mx + b.', 'm is the slope and b is the y-coordinate of the y-intercept. Just substitute them.', 'y = mx + b'),
             S_(f'Substitute m = {fm(m)}', 'The slope goes in front of x.', f'y = {coef(m, "x")} + b'),
             S_(f'Substitute b = {fm(b)}', f'The y-intercept is {pt(0, b)}, so b is its second number.', ans),
             S_('Check: slope and intercept of the answer', f'The coefficient of x is {fm(m)} and the line passes through {pt(0, b)}: when x = 0, y = {fm(b)}.')]
    assert slope_of(ans) == m and yint_of(ans) == b
    wr = [(t, w) for t, w in wr if t != ans and not same_line(t, ans)]
    return finish('11.4', q, ans, wr, steps)

def mk_114_conv():
    A, B = rnz(-6, 6), rnz(-6, 6); C = rnz(-12, 12)
    if abs(A) == abs(B): return None
    e = std(A, B, C)
    if R(C, B).q > 4 or R(A, B).q > 4: return None
    m, b = R(-A, B), R(C, B)
    q = f'Write {e} in slope-intercept form.'
    ans = slint(m, b)
    wr = [(slint(-m, b), 'forgot to change the sign when moving the x term'), (slint(m, C), 'forgot to divide the constant by the coefficient of y'), (slint(m, -b), 'sign error on the constant'), (slint(R(A, B), b), 'forgot to change the sign when moving the x term')]
    steps = [S_('Goal: solve for y so the equation looks like y = mx + b.', 'Get y alone on one side, using the same balance moves as Chapter 10.', e),
             S_(f'{"Subtract" if A > 0 else "Add"} {coef(abs(A), "x")} on both sides', 'This moves the x term to the other side.', f'{coef(B, "y")} = {coef(-A, "x")} {"+" if C > 0 else MINUS} {fm(abs(C))}' if C != 0 else f'{coef(B, "y")} = {coef(-A, "x")}'),
             S_(f'Divide every term by {fm(B)}', 'Every term on the right gets divided, not just one of them.', ans),
             S_('Check: the answer is the same line', f'Substitute x = 0: y = {fm(b)}, and the original gives {fm(B)}y = {fm(C)}, so y = {fm(b)}. They match.')]
    assert same_line(e, ans)
    wr = [(t, w) for t, w in wr if t != ans and not same_line(t, ans)]
    return finish('11.4', q, ans, wr, steps)

def mk_114_cls():
    want = random.choice(['Parallel', 'Perpendicular', 'Neither', 'Parallel', 'Perpendicular'])
    m1 = random.choice([R(2), R(-3), R(1, 2), R(3, 2), R(-2, 3), R(3), R(-1), R(1), R(-1, 2)])
    m2 = m1 if want == 'Parallel' else (-1 / m1 if want == 'Perpendicular' else random.choice([m1 + 1, -m1, 2 * m1]))
    if want == 'Neither' and (m2 == m1 or m1 * m2 == -1): return None
    b1, b2 = rnz(-6, 6), rnz(-6, 6)
    if want == 'Parallel' and b1 == b2: return None
    t1 = slint(m1, b1)
    if random.random() < .5:                       # show line 2 in standard form: scale to integers
        den = m2.q; A = -m2 * den; B = den; C = b2 * den
        t2 = std(A, B, C)
        if abs(A) > 9 or abs(C) > 40: return None
        if want == 'Parallel' and same_line(t1, t2): return None
    else: t2 = slint(m2, b2)
    s1, s2 = slope_of(t1), slope_of(t2)
    q = f'Are the lines {t1} and {t2} parallel, perpendicular, or neither?'
    truth = cls_of(s1, s2, same_line(t1, t2)); assert truth == want, (truth, want)
    steps = [S_('Goal: write both equations as y = mx + b and compare the slopes.', 'In slope-intercept form the slope is easy to see. Parallel lines have equal slopes; perpendicular lines have slopes that multiply to −1.'),
             S_(f'Line 1 is already in slope-intercept form' if '=' in t1 and t1.startswith('y =') else 'Solve line 1 for y', 'Read the coefficient of x.', f'm₁ = {fm(s1)}'),
             S_(f'Line 2: slope-intercept form' if t2.startswith('y =') else 'Solve line 2 for y', 'If it is in the form Ax + By = C, solve for y or use m = −A/B.', slint(s2, yint_of(t2)) if not t2.startswith('y =') else f'm₂ = {fm(s2)}')] + classify_steps(s1, s2, want, None, None)[3:]
    wr = [(l, {'Parallel': 'the slopes are not equal', 'Perpendicular': 'the slopes do not multiply to −1', 'Neither': 'the slopes show a relationship', 'The same line': 'the equations do not describe the same line'}[l]) for l in LBL if l != want]
    return finish('11.4', q, want, wr, steps, pr='Compare the slopes:')

def mk_114_pt():
    m = random.choice([R(2), R(-3), R(3), R(-2), R(1, 2), R(-1, 2), R(2, 3), R(-3, 4), R(4), R(-1), R(3, 2), R(-5)])
    x1 = random.choice([v for v in range(-6, 7) if v != 0 and (R(v) * m).q == 1]); y1 = random.randint(-8, 8)
    b = y1 - m * x1
    if b == 0 or abs(b) > 14: return None
    q = f'Write the equation of the line with slope {fm(m)} that passes through {pt(x1, y1)}. Use slope-intercept form.'
    ans = slint(m, b)
    wr = [(slint(m, y1 + m * x1), 'added m·x instead of subtracting it when solving for b'), (slint(m, y1), 'used the y-coordinate as the intercept'), (slint(m, -b), 'sign error on b'), (slint(m, y1 - x1), 'subtracted x instead of m·x')]
    steps = [S_('Goal: find b so that y = mx + b passes through the point.', 'We know m. The point gives an x and a y to substitute, which leaves one unknown, b.', 'y = mx + b'),
             S_(f'Substitute m = {fm(m)}, x = {fm(x1)}, y = {fm(y1)}', 'Use parentheses around negative numbers.', f'{fm(y1)} = {fm(m)}({fm(x1)}) + b'),
             S_('Multiply', f'{fm(m)}·({fm(x1)}) = {fm(m * x1)}.', f'{fm(y1)} = {fm(m * x1)} + b'),
             S_(f'{"Subtract" if m * x1 > 0 else "Add"} {fm(abs(m * x1))} on both sides', 'Get b alone.', f'b = {fm(b)}'),
             S_('Write the equation with m and b', 'Put the slope and the intercept back into y = mx + b.', ans),
             S_('Check: does the line pass through the point?', f'Substitute x = {fm(x1)}: y = {fm(m)}({fm(x1)}) + {paren(b)} = {fm(m * x1 + b)}. That is the y-coordinate {fm(y1)}, so yes.')]
    assert slope_of(ans) == m and holds(eq_of(ans), x1, y1)
    wr = [(t, w) for t, w in wr if t != ans and not holds(eq_of(t), x1, y1) and not same_line(t, ans)]
    return finish('11.4', q, ans, wr, steps)

# ===================================================================== 11.5 Point-slope formula
def mk_115_ps():
    m = random.choice([R(2), R(-3), R(3), R(-2), R(1, 2), R(-1, 2), R(2, 3), R(-3, 4), R(4), R(-1), R(3, 2), R(-5), R(1)])
    x1, y1 = random.randint(-7, 7), random.randint(-7, 7)
    if x1 == 0 or y1 == 0: return None
    q = f'Use the point-slope formula to write an equation of the line with slope {fm(m)} through {pt(x1, y1)}.'
    ans = ptslope(m, x1, y1)
    wr = [(ptslope(m, -x1, y1), 'used the wrong sign for x₁ (the formula subtracts it)'), (ptslope(m, x1, -y1), 'used the wrong sign for y₁ (the formula subtracts it)'), (ptslope(m, y1, x1), 'swapped the x and y coordinates of the point'), (ptslope(m, -x1, -y1), 'used the wrong signs for both coordinates')]
    steps = [S_('Goal: fill in the point-slope formula.', 'The point-slope formula starts from a known point (x₁, y₁) and the slope m. The line must pass through the point, so subtract the point’s coordinates.', 'y − y₁ = m(x − x₁)'),
             S_(f'Identify m, x₁ and y₁', f'The slope is {fm(m)}; the point {pt(x1, y1)} gives x₁ = {fm(x1)} and y₁ = {fm(y1)}.', f'm = {fm(m)},  x₁ = {fm(x1)},  y₁ = {fm(y1)}'),
             S_('Substitute', 'Subtracting a negative number turns into adding: y − (−3) is y + 3.', f'y − {paren(y1)} = {fm(m)}(x − {paren(x1)})'),
             S_('Simplify the double signs', 'Replace − (−n) by + n. Do not change anything else.', ans),
             S_('Check: does the point satisfy the equation?', f'Put x = {fm(x1)} and y = {fm(y1)}: both sides become 0, so the line passes through {pt(x1, y1)}.')]
    assert slope_of(ans) == m and holds(eq_of(ans), x1, y1)
    wr = [(t, w) for t, w in wr if t != ans and not same_line(t, ans)]
    return finish('11.5', q, ans, wr, steps)

def mk_115_two():
    m = random.choice([R(2), R(-3), R(3), R(-2), R(1), R(-1), R(4), R(1, 2), R(-1, 2)]); b = rnz(-7, 7)
    dx = m.q * random.choice([1, 2]); x1 = random.randint(-4, 2); x2 = x1 + dx
    y1, y2 = m * x1 + b, m * x2 + b
    if any(abs(v) > 12 for v in (y1, y2)) or R(y1).q != 1: return None
    y1, y2 = int(y1), int(y2)
    q = f'Write an equation of the line through {lines_text(x1, y1, x2, y2)}. Give the answer in slope-intercept form.'
    ans = slint(m, b)
    wr = [(slint(-m, b), 'subtracted the coordinates in a different order on top and bottom'), (slint(1 / m, b), 'used run over rise for the slope'), (slint(m, y1), 'used a y-coordinate as the intercept'), (slint(m, b + 1 if b + 1 != 0 else b - 1), 'arithmetic slip finding b')]
    steps = [S_('Goal: find the slope first, then a point to get b.', 'Two points give the slope. Then use either point in the point-slope formula and simplify.', 'm = (y₂ − y₁)/(x₂ − x₁)'),
             S_('Find the slope', f'Subtract in the same order on top and bottom.', f'm = ({fm(y2)} − {paren(y1)})/({fm(x2)} − {paren(x1)}) = {fm(m)}'),
             S_(f'Use the point {pt(x1, y1)} in the point-slope formula', 'Either point works. Pick the one with easier numbers.', ptslope(m, x1, y1)),
             S_('Distribute the slope, then solve for y', 'Multiply m by both terms inside the parentheses, then move the constant to the right.', ans),
             S_('Check: the other point', f'Substitute x = {fm(x2)}: y = {fm(m)}({fm(x2)}) + {paren(b)} = {fm(m * x2 + b)}, which is the y-coordinate {fm(y2)}. Both points lie on the line.')]
    assert slope_of(ans) == m and holds(eq_of(ans), x1, y1) and holds(eq_of(ans), x2, y2)
    wr = [(t, w) for t, w in wr if t != ans and not (holds(eq_of(t), x1, y1) and holds(eq_of(t), x2, y2))]
    return finish('11.5', q, ans, wr, steps)

def mk_115_pp():
    par = random.random() < .5
    m1 = random.choice([R(2), R(-3), R(1, 2), R(3), R(-2), R(2, 3), R(-1, 2), R(-3, 2), R(4)])
    m2 = m1 if par else -1 / m1
    x1 = random.choice([v for v in range(-6, 7) if v != 0 and (m2 * v).q == 1]); y1 = random.randint(-7, 7)
    b2 = y1 - m2 * x1; b1 = rnz(-6, 6)
    if b2 == 0 or abs(b2) > 14 or b2 == b1 and par: return None
    given = slint(m1, b1)
    if random.random() < .5 and m1.q > 1: given = std(-m1 * m1.q, m1.q, b1 * m1.q)
    q = f'Write an equation of the line {"parallel" if par else "perpendicular"} to {given} that passes through {pt(x1, y1)}. Give the answer in slope-intercept form.'
    ans = slint(m2, b2)
    wr = [(slint(m1 if not par else -1 / m1, y1 - (m1 if not par else -1 / m1) * x1), 'used the wrong slope: parallel lines have equal slopes, perpendicular lines have negative reciprocal slopes'),
          (slint(m2, y1 + m2 * x1), 'added m·x instead of subtracting it when solving for b'), (slint(-m2, y1 + m2 * x1) if not par else slint(1 / m1, y1 - x1 / m1) , 'sign error with the slope'), (slint(m2, -b2), 'sign error on b')]
    sg = slope_of(given); assert sg == m1
    steps = [S_('Goal: find the new line’s slope from the given line, then use the point.', 'The new line needs two things: a slope and a point on it. The point is given. The slope comes from the old line.'),
             S_('Find the slope of the given line', 'Read it from slope-intercept form (solve for y first if needed).', f'm₁ = {fm(m1)}'),
             S_('Parallel: same slope' if par else 'Perpendicular: flip the fraction and change the sign', 'Parallel lines have equal slopes.' if par else 'The slopes of perpendicular lines are negative reciprocals.', f'm₂ = {fm(m2)}'),
             S_(f'Use the point-slope formula with {pt(x1, y1)}', 'The new line passes through the given point.', ptslope(m2, x1, y1)),
             S_('Simplify to slope-intercept form', 'Distribute, then move the constant to the right side.', ans),
             S_('Check: slope and point', f'The slope is {fm(m2)} ({"equal to" if par else "the negative reciprocal of"} {fm(m1)}), and at x = {fm(x1)} the equation gives y = {fm(y1)}.')]
    assert slope_of(ans) == m2 and holds(eq_of(ans), x1, y1) and ((m2 == m1) if par else (m1 * m2 == -1))
    wr = [(t, w) for t, w in wr if t != ans and not (slope_of(t) == m2 and holds(eq_of(t), x1, y1))]
    return finish('11.5', q, ans, wr, steps)

def mk_115_std():
    m = random.choice([R(2), R(-3), R(3), R(-2), R(1, 2), R(-1, 2), R(2, 3), R(-3, 4), R(4), R(-1), R(1)])
    x1 = random.randint(-5, 5); y1 = random.randint(-5, 5)
    if x1 == 0 or y1 == 0: return None
    given = ptslope(m, x1, y1)
    A, B, C = coeffs(eq_of(given))
    if abs(A) > 12 or abs(C) > 40: return None
    ans = std(A, B, C)
    q = f'Write {given} in standard form Ax + By = C, with A positive and no fractions.'
    wr = [(std(A, B, C + 2 * A), 'sign error when combining the constants'), (std(A, -B, C), 'sign error on the y term'), (std(A * 1, B, -C) if C != 0 else std(A, B, 1), 'sign error on the constant'), (std(B if B > 0 else -B, A if B > 0 else -A, C), 'swapped the x and y coefficients')]
    den = m.q
    steps = [S_('Goal: get all variable terms on the left and the constant alone on the right.', 'Standard form is Ax + By = C. Use whole numbers, and make A positive.', 'Ax + By = C')]
    if den > 1: steps.append(S_(f'Multiply both sides by {den} to clear the fraction', 'Every term gets multiplied, including y − y₁.', f'{den}({shift(y1, "y")}) = {fr(m * den)}({shift(x1, "x")})'))
    steps += [S_('Distribute on both sides', 'Multiply the number outside by each term inside.', f'{coef(den, "y")} {"+" if -den * y1 > 0 else MINUS} {fm(abs(den * y1))} = {coef(m * den, "x")} {"+" if -m * den * x1 > 0 else MINUS} {fm(abs(m * den * x1))}'),
              S_('Move the x term to the left and the constant to the right', 'Add or subtract the same thing on both sides.', ans),
              S_('Check: the original point still works', f'Substitute {pt(x1, y1)}: {fm(A)}({fm(x1)}) + {fm(B)}({fm(y1)}) = {fm(A * x1 + B * y1)}, and C = {fm(C)}.')]
    assert same_line(given, ans) and holds(eq_of(ans), x1, y1) and A > 0
    wr = [(t, w) for t, w in wr if t != ans and not same_line(t, given)]
    return finish('11.5', q, ans, wr, steps)

SECTIONS2 = [('11.2', 'Linear Equations in Two Variables', [(mk_112_pair, 5), (mk_112_missing, 4), (mk_112_int, 4), (mk_112_hv, 3)]),
             ('11.3', 'Slope of a Line and Rate of Change', [(mk_113_slope, 6), (mk_113_pp, 4), (mk_113_cls, 3), (mk_113_rate, 3)]),
             ('11.4', 'Slope-Intercept Form of a Linear Equation', [(mk_114_read, 4), (mk_114_write, 3), (mk_114_conv, 3), (mk_114_cls, 3), (mk_114_pt, 3)]),
             ('11.5', 'Point-Slope Formula', [(mk_115_ps, 4), (mk_115_two, 4), (mk_115_pp, 4), (mk_115_std, 3)])]

def main(only=None):
    for sec, title, makers in SECTIONS2:
        if only and sec not in only: continue
        for mk, n in makers: fill(sec, mk, n)
    bank = [dict(sec=s, title=t, items=[i for i in ITEMS if i['sec'] == s]) for s, t, _ in SECTIONS2 if not only or s in only]
    return bank

if __name__ == '__main__':
    bank = main()
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(bank, open(os.path.join(here, 'bank2_ch11.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('KEPT per section:', dict(KEPT)); print('DROPPED:', dict(DROPS)); print('TOTAL kept', len(ITEMS))
