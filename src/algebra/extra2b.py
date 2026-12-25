# Test 2 extras, part 2: Chapter 12 and 17.5 concept cards and teach-it topics.
import sympy as sp
x, y = sp.symbols('x y')
def C(sec, t, b, ex, pg): return {'sec': sec, 't': t, 'b': b, 'ex': ex, 'pg': pg}
CONCEPTS = [
 C('12.1', 'Solution of a system', 'A solution is an ordered pair that makes BOTH equations true. On a graph it is where the lines cross.', 'x + y = 5 and x \u2212 y = 1: the pair (3, 2) works in both, since 3 + 2 = 5 and 3 \u2212 2 = 1.', 766),
 C('12.1', 'Three outcomes', 'Different slopes: one solution. Same slope, different intercepts: no solution (inconsistent). Same line: infinitely many (dependent).', 'y = 2x + 1 and y = 2x \u2212 2 have equal slopes and different intercepts, so they are parallel: no solution.', 767),
 C('12.1', 'Solving by graphing', 'Graph both lines and read the crossing point. Then check it in both equations.', 'y = x + 1 and y = \u2212x + 5 cross at (2, 3). Check: 2 + 1 = 3 and \u22122 + 5 = 3.', 768),
 C('12.2', 'Substitution steps', 'Isolate one variable, substitute into the other equation, solve, substitute back, check.', 'y = 2x \u2212 1 and 3x + y = 9: 3x + (2x \u2212 1) = 9, so 5x = 10 and x = 2. Then y = 2(2) \u2212 1 = 3. The solution is (2, 3).', 779),
 C('12.2', 'Special cases', 'Both variables cancel: a false statement means no solution, a true statement means infinitely many.', 'y = 2x + 1 and 4x \u2212 2y = \u22122: 4x \u2212 2(2x + 1) = \u22122 gives \u22122 = \u22122. True, so infinitely many solutions.', 781),
 C('12.3', 'Addition method steps', 'Standard form, make one variable have opposite coefficients, add, solve, substitute back, check.', 'x + y = 7 and x \u2212 y = 1: adding gives 2x = 8, so x = 4. Then y = 3. The solution is (4, 3).', 789),
 C('12.3', 'Multiply first', 'If nothing cancels, multiply one or both equations (every term) to create opposite coefficients.', '2x + 3y = 12 and 4x \u2212 y = 10: multiply the second by 3 to get 12x \u2212 3y = 30. Add: 14x = 42, so x = 3. Then y = 2.', 790),
 C('12.4', 'Word problem routine', 'Define two variables with units, write one equation per fact, solve, answer the question asked, check in the story.', '50 tickets at $8 and $5 bring in $340: a + c = 50 and 8a + 5c = 340. Then 3a + 250 = 340, so a = 30 and c = 20.', 802),
 C('12.4', 'Motion with a current', 'With the current the speeds add. Against it they subtract. Distance = rate \u00d7 time for each trip.', 'Boat b, current c: (b + c)\u00b72 = 24 and (b \u2212 c)\u00b73 = 24 give b + c = 12 and b \u2212 c = 8, so b = 10 and c = 2.', 806),
 C('17.5', 'Dashed or solid?', 'Strict inequalities (< and >) use a dashed boundary. \u2264 and \u2265 use a solid boundary.', 'y > 2x \u2212 3 is dashed. y \u2264 2x \u2212 3 is solid.', 1159),
 C('17.5', 'Which side to shade', 'y > or y \u2265: shade above. y < or y \u2264: shade below. Check with a test point.', 'y < 3x + 1: test (0, 0). 0 < 1 is true, so shade the side that contains the origin (below the line).', 1160),
 C('17.5', 'Systems of inequalities', 'Graph each inequality. The solution is where the shaded regions overlap.', 'y > x and y < 4: the points above the line y = x and below the line y = 4.', 1161),
]
# machine-check the worked examples on the cards
assert sp.solve([x + y - 7, x - y - 1], [x, y]) == {x: 4, y: 3} and sp.solve([2 * x + 3 * y - 12, 4 * x - y - 10], [x, y]) == {x: 3, y: 2}
assert sp.solve([x + y - 50, 8 * x + 5 * y - 340], [x, y]) == {x: 30, y: 20} and sp.solve([3 * x + y - 9, y - 2 * x + 1], [x, y]) == {x: 2, y: 3}
assert sp.expand(4 * x - 2 * (2 * x + 1)) == -2 and sp.solve([x + y - 12, x - y - 8], [x, y]) == {x: 10, y: 2} and 2 * (10 + 2) == 24 and 3 * (10 - 2) == 24
assert 3 + 2 == 5 and 3 - 2 == 1 and 2 + 1 == 3 and -2 + 5 == 3 and 0 < 3 * 0 + 1

def T(id, topic, friend, *points): return {'id': id, 'topic': topic, 'friend': friend, 'points': [{'t': t, 'kw': kw} for t, kw in points]}
TEACH = [
 T('a_sys3', 'One, none, or infinitely many solutions', 'Your friend asks: \u201cHow can I tell how many solutions a system has without solving it?\u201d',
   ('If the lines have different slopes they cross exactly once, so there is one solution', ['different slope', 'cross', 'one solution', 'intersect', 'once']),
   ('If the slopes are the same but the y-intercepts differ, the lines are parallel and there is no solution (inconsistent)', ['parallel', 'no solution', 'same slope', 'inconsistent']),
   ('If both equations are the same line there are infinitely many solutions (dependent equations)', ['same line', 'infinitely', 'dependent', 'every point'])),
 T('a_meth', 'Substitution or addition?', 'Your friend asks: \u201cWhen should I use substitution and when should I use the addition method?\u201d',
   ('Substitution is easiest when a variable is already alone or has coefficient 1 or \u22121', ['already', 'alone', 'isolate', 'coefficient of 1', 'coefficient 1', 'easy to solve']),
   ('The addition method is easiest when both equations are in standard form and a variable can be made to cancel', ['standard form', 'cancel', 'opposite', 'eliminate', 'add the equations']),
   ('Both methods give the same answer, so check it in both original equations', ['same answer', 'check', 'both equations', 'both original'])),
 T('a_words2', 'Setting up a word problem with two unknowns', 'Your friend asks: \u201cHow do I turn a story with two unknowns into equations?\u201d',
   ('Define each unknown with a letter and what it counts, including units', ['let', 'define', 'variable', 'stands for', 'unknown']),
   ('Write one equation for each fact in the story, usually one about how many and one about how much', ['two equations', 'one equation', 'each fact', 'each sentence', 'how many', 'how much']),
   ('Solve, answer the question that was asked, and check in the story', ['check', 'answer', 'question', 'asked', 'story'])),
 T('a_shade', 'Graphing an inequality in two variables', 'Your friend asks: \u201cHow do I know if the line is dashed or solid, and which side to shade?\u201d',
   ('Graph the boundary line by replacing the inequality symbol with an equals sign', ['boundary', 'equals', 'replace', 'line']),
   ('Dashed for < and >, solid for \u2264 and \u2265', ['dashed', 'solid', 'strict', 'included', 'not included']),
   ('Shade the side that makes the inequality true: use a test point such as (0, 0)', ['test point', 'shade', 'substitute', '(0, 0)', 'origin', 'true']))]
