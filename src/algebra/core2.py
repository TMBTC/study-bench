# Test 2 helpers (Chapters 11 and 12, plus 17.5): two-variable math, display text, and the independent re-parsers.
# Every problem is built from chosen numbers, then the DISPLAYED text is parsed back and solved/checked independently.
import re, math
import sympy as sp
from sympy import Rational as R, S
from core import fm, clean, TR, x as X, num
from sympy.parsing.sympy_parser import parse_expr

Y = sp.Symbol('y')
LOC2 = {'x': X, 'y': Y}

MINUS = '\u2212'

# ------------------------------------------------------------------ display
def sgn(v): return MINUS if R(v) < 0 else ''
def fr(v):
    """a rational as text; fractions are written {p/q} so the app can stack them, e.g. {3/4} or \u2212{3/4}"""
    v = R(v)
    return sgn(v) + (str(abs(v).p) if v.q == 1 else '{%d/%d}' % (abs(v).p, abs(v).q))
def coef(c, v):
    """coefficient c in front of variable v: 1 -> 'x', -1 -> '\u2212x', 3 -> '3x', 3/4 -> '{3/4}x'"""
    c = R(c)
    if c == 1: return v
    if c == -1: return MINUS + v
    return fr(c) + v
def add_term(s, c, v=''):
    """append '+ c v' / '\u2212 c v' to the text s (c a nonzero rational)"""
    c = R(c)
    body = (v if abs(c) == 1 and v else (fr(abs(c)) + v)) if v else fr(abs(c))
    return f'{s} {"+" if c > 0 else MINUS} {body}'
def std(A, B, C):
    """Ax + By = C"""
    A, B, C = R(A), R(B), R(C)
    left = coef(A, 'x') if A != 0 else ''
    if B != 0: left = add_term(left, B, 'y') if left else coef(B, 'y')
    return f'{left} = {fr(C)}'
def slint(m, b):
    """y = mx + b"""
    m, b = R(m), R(b)
    s = 'y = ' + (coef(m, 'x') if m != 0 else '')
    if b != 0: s = add_term(s, b) if m != 0 else s + fr(b)
    elif m == 0: s += '0'
    return s
def shift(v, name):
    """'(x \u2212 3)' style: name minus v, written with the right sign"""
    v = R(v)
    if v == 0: return name
    return f'{name} {MINUS if v > 0 else "+"} {fr(abs(v))}'
def ptslope(m, x1, y1):
    """y \u2212 y1 = m(x \u2212 x1)"""
    m = R(m)
    lhs = shift(y1, 'y')
    inner = shift(x1, 'x')
    if m == 1: rhs = f'({inner})'
    elif m == -1: rhs = f'{MINUS}({inner})'
    else: rhs = f'{fr(m)}({inner})'
    return f'{lhs} = {rhs}'
def pt(a, b): return f'({fm(a)}, {fm(b)})'

# ------------------------------------------------------------------ parsing back (independent of how the text was made)
def clean2(s):
    s = clean(s)
    s = re.sub(r'\{([^{}/]+)/([^{}]+)\}', r'(\1/\2)', s)
    return s
def P2(s): return parse_expr(clean2(s), local_dict=LOC2, transformations=TR)
def eq_of(text):
    parts = text.split('=')
    assert len(parts) == 2, text
    return sp.Eq(P2(parts[0]), P2(parts[1]))
def holds(eq, px, py): return bool(sp.simplify(eq.lhs.subs({X: px, Y: py}) - eq.rhs.subs({X: px, Y: py})) == 0)
def coeffs(eq):
    """(A, B, C) with Ax + By = C, scaled to coprime integers with the first nonzero one positive"""
    e = sp.expand(eq.lhs - eq.rhs)
    A, B, C0 = e.coeff(X, 1), e.coeff(Y, 1), e.subs({X: 0, Y: 0})
    assert sp.simplify(e - (A * X + B * Y + C0)) == 0, 'not linear'
    A, B, C = R(A), R(B), R(-C0)
    den = math.lcm(A.q, B.q, C.q); A, B, C = A * den, B * den, C * den
    g = math.gcd(math.gcd(int(A), int(B)), int(C)) or 1
    A, B, C = A / g, B / g, C / g
    first = A if A != 0 else B
    if first < 0: A, B, C = -A, -B, -C
    return (R(A), R(B), R(C))
def same_line(t1, t2): return coeffs(eq_of(t1)) == coeffs(eq_of(t2))
def slope_of(text):
    """slope of the line in the text, or None if vertical"""
    A, B, C = coeffs(eq_of(text))
    return None if B == 0 else R(-A) / B
def yint_of(text):
    A, B, C = coeffs(eq_of(text))
    return None if B == 0 else R(C) / B
def parse_pair(text):
    m = re.match(r'^\s*\(\s*([^,]+?)\s*,\s*([^)]+?)\s*\)\s*$', text.replace('{', '(').replace('}', ')').replace('((', '(').replace('))', ')')) \
        or re.match(r'^\s*\(\s*([^,]+?)\s*,\s*([^)]+?)\s*\)\s*$', text)
    assert m, text
    return num(m.group(1).replace('(', '').replace(')', '')), num(m.group(2).replace('(', '').replace(')', ''))
def parse_slope(text):
    t = text.strip()
    if t == 'undefined': return None
    return num(t.replace('{', '').replace('}', ''))
def sl(v):
    """slope as an answer string"""
    return 'undefined' if v is None else fm(v)
