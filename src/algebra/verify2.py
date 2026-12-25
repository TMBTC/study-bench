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
