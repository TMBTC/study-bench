# Test 2 extras: concept cards, teach-it topics, book entries, plan buttons. (Quotes are never stored; page numbers only.)
import sympy as sp
BOOK = {
 '11.2': {'name': '11.2 Linear Equations in Two Variables', 'pg': 694, 'ok': True},
 '11.3': {'name': '11.3 Slope of a Line and Rate of Change', 'pg': 711, 'ok': True},
 '11.4': {'name': '11.4 Slope-Intercept Form of a Linear Equation', 'pg': 727, 'ok': True},
 '11.5': {'name': '11.5 Point-Slope Formula', 'pg': 740, 'ok': True},
 '12.1': {'name': '12.1 Solving Systems of Equations by the Graphing Method', 'pg': 766, 'ok': True},
 '12.2': {'name': '12.2 Solving Systems of Equations by the Substitution Method', 'pg': 777, 'ok': True},
 '12.3': {'name': '12.3 Solving Systems of Equations by the Addition Method', 'pg': 788, 'ok': True},
 '12.4': {'name': '12.4 Applications of Linear Equations in Two Variables', 'pg': 802, 'ok': True},
 '17.5': {'name': '17.5 Linear Inequalities and Systems of Linear Inequalities in Two Variables', 'pg': 1159, 'ok': True},
}
# plan rows (by the syllabus date label) -> the sections that get Practice buttons
PLAN_S = {'Jan. 28': ['11.2', '11.3'], 'Feb. 2': ['11.4', '11.5'], 'Feb. 4': ['12.2', '12.3'], 'Feb. 9': ['12.4'], 'Feb. 11': ['12.1', '17.5']}
SECTEST = {s: 2 for s in BOOK}

def C(sec, t, b, ex, pg): return {'sec': sec, 't': t, 'b': b, 'ex': ex, 'pg': pg}
CONCEPTS = [
 C('11.2', 'Is the pair a solution?', 'Substitute the first number for x and the second for y, using parentheses. Both sides must come out equal.', '3x \u2212 2y = 12 with (4, 0): 3(4) \u2212 2(0) = 12, so yes. With (0, 4): 3(0) \u2212 2(4) = \u22128, which is not 12, so no.', 695),
 C('11.2', 'x- and y-intercepts', 'x-intercept: set y = 0 and solve for x. y-intercept: set x = 0 and solve for y. Write each as a point.', '2x + 3y = 6. Set y = 0: x = 3, so (3, 0). Set x = 0: y = 2, so (0, 2).', 698),
 C('11.2', 'Horizontal and vertical lines', 'x = k is a vertical line through (k, 0). y = k is a horizontal line through (0, k).', 'x = \u22124 is vertical through (\u22124, 0). y = 5 is horizontal through (0, 5).', 700),
 C('11.3', 'The slope formula', 'm = (y\u2082 \u2212 y\u2081)/(x\u2082 \u2212 x\u2081). Change in y on top, change in x on the bottom, same order in both.', 'Through (1, 2) and (4, 8): m = (8 \u2212 2)/(4 \u2212 1) = 6/3 = 2.', 712),
 C('11.3', 'Four kinds of slope', 'Positive: rises left to right. Negative: falls. Horizontal: 0. Vertical: undefined.', 'Through (3, 5) and (3, 9) the run is 0, so the slope is undefined. Through (2, 4) and (7, 4) the rise is 0, so the slope is 0.', 714),
 C('11.3', 'Parallel and perpendicular slopes', 'Parallel: equal slopes. Perpendicular: negative reciprocals, so the product is \u22121.', 'Slope 2/3: parallel is 2/3, perpendicular is \u22123/2. Check: (2/3)(\u22123/2) = \u22121.', 716),
 C('11.4', 'y = mx + b', 'm is the slope. (0, b) is the y-intercept.', 'y = \u22122x + 5 has slope \u22122 and y-intercept (0, 5).', 727),
 C('11.4', 'Convert to slope-intercept form', 'Solve for y: move the x term, then divide every term by the coefficient of y.', '4x + 2y = 6 \u2192 2y = \u22124x + 6 \u2192 y = \u22122x + 3.', 728),
 C('11.4', 'Slope and a point', 'Substitute m, x and y into y = mx + b and solve for b.', 'm = 3, point (2, 1): 1 = 3(2) + b, so b = \u22125 and y = 3x \u2212 5.', 732),
 C('11.5', 'Point-slope formula', 'y \u2212 y\u2081 = m(x \u2212 x\u2081). Subtract the coordinates of the point.', 'Slope \u22122 through (1, 4): y \u2212 4 = \u22122(x \u2212 1).', 740),
 C('11.5', 'Two points', 'Find the slope first, then use either point in the point-slope formula.', '(1, 2) and (3, 8): m = (8 \u2212 2)/(3 \u2212 1) = 3. y \u2212 2 = 3(x \u2212 1), so y = 3x \u2212 1.', 741),
 C('11.5', 'Forms of a line', 'Slope-intercept: y = mx + b. Point-slope: y \u2212 y\u2081 = m(x \u2212 x\u2081). Standard: Ax + By = C.', 'y \u2212 2 = 3(x \u2212 1) becomes y = 3x \u2212 1 and then 3x \u2212 y = 1.', 743),
]
# machine-check the worked examples on the cards
x, y = sp.symbols('x y')
assert sp.Rational(8 - 2, 4 - 1) == 2 and 3 * 4 - 2 * 0 == 12 and 3 * 0 - 2 * 4 == -8 and 1 == 3 * 2 + (-5)
assert sp.solve(4 * x + 2 * y - 6, y) == [-2 * x + 3] and sp.solve(sp.Eq(y - 2, 3 * (x - 1)), y) == [3 * x - 1] and sp.Rational(2, 3) * sp.Rational(-3, 2) == -1

def T(id, topic, friend, *points): return {'id': id, 'topic': topic, 'friend': friend, 'points': [{'t': t, 'kw': kw} for t, kw in points]}
TEACH = [
 T('a_slope', 'What slope means', 'Your friend asks: \u201cWhat does slope tell me, and how do I find it?\u201d',
   ('Slope is rise over run: the change in y divided by the change in x', ['rise', 'run', 'change in y', 'steep', 'y over x']),
   ('Up to the right is positive, down to the right is negative, flat is 0, straight up is undefined', ['positive', 'negative', 'zero', 'undefined', 'horizontal', 'vertical']),
   ('From two points: subtract the y values for the top and the x values for the bottom, in the same order', ['subtract', 'formula', 'two points', 'same order', 'y2', 'top'])),
 T('a_perp', 'Parallel and perpendicular lines', 'Your friend says: \u201cHow can I tell from slopes if two lines are parallel or perpendicular?\u201d',
   ('Parallel lines have equal slopes', ['same slope', 'equal', 'equal slopes', 'same']),
   ('Perpendicular lines have slopes that are negative reciprocals: flip the fraction and change the sign', ['reciprocal', 'flip', 'opposite sign', 'change the sign', 'negative']),
   ('The product of perpendicular slopes is \u22121', ['-1', '\u22121', 'product', 'multiply'])),
 T('a_forms', 'Which form of a line to use', 'Your friend asks: \u201cThere are three forms of a line. Which one do I use?\u201d',
   ('Slope-intercept form y = mx + b shows the slope and the y-intercept', ['slope-intercept', 'y = mx', 'mx + b', 'intercept']),
   ('Point-slope form y \u2212 y\u2081 = m(x \u2212 x\u2081) is best when you know a point and the slope', ['point-slope', 'point and', 'point and the slope', 'y1']),
   ('Standard form Ax + By = C has whole numbers, and you can convert between all the forms by solving for y', ['standard', 'ax + by', 'solve for y', 'convert'])),
 T('a_int', 'Finding intercepts', 'Your friend asks: \u201cHow do I find where a line crosses the axes?\u201d',
   ('For the x-intercept, set y = 0 and solve for x', ['y = 0', 'y equals 0', 'set y', 'zero']),
   ('For the y-intercept, set x = 0 and solve for y', ['x = 0', 'x equals 0', 'set x']),
   ('Intercepts are points, so write both coordinates such as (3, 0) and (0, 2)', ['point', 'ordered pair', 'coordinates', '(']))]

import extra2b
CONCEPTS += extra2b.CONCEPTS
TEACH += extra2b.TEACH
