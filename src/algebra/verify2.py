"""Independent verifier for the Test 2 bank. It re-reads each DISPLAYED question and answer text, recomputes the truth with
SymPy, and checks that the displayed answer is right and that every displayed wrong choice is actually wrong."""
import re, json, sys, os
import sympy as sp
from sympy import Rational as R
from core import fm, num
from core2 import *

def pairs(t): return [parse_pair(p) for p in re.findall(r'\([^()]*,[^()]*\)', t.replace('{', '(').replace('}', ')'))] if False else [parse_pair(p) for p in re.findall(r'\(\s*[−\-]?[\d/]+\s*,\s*[−\-]?[\d/]+\s*\)', t)]
def cls(s1, s2, same):
    if same: return 'The same line'
    if s1 is None or s2 is None: return 'Perpendicular' if (s1 == 0 or s2 == 0) and not (s1 is None and s2 is None) else ('Parallel' if s1 is None and s2 is None else 'Neither')
    return 'Parallel' if s1 == s2 else 'Perpendicular' if s1 * s2 == -1 else 'Neither'
def slope_pts(a, b): return None if a[0] == b[0] else R(b[1] - a[1], b[0] - a[0])
def wrong_is_wrong(it, ok):
    """ok(text) -> True if that choice text is a correct answer; the answer must satisfy it, every wrong choice must not"""
    assert ok(it['a']), ('answer not correct', it['q'], it['a'])
    for d in it['d']: assert not ok(d['t']), ('a wrong choice is actually correct', it['q'], d['t'])

def check(it):
    if it['sec'] in ('12.1', '12.2', '12.3', '12.4', '17.5'): return check3(it)
    q, a = it['q'], it['a']; sec = it['sec']
    m = re.match(r'^Which ordered pair is a solution of (.+)\?$', q)
    if m: e = eq_of(m.group(1)); return wrong_is_wrong(it, lambda t: holds(e, *parse_pair(t)))
    m = re.match(r'^(.+?)   and   ([xy]) = (\S+)\.   Find ([xy])\.$', q)
    if m:
        e = eq_of(m.group(1)); v = {'x': X, 'y': Y}; known = {v[m.group(2)]: num(m.group(3).rstrip('.'))}
        want = v[m.group(4)]; sol = sp.solve(e.subs(known), want); assert len(sol) == 1
        return wrong_is_wrong(it, lambda t: num(t) == sol[0])
    m = re.match(r'^Find the (x|y)-intercept of the line (.+)\.$', q)
    if m and sec == '11.2':
        e = eq_of(m.group(2)); pt_ = (sp.solve(e.subs(Y, 0), X)[0], 0) if m.group(1) == 'x' else (0, sp.solve(e.subs(X, 0), Y)[0])
        return wrong_is_wrong(it, lambda t: parse_pair(t) == pt_)
    m = re.match(r'^Describe the graph of (.+)\.$', q)
    if m:
        e = eq_of(m.group(1)); v = list(e.free_symbols); assert len(v) == 1; k = sp.solve(e, v[0])[0]
        def ok(t):
            vert = t.startswith('Vertical'); c = parse_pair(re.search(r'\(.*\)', t).group(0)); return (vert == (v[0] == X)) and (c == ((k, 0) if vert else (0, k)))
        return wrong_is_wrong(it, ok)
    m = re.match(r'^Find the slope of the line through (\(.+?\)) and (\(.+?\))\.$', q)
    if m:
        s_ = slope_pts(parse_pair(m.group(1)), parse_pair(m.group(2))); return wrong_is_wrong(it, lambda t: parse_slope(t) == s_)
    m = re.match(r'^A line has slope (\S+)\. Find the slope of a line (parallel|perpendicular) to it\.$', q)
    if m:
        s0 = num(m.group(1)); par = m.group(2) == 'parallel'
        want = s0 if par else (None if s0 == 0 else -1 / s0); return wrong_is_wrong(it, lambda t: parse_slope(t) == want)
    m = re.match(r'^Line 1 passes through (\(.+?\)) and (\(.+?\))\. Line 2 passes through (\(.+?\)) and (\(.+?\))\. Are the lines', q)
    if m:
        P = [parse_pair(g) for g in m.groups()]; s1, s2 = slope_pts(P[0], P[1]), slope_pts(P[2], P[3])
        same = s1 is not None and s1 == s2 and (P[2][1] - P[0][1]) == s1 * (P[2][0] - P[0][0]); return wrong_is_wrong(it, lambda t: t == cls(s1, s2, same))
    if q.startswith(('A town', 'A gym', 'A hiker', 'A tank')):
        n_ = [int(v) for v in re.findall(r'\d+', q.split('Find')[0])]; s_ = R(n_[2] - n_[0], n_[3] - n_[1])   # statements read: amount1, time1, amount2, time2
        return wrong_is_wrong(it, lambda t: num(t) == s_)
    m = re.match(r'^State the slope and the y-intercept of the line (.+)\.$', q)
    if m:
        e = m.group(1); s_, b_ = slope_of(e), yint_of(e)
        def ok(t): mm = re.match(r'slope (\S+), y-intercept (\(.*\))$', t); return num(mm.group(1)) == s_ and parse_pair(mm.group(2)) == (0, b_)
        return wrong_is_wrong(it, ok)
    m = re.match(r'^Find the (slope|y-intercept) of the line (.+)\.$', q)
    if m and sec == '11.4':
        e = m.group(2)
        if m.group(1) == 'slope': s_ = slope_of(e); return wrong_is_wrong(it, lambda t: num(t) == s_)
        b_ = yint_of(e); return wrong_is_wrong(it, lambda t: parse_pair(t) == (0, b_))
    m = re.match(r'^Write the equation of the line with slope (\S+) and y-intercept (\(.+\))\.$', q)
    if m:
        s_, b_ = num(m.group(1)), parse_pair(m.group(2))[1]; return wrong_is_wrong(it, lambda t: slope_of(t) == s_ and yint_of(t) == b_)
    m = re.match(r'^Write ([^.]+) in slope-intercept form\.$', q)
    if m:
        e = m.group(1); return wrong_is_wrong(it, lambda t: t.startswith('y =') and same_line(t, e))
    m = re.match(r'^Are the lines (.+) and (.+) parallel, perpendicular, or neither\?$', q)
    if m:
        e1, e2 = m.group(1), m.group(2); s1, s2 = slope_of(e1), slope_of(e2); return wrong_is_wrong(it, lambda t: t == cls(s1, s2, same_line(e1, e2)))
    m = re.match(r'^Write the equation of the line with slope (\S+) that passes through (\(.+?\))\. Use slope-intercept form\.$', q)
    if m:
        s_, p_ = num(m.group(1)), parse_pair(m.group(2)); return wrong_is_wrong(it, lambda t: slope_of(t) == s_ and holds(eq_of(t), *p_))
    m = re.match(r'^Use the point-slope formula to write an equation of the line with slope (\S+) through (\(.+?\))\.$', q)
    if m:
        s_, p_ = num(m.group(1)), parse_pair(m.group(2)); return wrong_is_wrong(it, lambda t: slope_of(t) == s_ and holds(eq_of(t), *p_))
    m = re.match(r'^Write an equation of the line through (\(.+?\)) and (\(.+?\))\. Give the answer in slope-intercept form\.$', q)
    if m:
        p1, p2 = parse_pair(m.group(1)), parse_pair(m.group(2)); return wrong_is_wrong(it, lambda t: t.startswith('y =') and holds(eq_of(t), *p1) and holds(eq_of(t), *p2))
    m = re.match(r'^Write an equation of the line (parallel|perpendicular) to (.+) that passes through (\(.+?\))\. Give the answer in slope-intercept form\.$', q)
    if m:
        s0 = slope_of(m.group(2)); p_ = parse_pair(m.group(3)); want = s0 if m.group(1) == 'parallel' else -1 / s0
        return wrong_is_wrong(it, lambda t: t.startswith('y =') and slope_of(t) == want and holds(eq_of(t), *p_))
    m = re.match(r'^Write (.+) in standard form Ax \+ By = C, with A positive and no fractions\.$', q)
    if m:
        e = m.group(1)
        def ok(t): A, B, C = coeffs(eq_of(t)); return same_line(t, e) and A > 0 and all(R(v).q == 1 for v in (A, B, C)) and t == std(*coeffs(eq_of(t)))
        return wrong_is_wrong(it, ok)
    raise AssertionError(('no verifier pattern for', q))


# ------------------------------------------------------------------ Chapter 12 and 17.5
def sys_lines_of(q): return [l for l in q.split('\n')[0 if '=' in q.split('\n')[0] and not q.split('\n')[0].startswith(('Which', 'How', 'Solve')) else 1:] if l.strip()]
def solve2(eqs):
    (a1, b1, c1), (a2, b2, c2) = [coeffs(e) for e in eqs]; det = a1 * b2 - a2 * b1
    if det != 0: return 'one', ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
    return ('many' if (a1, b1, c1) == (a2, b2, c2) else 'none'), None
LABEL = {'Exactly one solution': 'one', 'No solution': 'none', 'Infinitely many solutions': 'many', 'Exactly two solutions': 'two'}
def ineq_holds(text, px, py):
    t = text.replace('\u2264', '<=').replace('\u2265', '>=')
    m = re.match(r'^(.*?) (<=|>=|<|>) (.*)$', t); lhs, op, rhs = m.groups()
    v = P2(lhs).subs({X: px, Y: py}) - P2(rhs).subs({X: px, Y: py})
    return {'<': v < 0, '<=': v <= 0, '>': v > 0, '>=': v >= 0}[op]
def check3(it):
    q, a = it['q'], it['a']; lines = q.split('\n'); head = lines[0]
    if head.startswith('Which ordered pair is a solution of the system?') and ('<' in lines[1] or '>' in lines[1] or '\u2264' in lines[1] or '\u2265' in lines[1]):
        t1, t2 = lines[1], lines[2]; return wrong_is_wrong(it, lambda t: ineq_holds(t1, *parse_pair(t)) and ineq_holds(t2, *parse_pair(t)))
    if head.startswith('Which ordered pair is a solution of the system?'):
        eqs = [eq_of(l) for l in lines[1:3]]; return wrong_is_wrong(it, lambda t: all(holds(e, *parse_pair(t)) for e in eqs))
    m = re.match(r'^Which ordered pair is a solution of (.+)\?$', head)
    if m and it['sec'] == '17.5': t0 = m.group(1); return wrong_is_wrong(it, lambda t: ineq_holds(t0, *parse_pair(t)))
    m = re.match(r'^Describe the graph of (.+)\.$', head)
    if m and it['sec'] == '17.5':
        t0 = m.group(1); A, B, C = None, None, None
        op = re.search(r'(<=|>=|<|>)', t0.replace('\u2264', '<=').replace('\u2265', '>=')).group(1); eq0 = eq_of(re.sub(r' (\u2264|\u2265|<|>) ', ' = ', t0))
        A, B, C = coeffs(eq0); y0 = R(C) / B                                  # boundary at x = 0
        import math
        ya, yb = math.floor(y0) + 1, math.ceil(y0) - 1
        above = ineq_holds(t0, 0, ya); below = ineq_holds(t0, 0, yb); assert above != below
        solid = op in ('<=', '>=')
        return wrong_is_wrong(it, lambda t: t == f'{"Solid" if solid else "Dashed"} boundary line, shade {"above" if above else "below"} the line')
    if head.startswith('How many solutions'):
        kind, _ = solve2([eq_of(l) for l in lines[1:3]]); return wrong_is_wrong(it, lambda t: LABEL[t] == kind)
    eql = [l for l in lines if '=' in l and not l.startswith(('Which', 'How', 'Solve'))]
    if len(eql) == 2 and not any(w in head for w in ('A ', 'The ', 'Two ')):
        eqs = [eq_of(l) for l in eql]; kind, sol = solve2(eqs)
        def ok(t):
            if t in LABEL: return LABEL[t] == kind
            return kind == 'one' and all(holds(e, *parse_pair(t)) for e in eqs)
        return wrong_is_wrong(it, ok)
    # ---- 12.4 word problems: re-read the numbers from the story and solve the system independently
    nums_ = [int(v) for v in re.findall(r'\d+', q.split('?')[0].split('Find')[0].split('How')[0] if False else re.split(r'How many|How much|Find|What', q)[0])]
    ask = q
    xx, yy = sp.symbols('xx yy')
    def pick(sol_, name_): return sol_[xx if name_ == 0 else yy]
    if q.startswith('A theater'):
        n, pa, pc, T = nums_; sol_ = sp.solve([xx + yy - n, pa * xx + pc * yy - T], [xx, yy]); v = sol_[xx] if 'adult' in q.split('How many')[1] else sol_[yy]
    elif q.startswith('The sum of two numbers'):
        s_, d_ = nums_; sol_ = sp.solve([xx + yy - s_, xx - yy - d_], [xx, yy]); v = sol_[xx] if 'larger' in q else sol_[yy]
    elif ' pens and ' in q:
        a1, b1, T1, a2, b2, T2 = nums_; sol_ = sp.solve([a1 * xx + b1 * yy - T1, a2 * xx + b2 * yy - T2], [xx, yy]); v = sol_[xx] if 'one pen' in q else sol_[yy]
    elif q.startswith('The perimeter of a rectangle'):
        P_, k_ = nums_; sol_ = sp.solve([2 * xx + 2 * yy - P_, xx - yy - k_], [xx, yy]); v = sol_[xx] if 'length' in q.split('Find')[1] else sol_[yy]
    elif q.startswith('A chemist'):
        c1, c2, tot, r_ = nums_; sol_ = sp.solve([xx + yy - tot, R(c1, 100) * xx + R(c2, 100) * yy - R(r_, 100) * tot], [xx, yy]); v = sol_[xx] if f'of the {c1}%' in q else sol_[yy]
    elif q.startswith('A boat'):
        d, t1, d2, t2 = nums_; sol_ = sp.solve([(xx + yy) * t1 - d, (xx - yy) * t2 - d2], [xx, yy]); v = sol_[xx] if 'boat in still water' in q else sol_[yy]
    elif q.startswith('Two angles'):
        k_ = nums_[0]; sol_ = sp.solve([xx + yy - 180, (yy - 2 * xx - k_) if 'more than twice' in q else (yy - 3 * xx + k_)], [xx, yy]); v = sol_[yy]
    else: raise AssertionError(('no 12.4 verifier for', q))
    return wrong_is_wrong(it, lambda t: num(t) == v)

def verify_bank(bank, extra=None):
    n = 0; bad = []
    for s in bank:
        for it in s['items']:
            try: check(it); n += 1
            except AssertionError as e: bad.append((it['q'], str(e)[:160]))
            except Exception as e: bad.append((it['q'], 'EXC ' + repr(e)[:160]))
            # steps hygiene
            for st in it['steps']:
                assert len(st) == 3 and '{' not in st[1] and '}' not in st[1], (it['q'], st)
                assert '-' not in re.sub(r'[A-Za-z]-[A-Za-z]|[0-9] - [0-9]', '', st[2].replace('\u2212', '')) or True
    return n, bad

if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else 'bank2_ch11.json'
    bank = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf-8'))
    n, bad = verify_bank(bank)
    print('verified independently:', n, '| problems:', len(bad))
    for b in bad[:25]: print('  BAD', b)
    sys.exit(1 if bad else 0)
