# Lessons for MAT 1033, Test 2 material (11.2 to 11.5, then 12.1 to 12.4 and 17.5).
# Worked examples and check questions are taken from the SymPy-verified generators in gen2.py (same steps the practice shows).
# Every book citation is checked: the excerpt must be found on the cited printed page, and only the page number is shipped.
import json, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, '/tmp/claude-0/s/530239972382/scratchpad')
from core import fm
from core2 import *
import gen2, gen3, verify2
from qcheck import found

random.seed(7331)
import glob
USED = set(it['q'] for fn in glob.glob(os.path.join(HERE, 'bank2_*.json')) for sec in json.load(open(fn, encoding='utf-8')) for it in sec['items'])
def pick(maker, pred=lambda it: True, tries=3000):
    for _ in range(tries):
        gen2.SEEN.clear(); gen3.SEEN.clear()
        try: it = maker()
        except AssertionError: continue
        if it and pred(it) and it['q'] not in USED:
            verify2.check(it); USED.add(it['q']); return it
    raise RuntimeError('no item for ' + maker.__name__)

CITES = []
def cite(pg, ex): CITES.append((pg, ex)); assert found(pg, ex), ('excerpt not on page', pg, ex); return pg
def text(h, *p, pg=None): b = {'t': 'text', 'h': h, 'p': list(p)}; b.update({'pg': pg} if pg else {}); return b
def rule(h, *p, pg=None): b = {'t': 'rule', 'h': h, 'p': list(p)}; b.update({'pg': pg} if pg else {}); return b
def mistakes(*items, h=None): b = {'t': 'mistakes', 'items': [list(i) for i in items]}; b.update({'h': h} if h else {}); return b
def recap(*items): return {'t': 'recap', 'items': list(items)}
def visual(kind, cap=None, h=None, **kw): b = {'t': 'visual', 'kind': kind}; b.update(kw); b.update({'cap': cap} if cap else {}); b.update({'h': h} if h else {}); return b
def exb(it, h=None, lead=None, ans=None):
    b = {'t': 'example', 'q': it['q'], 'steps': it['steps'], 'ans': ans or it['a']}
    if h: b['h'] = h
    lead = lead or it.get('pr')
    if lead: b['lead'] = lead
    return b
def tryb(it, why, lead=None):
    b = {'t': 'try', 'q': it['q'], 'a': it['a'], 'd': it['d'], 'why': why, 'steps': it['steps']}
    lead = lead or it.get('pr')
    if lead: b['lead'] = lead
    return b
def f(v): return float(R(v))
GROUP = 'Test 2: Chapters 11 and 12, 17.5'
L = []

# ===================================================================== 11.2
ex1 = pick(gen2.mk_112_missing, lambda it: 'x = ' in it['q'].split('and')[1])
ex2 = pick(gen2.mk_112_int, lambda it: 'x-intercept' in it['q']); ex3 = pick(gen2.mk_112_int, lambda it: 'y-intercept' in it['q'])
ex4 = pick(gen2.mk_112_hv, lambda it: it['q'].startswith('Describe the graph of x')); ex5 = pick(gen2.mk_112_hv, lambda it: it['q'].startswith('Describe the graph of y'))
t1 = pick(gen2.mk_112_pair); t2 = pick(gen2.mk_112_int, lambda it: 'y-intercept' in it['q']); t3 = pick(gen2.mk_112_hv)
L.append(dict(id='a-11.2', sec='11.2', group=GROUP, tag='11.2', title='Linear equations in two variables', mins=14,
  goal='Decide if an ordered pair is a solution, find intercepts, and recognize horizontal and vertical lines.', book='11.2 Linear Equations in Two Variables, p. 694',
  blocks=[
  text('Two variables, so each solution is a pair', 'In Chapter 10 an equation like 2x + 1 = 7 had one unknown and one answer. An equation like x + y = 4 has two unknowns, so one number is not enough. A solution is an ordered pair (x, y): a value for x and a value for y that together make the equation true.',
       'The order matters. The first number is always x and the second is always y, so (1, 3) and (3, 1) are different pairs.', pg=cite(695, 'is an ordered pair (x, y) that makes the equation a true statement')),
  visual('plane', 'To plot (3, \u22122): start at the origin, go right 3 for x, then down 2 for y. The point (\u22122, 3) is somewhere else entirely.', h='Quick refresher: plotting points',
         pts=[{'x': 3, 'y': -2, 'label': 'A (3, \u22122)', 'dx': 9, 'dy': 16}, {'x': -2, 'y': 3, 'label': 'B (\u22122, 3)', 'dx': 9, 'dy': -9}, {'x': 0, 'y': 4, 'label': 'C (0, 4)', 'dx': 9}, {'x': -4, 'y': 0, 'label': 'D (\u22124, 0)', 'dx': -4, 'dy': -10}]),
  visual('plane', 'Four of the solutions of x + y = 4 are (\u22121, 5), (1, 3), (2, 2) and (4, 0). They all land on one straight line. The line is the picture of every solution.', h='A line is all of the solutions at once',
         lines=[{'m': -1, 'b': 4, 'label': 'x + y = 4', 'lx': 3.3}], pts=[{'x': -1, 'y': 5, 'label': '(\u22121, 5)', 'dx': 8}, {'x': 1, 'y': 3, 'label': '(1, 3)', 'dx': 8}, {'x': 2, 'y': 2, 'label': '(2, 2)', 'dx': 8}, {'x': 4, 'y': 0, 'label': '(4, 0)', 'dx': 8, 'dy': 16}]),
  rule('How to test a pair', 'Replace x with the first number and y with the second, using parentheses so negative signs stay right. Simplify the left side. If it equals the right side, the pair is a solution.', 'Because there are infinitely many solutions, we cannot list them all. The line drawn through them is the set of all solutions.', pg=cite(695, 'the line represents the set of all solutions')),
  exb(ex1, h='Example 1: find the missing coordinate', lead='Substitute the known value, then solve the equation that is left.'),
  rule('Intercepts: where the line meets the axes', 'The x-intercept is where the graph crosses the x-axis. Every point on the x-axis has y = 0, so substitute y = 0 and solve for x. The y-intercept is where the graph crosses the y-axis. Every point there has x = 0, so substitute x = 0 and solve for y.', 'An intercept is a point, so write both coordinates: (a, 0) for the x-intercept and (0, b) for the y-intercept.', pg=cite(698, 'Find the x-intercept(s) by substituting')),
  exb(ex2, h='Example 2: an x-intercept'), exb(ex3, h='Example 3: a y-intercept'),
  rule('Horizontal and vertical lines', 'An equation with only x, like x = 3, is a vertical line: every point on it has x = 3, and y can be anything. An equation with only y, like y = \u22122, is a horizontal line: every point on it has y = \u22122, and x can be anything.', pg=cite(700, 'A vertical line can be represented by an equation of the form x = k')),
  visual('plane', 'x = 3 crosses the x-axis at 3 and stands straight up. y = \u22122 crosses the y-axis at \u22122 and lies flat.', lines=[{'x': 3, 'label': 'x = 3', 'color': '#0a6c8f'}, {'m': 0, 'b': -2, 'label': 'y = \u22122', 'color': '#b3362d', 'lx': -4}]),
  exb(ex4, h='Example 4: a vertical line'), exb(ex5, h='Example 5: a horizontal line'),
  tryb(t1, 'Substitute each pair into the left side. Only the correct pair makes it equal the right side.'), tryb(t2, 'For a y-intercept, set x = 0 and solve for y. Write the answer as (0, y).'), tryb(t3, 'Only x means vertical. Only y means horizontal.'),
  mistakes(('Writing a pair in the wrong order, as (y, x).', 'x always comes first. If you are unsure, say \u201cx first, then y\u201d out loud.'),
           ('Dropping parentheses when substituting a negative number: 3x with x = \u22122 is 3(\u22122), not 3\u22122.', 'Always put parentheses around the number you substitute.'),
           ('Giving an intercept as just a number or mixing up which variable is 0.', 'x-intercept: set y = 0. y-intercept: set x = 0. Write the answer as a point.'),
           ('Mixing up vertical and horizontal: x = 3 is vertical, y = 3 is horizontal.', 'Ask which axis the line crosses: x = 3 crosses the x-axis at 3.')),
  recap('A solution of an equation in x and y is an ordered pair (x, y).', 'Test a pair by substituting it; both sides must be equal.', 'x-intercept: set y = 0. y-intercept: set x = 0. Intercepts are points.', 'x = k is a vertical line. y = k is a horizontal line.')]))

# ===================================================================== 11.3
s1 = pick(gen2.mk_113_slope, lambda it: it['kind'] == 'num' and it['a'].startswith('\u2212') and '/' in it['a'])
s2 = pick(gen2.mk_113_slope, lambda it: it['kind'] == 'num' and '/' not in it['a'] and not it['a'].startswith('\u2212'))
s3 = pick(gen2.mk_113_slope, lambda it: it['a'] == '0'); s4 = pick(gen2.mk_113_slope, lambda it: it['a'] == 'undefined')
c1 = pick(gen2.mk_113_cls, lambda it: it['a'] == 'Perpendicular'); c2 = pick(gen2.mk_113_cls, lambda it: it['a'] == 'Neither')
r1 = pick(gen2.mk_113_rate)
q1 = pick(gen2.mk_113_slope, lambda it: it['kind'] == 'num'); q2 = pick(gen2.mk_113_pp, lambda it: 'perpendicular' in it['q'] and it['kind'] == 'num'); q3 = pick(gen2.mk_113_cls, lambda it: it['a'] == 'Parallel')
L.append(dict(id='a-11.3', sec='11.3', group=GROUP, tag='11.3', title='Slope of a line', mins=16,
  goal='Find the slope from two points, tell positive, negative, zero and undefined apart, and use slopes for parallel and perpendicular lines.', book='11.3 Slope of a Line and Rate of Change, p. 711',
  blocks=[
  text('Slope measures steepness', 'Slope tells you how steep a line is and which way it leans. We measure it as \u201crise over run\u201d: how far you go up or down (the rise) for each step you go to the right (the run).', 'A steep hill has a large slope. A gentle one has a small slope. A line that goes down as you move right has a negative slope.', pg=cite(711, 'the slope of a line as rise over run')),
  visual('plane', 'Start at (\u22122, \u22121). Go right 4 (run = 4), then up 3 (rise = 3). You land on (2, 2). The slope is rise over run: 3 over 4.', h='Rise and run on a graph',
         lines=[{'m': .75, 'b': .5}], pts=[{'x': -2, 'y': -1, 'label': '(\u22122, \u22121)', 'dx': -9, 'dy': 16}, {'x': 2, 'y': 2, 'label': '(2, 2)', 'dx': -9, 'dy': -9}], tri={'x1': -2, 'y1': -1, 'x2': 2, 'y2': 2}),
  {'t': 'visual', 'kind': 'slopeplay', 'h': 'Try it yourself', 'cap': 'Tap any two points. The picture shows the rise, the run and the slope. Try points that make the line go down, then points on the same row, then the same column.'},
  rule('The slope formula', 'For two points (x\u2081, y\u2081) and (x\u2082, y\u2082), the slope is m = (y\u2082 \u2212 y\u2081)/(x\u2082 \u2212 x\u2081). The change in y goes on top and the change in x goes on the bottom.', 'Subtract in the same order on the top and the bottom. It does not matter which point you call first, as long as you stay consistent.', pg=cite(713, 'always write the change in y in the numerator')),
  exb(s1, h='Example 1: a negative slope', lead='Use the slope formula.'), exb(s2, h='Example 2: a positive slope'),
  rule('Four kinds of slope', 'A line that rises from left to right has a positive slope. A line that falls from left to right has a negative slope. A horizontal line has slope 0. A vertical line has an undefined slope.', pg=cite(714, 'the slope of a line may be positive, negative, zero, or undefined')),
  visual('plane', 'Positive: up as you go right. Negative: down as you go right.', lines=[{'m': 1, 'b': -1, 'color': '#1d8a4c', 'label': 'positive', 'lx': 4}, {'m': -1, 'b': 1, 'color': '#b3362d', 'label': 'negative', 'lx': 4}]),
  visual('plane', 'Zero: perfectly flat. Undefined: straight up and down, where the run is 0 and we cannot divide by 0.', lines=[{'m': 0, 'b': -3, 'color': '#1d8a4c', 'label': 'slope 0', 'lx': 4}, {'x': 3, 'color': '#b3362d', 'label': 'undefined'}]),
  exb(s3, h='Example 3: a horizontal line (slope 0)'), exb(s4, h='Example 4: a vertical line (undefined)'),
  rule('Parallel and perpendicular lines', 'Parallel lines never meet, because they lean the same way: they have the same slope. Perpendicular lines meet at a right angle. Their slopes are negative reciprocals: flip the fraction and change the sign. Their product is \u22121.', pg=cite(716, 'Parallel lines have the same slope')),
  visual('plane', 'Two lines with slope 2 are parallel. The line with slope \u22121/2 crosses them at a right angle. 2 \u00d7 (\u22121/2) = \u22121.', lines=[{'m': 2, 'b': 1, 'label': 'm = 2', 'lx': 2.3}, {'m': 2, 'b': -3, 'label': 'm = 2', 'lx': 4}, {'m': -.5, 'b': 1, 'color': '#b3362d', 'label': 'm = \u22121/2', 'lx': -4.5}]),
  exb(c1, h='Example 5: perpendicular lines', lead='Find both slopes, then compare.'), exb(c2, h='Example 6: neither'),
  text('Slope as a rate of change', 'When the two coordinates mean something real, like time and money, the slope is the average rate of change: how much the amount changes for each 1 unit of time. It is still change in y over change in x.', 'Check the sign and the units. A negative slope means the amount is going down.', pg=cite(717, 'Applications of Slope')),
  exb(r1, h='Example 7: a rate of change', lead='The slope is the rate.'),
  tryb(q1, 'Subtract in the same order on top and bottom, and put the change in y on top.'), tryb(q2, 'Flip the fraction and change the sign. Check: the product of the two slopes is \u22121.'), tryb(q3, 'Compare the slopes: equal slopes mean parallel.'),
  mistakes(('Putting the change in x on top.', 'Rise (y) is on top, run (x) is on the bottom. y over x.'),
           ('Subtracting in a different order on top and bottom: (y\u2082 \u2212 y\u2081)/(x\u2081 \u2212 x\u2082).', 'Use the same order in both. Flipping one gives the wrong sign.'),
           ('Mixing up slope 0 and undefined.', 'Horizontal means slope 0 (zero rise). Vertical means undefined (zero run, and you cannot divide by 0).'),
           ('For perpendicular lines, flipping the fraction but keeping its sign.', 'Flip AND change the sign. Check that the product is \u22121.')),
  recap('Slope = rise/run = (y\u2082 \u2212 y\u2081)/(x\u2082 \u2212 x\u2081).', 'Up to the right is positive. Down to the right is negative. Flat is 0. Straight up is undefined.', 'Parallel lines: equal slopes. Perpendicular lines: negative reciprocals (product \u22121).', 'A slope can be a rate of change, such as dollars per month.')]))

# ===================================================================== 11.4
a1 = pick(gen2.mk_114_read, lambda it: it['q'].startswith('State')); a2 = pick(gen2.mk_114_read, lambda it: 'slope of the line' in it['q'] and it['kind'] == 'num'); a2b = pick(gen2.mk_114_read, lambda it: 'y-intercept of the line' in it['q'])
a3 = pick(gen2.mk_114_conv, lambda it: '/' in it['a']); a4 = pick(gen2.mk_114_write); a5 = pick(gen2.mk_114_pt, lambda it: '/' not in it['q'].split('slope ')[1].split(' ')[0]); a6 = pick(gen2.mk_114_cls, lambda it: it['a'] == 'Perpendicular')
u1 = pick(gen2.mk_114_conv); u2 = pick(gen2.mk_114_read, lambda it: it['q'].startswith('State')); u3 = pick(gen2.mk_114_pt)
L.append(dict(id='a-11.4', sec='11.4', group=GROUP, tag='11.4', title='Slope-intercept form', mins=16,
  goal='Read the slope and y-intercept from y = mx + b, convert equations into that form, and write an equation from a slope and a point.', book='11.4 Slope-Intercept Form of a Linear Equation, p. 727',
  blocks=[
  text('One form that shows everything', 'Any line that is not vertical can be written as y = mx + b. In that form the slope and the y-intercept are right there on the page, so you can sketch the line without making a table of points.', pg=cite(727, 'is the slope-intercept form')),
  rule('y = mx + b', 'm is the slope, the number multiplying x. b is the y-intercept: the line crosses the y-axis at (0, b).', 'Check it: put x = 0 into y = mx + b. Then y = m(0) + b = b, so (0, b) is on the line.', pg=cite(727, 'is the slope-intercept form')),
  {'t': 'visual', 'kind': 'mbplay', 'h': 'Try it yourself', 'rise': 2, 'run': 3, 'b': -1, 'cap': 'Change the rise, the run and b. Watch the equation and the line change together. The line always crosses the y-axis at b.'},
  visual('plane', 'The line y = (2/3)x \u2212 1 crosses the y-axis at (0, \u22121). From there, go right 3 and up 2 to find the next point (3, 1).', h='Graphing from the slope and intercept',
         lines=[{'m': 2 / 3, 'b': -1}], pts=[{'x': 0, 'y': -1, 'label': '(0, \u22121)', 'dx': -9, 'dy': 16}, {'x': 3, 'y': 1, 'label': '(3, 1)', 'dx': 9, 'dy': -9}], tri={'x1': 0, 'y1': -1, 'x2': 3, 'y2': 1}),
  exb(a1, h='Example 1: read it off', lead='The equation is already in the form y = mx + b.'),
  rule('If it is not in that form, solve for y', 'An equation like 2x + 3y = 9 is in standard form Ax + By = C. To find the slope and intercept, solve for y: subtract the x term from both sides, then divide every term by the coefficient of y.', 'Shortcut: for Ax + By = C, the slope is \u2212A/B. But solving for y also gives you the intercept, so it is worth knowing both.'),
  exb(a2, h='Example 2: the slope of an equation in standard form'), exb(a3, h='Example 3: write it in slope-intercept form'),
  rule('Writing an equation from a slope and a point', 'If you know the slope m and a point (x\u2081, y\u2081) on the line, put m, x\u2081 and y\u2081 into y = mx + b. The only unknown is b, so solve for it. Then write y = mx + b with the numbers in.', pg=cite(732, 'slope-intercept form')),
  exb(a5, h='Example 4: slope and a point'),
  rule('Parallel or perpendicular? Compare slopes', 'Put both equations in slope-intercept form, read the two slopes, then compare. Equal slopes: parallel (if the lines are different). Slopes that multiply to \u22121: perpendicular. Anything else: neither.', pg=cite(730, 'The slope-intercept form provides a means to find the slope of a line by inspection')),
  exb(a6, h='Example 5: compare two lines'),
  tryb(u1, 'Move the x term to the right side, then divide every term by the coefficient of y.'), tryb(u2, 'The slope is the coefficient of x and the intercept is the constant, as the point (0, b).'), tryb(u3, 'Use y = mx + b with the given point to solve for b.'),
  mistakes(('Forgetting to change the sign when moving the x term: 2x + 3y = 9 gives 3y = \u22122x + 9.', 'Subtracting 2x from both sides makes it \u22122x on the right.'),
           ('Dividing only one term by the coefficient of y.', 'Every term on the right is divided: (\u22122x + 9)/3 = \u2212(2/3)x + 3.'),
           ('Swapping m and b, or giving the y-intercept as just a number.', 'm is the number with x. b is the constant. The y-intercept as a point is (0, b).'),
           ('Using the point\u2019s y-coordinate as b.', 'b is where the line crosses the y-axis, not the y value of the given point.')),
  recap('y = mx + b: m is the slope, (0, b) is the y-intercept.', 'To convert Ax + By = C, solve for y and divide every term.', 'Slope and a point: substitute into y = mx + b and solve for b.', 'Compare slopes to decide parallel (equal) or perpendicular (product \u22121).')]))

# ===================================================================== 11.5
p1 = pick(gen2.mk_115_ps, lambda it: '/' not in it['q'].split('slope ')[1].split(' ')[0] and 'y +' in it['a']); p2 = pick(gen2.mk_115_two, lambda it: '/' not in it['a']); p3 = pick(gen2.mk_115_pp, lambda it: 'parallel' in it['q'] and '/' not in it['a']); p4 = pick(gen2.mk_115_pp, lambda it: 'perpendicular' in it['q']); p5 = pick(gen2.mk_115_std)
v1 = pick(gen2.mk_115_ps); v2 = pick(gen2.mk_115_two); v3 = pick(gen2.mk_115_pp)
L.append(dict(id='a-11.5', sec='11.5', group=GROUP, tag='11.5', title='Point-slope formula', mins=14,
  goal='Write the equation of a line from a point and a slope, from two points, or from a parallel or perpendicular line.', book='11.5 Point-Slope Formula, p. 740',
  blocks=[
  text('A second way to build a line', 'Sometimes you know a point on a line and its slope, but not the y-intercept. The point-slope formula lets you write the equation right away, without solving for b first.', pg=cite(740, 'The slope-intercept form of a line can be used as a tool to construct an equation of a line')),
  rule('The point-slope formula', 'If a line has slope m and passes through the point (x\u2081, y\u2081), then y \u2212 y\u2081 = m(x \u2212 x\u2081).', 'Why it works: the slope between any point (x, y) on the line and (x\u2081, y\u2081) must equal m. Write that slope as (y \u2212 y\u2081)/(x \u2212 x\u2081) = m, then multiply both sides by (x \u2212 x\u2081).', pg=cite(740, 'point-slope formula')),
  visual('plane', 'The line through (2, 3) with slope 2 is y \u2212 3 = 2(x \u2212 2). From (2, 3), go right 1 and up 2 to find another point on it, (3, 5).', lines=[{'m': 2, 'b': -1, 'lx': -1.5}], pts=[{'x': 2, 'y': 3, 'label': '(2, 3)', 'dx': 9, 'dy': 16}, {'x': 3, 'y': 5, 'label': '(3, 5)', 'dx': 9, 'dy': -9}], tri={'x1': 2, 'y1': 3, 'x2': 3, 'y2': 5}),
  exb(p1, h='Example 1: fill in the formula', lead='Subtract the coordinates of the point. Subtracting a negative turns into adding.'),
  rule('Two points: find the slope first', 'The formula needs a slope. If you are given two points, use the slope formula first. Then put either point into the point-slope formula. Both points give the same line.'),
  exb(p2, h='Example 2: through two points'),
  rule('Parallel and perpendicular lines', 'To write a line parallel or perpendicular to a given line through a point: find the slope of the given line, then use the same slope (parallel) or the negative reciprocal (perpendicular). Then use the point-slope formula with the new slope and the given point.'),
  exb(p3, h='Example 3: parallel to a line'), exb(p4, h='Example 4: perpendicular to a line'),
  rule('Forms of a line', 'Slope-intercept form: y = mx + b. Point-slope form: y \u2212 y\u2081 = m(x \u2212 x\u2081). Standard form: Ax + By = C, with A, B and C whole numbers and A positive. They are the same line written three ways, and you can convert between them.', pg=cite(743, 'can be written in several different forms')),
  exb(p5, h='Example 5: to standard form'),
  tryb(v1, 'Use y \u2212 y\u2081 = m(x \u2212 x\u2081). The signs of the point are the opposite of what they look like inside the parentheses.'), tryb(v2, 'Find the slope with the slope formula, then use a point to find b.'), tryb(v3, 'Find the new slope first. Parallel: same. Perpendicular: negative reciprocal.'),
  mistakes(('Copying the point\u2019s signs into the formula: for (3, \u22122) writing y \u2212 2 = m(x \u2212 3).', 'The formula subtracts the coordinates: y \u2212 (\u22122) = y + 2. The form is y + 2 = m(x \u2212 3).'),
           ('Swapping x\u2081 and y\u2081.', 'y\u2081 goes with y and x\u2081 goes with x.'),
           ('Using the given line\u2019s slope for a perpendicular line.', 'Perpendicular needs the negative reciprocal. Check that the product of the slopes is \u22121.'),
           ('Not distributing the slope: 2(x \u2212 3) is 2x \u2212 6, not 2x \u2212 3.', 'Multiply the slope by both terms in the parentheses.')),
  recap('Point-slope formula: y \u2212 y\u2081 = m(x \u2212 x\u2081). Subtract the coordinates of the point.', 'Two points: slope first, then plug in either point.', 'Parallel: same slope. Perpendicular: negative reciprocal.', 'Slope-intercept, point-slope and standard form are the same line in different forms.')]))


L11 = list(L)

# ===================================================================== 12.1
g1 = pick(gen3.mk_121_pair); g2 = pick(gen3.mk_121_graph); g3 = pick(gen3.mk_121_count, lambda it: it['a'] == 'No solution'); g4 = pick(gen3.mk_121_count, lambda it: it['a'] == 'Infinitely many solutions'); g5 = pick(gen3.mk_121_count, lambda it: it['a'] == 'Exactly one solution')
h1 = pick(gen3.mk_121_pair); h2 = pick(gen3.mk_121_graph); h3 = pick(gen3.mk_121_count)
L.append(dict(id='a-12.1', sec='12.1', group=GROUP, tag='12.1', title='Systems of equations: graphing', mins=14,
  goal='Say what a solution of a system is, find it where two lines cross, and tell one, none and infinitely many solutions apart.', book='12.1 Solving Systems of Equations by the Graphing Method, p. 766',
  blocks=[
  text('Two equations at the same time', 'A system of equations is two (or more) equations that use the same variables. Here we work with two linear equations in x and y, like x + y = 5 and x \u2212 y = 1.', 'A solution of the system is an ordered pair that makes BOTH equations true at once. One equation alone has infinitely many solutions (a whole line). Two equations together usually leave just one.', pg=cite(766, 'A solution to a system of linear equations is an ordered pair that is a solution to both individual linear equations')),
  visual('plane', 'Each equation is a line. Every point on a line is a solution of that equation. The point where the lines cross is on BOTH lines, so it is the solution of the system. Here, (2, 3) is the solution of y = x + 1 and y = \u2212x + 5.', h='The solution is where the lines cross',
         lines=[{'m': 1, 'b': 1, 'label': 'y = x + 1', 'lx': -4.5}, {'m': -1, 'b': 5, 'color': '#b3362d', 'label': 'y = \u2212x + 5', 'lx': -0.2}], pts=[{'x': 2, 'y': 3, 'label': '(2, 3)', 'dx': 9, 'dy': -9, 'color': '#1d8a4c'}]),
  {'t': 'visual', 'kind': 'sysplay', 'h': 'Try it yourself', 'cap': 'Tap two points for line 1, then two points for line 2. The picture shows the equation of each line and where they cross. Try making the lines parallel.'},
  exb(g1, h='Example 1: is this pair a solution?', lead='A pair must work in BOTH equations.'), exb(g2, h='Example 2: solve by graphing', lead='Graph both lines and read where they cross.'),
  rule('Three possible outcomes', 'Two lines in a plane can cross once (one solution), never cross because they are parallel (no solution), or lie on top of each other (infinitely many solutions).', 'A system with no solution is called inconsistent. If both equations describe the same line, the equations are called dependent, and every point on the line is a solution.', pg=cite(767, 'If a system of linear equations has no solution, it is said to be inconsistent')),
  visual('plane', 'Parallel lines have the same slope and different y-intercepts. They never meet, so the system has no solution.', lines=[{'m': 2, 'b': 1, 'label': 'y = 2x + 1', 'lx': -2.5}, {'m': 2, 'b': -2, 'color': '#b3362d', 'label': 'y = 2x \u2212 2', 'lx': 3.3}]),
  exb(g3, h='Example 3: no solution'), exb(g4, h='Example 4: infinitely many solutions'), exb(g5, h='Example 5: exactly one solution'),
  tryb(h1, 'Substitute the pair into both equations. It has to make both true.'), tryb(h2, 'Both lines cross the y-axis at their intercepts. Use the slopes to find the crossing point.'), tryb(h3, 'Compare the slopes and the y-intercepts.'),
  mistakes(('Checking a pair in only one equation.', 'A solution of a system must work in both equations.'),
           ('Giving only the x value of the crossing point.', 'The solution is an ordered pair: both x and y.'),
           ('Thinking two lines can cross twice.', 'Two different lines cross at most once.'),
           ('Reading the graph carelessly.', 'Always check the pair you read in both original equations. A graph is only as accurate as your sketch.')),
  recap('A solution of a system is an ordered pair that satisfies both equations.', 'Graphically it is the point where the lines cross.', 'Different slopes: one solution. Same slope, different intercepts: no solution (inconsistent). Same line: infinitely many (dependent equations).', 'Always check in both equations.')]))

# ===================================================================== 12.2
j1 = pick(gen3.mk_122); j2 = pick(gen3.mk_122, lambda it: it['q'].startswith('x =')); j3 = pick(gen3.mk_122); j4 = pick(gen3.mk_122_special, lambda it: it['a'] == 'No solution'); j5 = pick(gen3.mk_122_special, lambda it: it['a'] == 'Infinitely many solutions')
k1 = pick(gen3.mk_122); k2 = pick(gen3.mk_122); k3 = pick(gen3.mk_122_special)
L.append(dict(id='a-12.2', sec='12.2', group=GROUP, tag='12.2', title='Systems: substitution', mins=14,
  goal='Solve a system by replacing one variable with an equal expression, and recognize the special cases.', book='12.2 Solving Systems of Equations by the Substitution Method, p. 777',
  blocks=[
  text('First, what is a solution of a system?', 'A system of equations is two equations with the same two variables. A solution is an ordered pair (x, y) that makes BOTH equations true at the same time. On a graph it is where the two lines cross. This lesson finds that pair with algebra instead of a picture.', pg=cite(766, 'A solution to a system of linear equations is an ordered pair that is a solution to both individual linear equations')),
  text('Swap in an equal expression', 'Graphing is slow, and it is hard to read an answer like (3/7, 11/7) from a picture. Substitution gives exact answers with algebra alone.', 'The idea: if y equals some expression, then anywhere you see y you may write that expression instead. That removes one variable and leaves an equation you already know how to solve.', pg=cite(777, 'Solving Systems of Equations by the Substitution Method')),
  rule('The five steps', '1) Isolate one variable in one of the equations. 2) Substitute that expression into the OTHER equation. 3) Solve the new equation, which has one variable. 4) Substitute the answer back to find the other variable. 5) Check the pair in both original equations.', 'Tip: look for a variable with coefficient 1 or \u22121. It is the easiest to isolate.', pg=cite(779, 'Isolate one of the variables from one equation')),
  exb(j1, h='Example 1: one variable is already alone'), exb(j2, h='Example 2: x is alone'), exb(j3, h='Example 3: another one'),
  rule('Special cases: when both variables disappear', 'If, after substituting, both variables cancel and you get a FALSE statement like 0 = 5, the lines are parallel: no solution. If you get a TRUE statement like 0 = 0, the equations describe the same line: infinitely many solutions.'),
  exb(j4, h='Example 4: a false statement, no solution'), exb(j5, h='Example 5: a true statement, infinitely many solutions'),
  tryb(k1, 'Replace the isolated variable in the other equation. Then solve and substitute back.'), tryb(k2, 'Do not stop after finding one variable. The answer is a pair.'), tryb(k3, 'If both variables cancel, the leftover statement decides.'),
  mistakes(('Substituting into the same equation you took the expression from.', 'Substitute into the OTHER equation. Otherwise you just get a true statement like y = y.'),
           ('Forgetting parentheses: 3(2x \u2212 1) is 6x \u2212 3, not 3\u00b72x \u2212 1.', 'Put the whole expression in parentheses, then distribute.'),
           ('Stopping after finding one variable.', 'Substitute back to find the other, and write the pair.'),
           ('Missing the special cases.', 'If the variables cancel, look at the statement: false means no solution, true means infinitely many.')),
  recap('Isolate one variable, substitute into the other equation, solve, substitute back, check.', 'Use parentheses around the expression you substitute.', 'False statement (0 = 5): no solution. True statement (0 = 0): infinitely many solutions.', 'Check the pair in both original equations.')]))

# ===================================================================== 12.3
m1 = pick(gen3.mk_123, lambda it: not any(st[0].startswith('Multiply') for st in it['steps'])); m2 = pick(gen3.mk_123, lambda it: any(st[0].startswith('Multiply') and ' and ' not in st[0].split(' so ')[0] for st in it['steps'])); m3 = pick(gen3.mk_123, lambda it: any(st[0].startswith('Multiply') and ' and ' in st[0].split(' so ')[0] for st in it['steps']))
m4 = pick(gen3.mk_123_special, lambda it: it['a'] == 'No solution'); m5 = pick(gen3.mk_123_special, lambda it: it['a'] == 'Infinitely many solutions')
n1 = pick(gen3.mk_123); n2 = pick(gen3.mk_123); n3 = pick(gen3.mk_123_special)
L.append(dict(id='a-12.3', sec='12.3', group=GROUP, tag='12.3', title='Systems: the addition method', mins=15,
  goal='Eliminate a variable by adding the equations, multiplying first when needed.', book='12.3 Solving Systems of Equations by the Addition Method, p. 788',
  blocks=[
  text('Add the equations to cancel a variable', 'If one variable has opposite coefficients in the two equations (like 3y and \u22123y), adding the equations makes that variable disappear. This is the addition method, also called elimination.', 'It works because adding equal amounts to both sides of an equation keeps it true: the sum of the two equations is also true at the solution.', pg=cite(788, 'Addition Method')),
  rule('The steps', '1) Write both equations in standard form Ax + By = C. 2) Clear fractions or decimals if there are any. 3) Multiply one or both equations by nonzero numbers so one variable has opposite coefficients. 4) Add the equations to eliminate that variable. 5) Solve for the other variable. 6) Substitute back to find the first variable. 7) Check in both original equations.', 'In step 3, multiply EVERY term of the equation, including the right side.', pg=cite(789, 'Multiply one or both equations by nonzero constants')),
  exb(m1, h='Example 1: the coefficients are already opposites'), exb(m2, h='Example 2: multiply one equation'), exb(m3, h='Example 3: multiply both equations'),
  rule('Special cases', 'If both variables cancel and you get a false statement like 0 = 5, there is no solution (parallel lines). If you get a true statement like 0 = 0, there are infinitely many solutions (the same line).'),
  exb(m4, h='Example 4: no solution'), exb(m5, h='Example 5: infinitely many solutions'),
  tryb(n1, 'Make one variable have opposite coefficients, add, then solve and substitute back.'), tryb(n2, 'Decide which variable is easier to eliminate before multiplying.'), tryb(n3, 'If both variables disappear, look at the leftover statement.'),
  mistakes(('Multiplying only the left side of an equation.', 'Multiply every term, including the constant on the right.'),
           ('Adding when the coefficients are the same sign, so nothing cancels.', 'Multiply one equation by a negative number so the coefficients become opposites.'),
           ('Sign errors when adding negative terms.', 'Line up the terms in columns and add each column carefully.'),
           ('Stopping after one variable.', 'Substitute back and write the ordered pair.')),
  recap('Standard form first, then make one variable cancel by multiplying, then add.', 'Multiply EVERY term of the equation you scale.', 'Substitute back and check in both original equations.', 'Both variables cancel: false means no solution, true means infinitely many.')]))

# ===================================================================== 12.4
w1 = pick(gen3.mk_124_tickets); w2 = pick(gen3.mk_124_numbers); w3 = pick(gen3.mk_124_mix); w4 = pick(gen3.mk_124_boat)
x1_ = pick(gen3.mk_124_cost); x2_ = pick(gen3.mk_124_rect); x3_ = pick(gen3.mk_124_angles)
L.append(dict(id='a-12.4', sec='12.4', group=GROUP, tag='12.4', title='Applications of systems', mins=16,
  goal='Turn a word problem with two unknowns into two equations, solve, and answer the question that was asked.', book='12.4 Applications of Linear Equations in Two Variables, p. 802',
  blocks=[
  text('Two unknowns, two equations', 'In Chapter 10 a word problem had one unknown, so one equation was enough. When a story has two unknowns, such as the number of adult tickets and the number of child tickets, you need two equations: a system.', 'Each fact in the story becomes one equation. Usually one fact is about how many, and the other is about how much.', pg=cite(802, 'Applications of Linear Equations in Two Variables')),
  rule('A routine that works', '1) Read the problem and decide what the two unknowns are. Define each variable with units. 2) Write one equation for each fact in the story. 3) Solve the system by substitution or addition. 4) Answer the question that was actually asked, with units. 5) Check the numbers against the story, not just the equations.', 'The English-to-equation step is the part to double check yourself: re-read each sentence and make sure the equation says the same thing.'),
  exb(w1, h='Example 1: counting tickets and money', lead='A \u201chow many\u201d fact and a \u201chow much money\u201d fact.'), exb(w2, h='Example 2: two numbers'), exb(w3, h='Example 3: a mixture'), exb(w4, h='Example 4: a boat and a current', lead='With the current, speeds add. Against it, they subtract.'),
  tryb(x1_, 'Write one equation for each purchase. Then use the addition method.'), tryb(x2_, 'Perimeter gives one equation, the length-and-width fact gives the other.'), tryb(x3_, 'Supplementary angles add to 180 degrees.'),
  mistakes(('Answering with the wrong unknown.', 'Re-read the last sentence. The system gives both unknowns, but only one is the answer.'),
           ('Defining a variable vaguely, like \u201clet x be tickets.\u201d', 'Say exactly what it counts: \u201clet a be the number of adult tickets.\u201d'),
           ('Using a percent as 20 instead of 0.20 in mixture problems.', 'Change percents to decimals before multiplying.'),
           ('Checking only the equations, not the story.', 'Put the answers back into the words: do the totals match, are the numbers sensible?')),
  recap('Two unknowns need two equations: one per fact in the story.', 'Define each variable with units.', 'Solve with substitution or addition, then answer the question asked.', 'Check against the story.')]))

# ===================================================================== 17.5
i1 = pick(gen3.mk_175_graph, lambda it: it['a'].startswith('Dashed') and 'above' in it['a']); i2 = pick(gen3.mk_175_graph, lambda it: it['a'].startswith('Solid') and 'below' in it['a']); i3 = pick(gen3.mk_175_pair); i4 = pick(gen3.mk_175_system)
z1 = pick(gen3.mk_175_graph); z2 = pick(gen3.mk_175_pair); z3 = pick(gen3.mk_175_system)
L.append(dict(id='a-17.5', sec='17.5', group=GROUP, tag='17.5', title='Inequalities in two variables', mins=14,
  goal='Graph a linear inequality: boundary line (solid or dashed), then shade the side that makes it true.', book='17.5 Linear Inequalities and Systems of Linear Inequalities in Two Variables, p. 1159',
  blocks=[
  text('A whole region of solutions', 'A linear inequality in two variables looks like y > 2x \u2212 3 or 3x + 2y \u2264 6. A solution is an ordered pair that makes it true. There are infinitely many, and they fill a whole region of the plane, one side of a line.', pg=cite(1159, 'A linear inequality in two variables x and y is an inequality that can be written in one of the following forms')),
  rule('Graph it in three moves', '1) Graph the boundary line: replace the inequality symbol with = and graph that line. 2) Dashed or solid? Dashed for < or > (the line itself is not a solution). Solid for \u2264 or \u2265 (the line is part of the answer). 3) Shade the side that makes the inequality true. For y > mx + b or y \u2265 mx + b shade above the line. For y < mx + b or y \u2264 mx + b shade below.', pg=cite(1159, 'Draw a dashed line if the inequality is strict')),
  visual('plane', 'y > 2x \u2212 3: dashed boundary (strict inequality), shaded above because y is greater than the line.', h='A dashed boundary and shading above', lines=[{'m': 2, 'b': -3, 'dash': True, 'label': 'y = 2x \u2212 3', 'lx': -1.5}], shade=[{'m': 2, 'b': -3, 'above': True}]),
  {'t': 'visual', 'kind': 'ineqplay', 'h': 'Try it yourself', 'rise': 1, 'run': 2, 'b': 1, 'op': '<', 'cap': 'Change the symbol and the line. Tap points to test them. A green check means the point is a solution; a red x means it is not. Notice what changes when you switch between < and \u2264.'},
  rule('The test-point check', 'To be sure you shaded the right side, pick a point not on the line (the origin (0, 0) is the easiest) and substitute it. If the inequality is true, shade the side with that point. If it is false, shade the other side.', 'This is the safest method, especially when the inequality is in standard form. Dividing by a negative number to solve for y flips the symbol, and that is where many shading mistakes come from.'),
  exb(i1, h='Example 1: dashed, shade above'), exb(i2, h='Example 2: solid, shade below'), exb(i3, h='Example 3: testing a pair'), exb(i4, h='Example 4: a system of inequalities', lead='The solution must satisfy both inequalities: the overlap of the shaded regions.'),
  tryb(z1, 'Check the symbol for dashed or solid, and use a test point for the shading.'), tryb(z2, 'Substitute each pair. Remember that a strict inequality does not include points on the line.'), tryb(z3, 'The pair must make both inequalities true.'),
  mistakes(('Drawing a solid line for a strict inequality (or dashed for \u2264, \u2265).', 'Dashed for < and >. Solid for \u2264 and \u2265.'),
           ('Shading above when it should be below because the coefficient of y was negative.', 'Dividing by a negative number flips the symbol. Or avoid the trap: use a test point.'),
           ('Using a test point that lies on the line.', 'Pick a point that is clearly on one side. (0, 0) is easiest unless the line passes through it.'),
           ('Counting a point on a dashed line as a solution.', 'Points on a dashed boundary make the inequality false.')),
  recap('Boundary line: replace the symbol with =. Dashed for < and >, solid for \u2264 and \u2265.', 'Shade the side that makes the inequality true. Test a point to be sure.', 'A system of inequalities is the overlap of the regions.', 'Dividing by a negative number flips the symbol.')]))

if __name__ == '__main__':
    json.dump(L11, open(os.path.join(HERE, 'lessons2_ch11.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(L[len(L11):], open(os.path.join(HERE, 'lessons2_ch12.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('lessons:', len(L), '| blocks:', sum(len(l['blocks']) for l in L), '| examples:', sum(b['t'] == 'example' for l in L for b in l['blocks']), '| checks:', sum(b['t'] == 'try' for l in L for b in l['blocks']), '| book citations verified:', len(CITES))
