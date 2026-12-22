"""Checks on the link and line scores. Run: python3 -m unittest discover tests"""
import json, os, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(__file__), '..', 'skill', 'trace-family-tree')
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import draw_tree as D


def yes(i, **k):
    return dict(id=i, status='confirmed', source='s', **k)


def maybe(i, chance, **k):
    return dict(id=i, status='unconfirmed', chance=chance, source='s', why='w', **k)


def tree(people):
    data = {'root': 'a', 'people': {k: {'name': k, 'parents': v} for k, v in people.items()}}
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
        json.dump(data, fh)
    try:
        d, P, warn = D.load(fh.name)
        top, _ = D.build(P, 'a')
    finally:
        os.unlink(fh.name)
    return {'/'.join(n['path']): n for n in D.flat(top)}, warn


class Scores(unittest.TestCase):
    def test_line_is_the_product_of_links(self):
        n, _ = tree({'a': [maybe('b', 85)], 'b': [yes('c')], 'c': [maybe('d', 55)], 'd': []})
        self.assertAlmostEqual(n['a/b/c']['line'], 0.85)
        self.assertAlmostEqual(n['a/b/c/d']['line'], 0.85 * 0.55)

    def test_given_multiplies_shared_doubt_once(self):
        n, _ = tree({'a': [maybe('f', 85), maybe('m', 95, given='f')], 'f': [], 'm': []})
        self.assertAlmostEqual(n['a/m']['line'], 0.85 * 0.95)

    def test_surest_route_is_followed(self):
        n, _ = tree({'a': [yes('f'), yes('m')], 'f': [maybe('x', 30)], 'm': [yes('n')],
                     'n': [yes('x')], 'x': [yes('y')], 'y': []})
        self.assertEqual(n['a/m/n/x/y']['line'], 1)
        self.assertNotIn('a/f/x/y', n)
        self.assertTrue(n['a/f/x']['repeat'])
        self.assertAlmostEqual(n['a/f/x']['line'], 0.3)

    def test_equal_routes_prefer_the_shorter(self):
        n, _ = tree({'a': [yes('f'), yes('m')], 'f': [yes('x')], 'm': [yes('n')], 'n': [yes('x')], 'x': [yes('y')], 'y': []})
        self.assertIn('a/f/x/y', n)

    def test_label_and_number_agree_at_half(self):
        n, _ = tree({'a': [maybe('b', 75)], 'b': [maybe('c', 65)], 'c': [], })
        self.assertEqual(D.badge(n['a/b/c'], D.LABELS), 'POSSIBLE · LINK 65% · LINE 49%')
        self.assertEqual(D.pct(0.496, True), '49%')
        self.assertEqual((D.grade(0.5), D.pct(0.5, True)), ('likely', '50%'))

    def test_unconfirmed_never_prints_100(self):
        self.assertEqual(D.pct(0.9999), '99%')


class BadData(unittest.TestCase):
    def test_rival_fathers_over_100(self):
        with self.assertRaises(SystemExit):
            tree({'a': [maybe('f', 70, role='father'), maybe('g', 60, role='father')], 'f': [], 'g': []})

    def test_two_mothers_are_fine(self):
        tree({'a': [yes('m', role='mother'), yes('n', role='mother')], 'm': [], 'n': []})
        tree({'a': [maybe('m', 80, role='mother', type='Birth mother'), yes('n', role='mother', type='Adoptive mother')],
              'm': [], 'n': []})

    def test_three_untyped_parents_warn(self):
        _, w = tree({'a': [yes('b'), yes('c'), yes('d')], 'b': [], 'c': [], 'd': []})
        self.assertTrue(any('more than two parents' in x for x in w))

    def test_false_precision_warns(self):
        _, w = tree({'a': [maybe('b', 82)], 'b': []})
        self.assertTrue(any('steps of 5' in x for x in w))

    def test_circles_are_caught_on_any_route(self):
        for people in ({'a': [yes('b')], 'b': [yes('a')]},
                       {'a': [yes('b'), yes('c')], 'b': [yes('c')], 'c': [yes('b')]}):
            with self.assertRaises(SystemExit):
                tree(people)


if __name__ == '__main__':
    unittest.main()
