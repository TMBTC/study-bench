# Shared helpers: number and expression formatting, and the parsers that re-read displayed math for SymPy checks.
# Every item is re-checked by SymPy: the DISPLAYED question text is parsed back into math and solved independently,
# the displayed answer is parsed and compared, and every wrong choice must differ from the answer.
import random, re, json, sys, collections
import sympy as sp
from sympy import Rational as R, S, Interval, Union, FiniteSet, EmptySet, oo, Abs
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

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
