"""Run with sage -python test_projective_map_checks.py."""

from pathlib import Path
import unittest

from sage.all import GF, Integer, PolynomialRing, ProjectiveSpace, QQ
from sage.repl.load import load

load(str(Path(__file__).with_name("projective_map_checks.sage")), globals())


class TestProjectiveMaps(unittest.TestCase):
    def test_row_space_ignores_redundant_generators(self):
        field = GF(3)
        key = canonical_row_space([(1, 0)], field)
        self.assertEqual(key, canonical_row_space([(2, 0), (1, 0), (0, 0)], field))
        self.assertNotEqual(key, canonical_row_space([(0, 1)], field))
        self.assertEqual(canonical_row_space([(0, 0)], field), ())

    def test_empty_presentations(self):
        plane = ProjectiveSpace(GF(2), 2, names=("x", "y", "z"))
        ring = plane.coordinate_ring()
        for forms in ((ring.one(),), ring.gens()):
            with self.subTest(forms=forms):
                result = scheme_support_summary(forms, plane)
                self.assertEqual(result["dimension"], -1)
                self.assertEqual(result["components"], 0)
                self.assertEqual(result["geometric_points"], 0)
                self.assertEqual(result["degree"], 0)

    def test_nonreduced_point(self):
        plane = ProjectiveSpace(GF(2), 2, names=("x", "y", "z"))
        x, y, _ = plane.coordinate_ring().gens()
        result = scheme_support_summary((x**2, y), plane)
        self.assertEqual(result["dimension"], 0)
        self.assertEqual(result["components"], 1)
        self.assertEqual(result["geometric_points"], 1)
        self.assertEqual(result["degree"], 2)

    def test_presentations_and_a_dependent_triple(self):
        ring = PolynomialRing(QQ, names=("x", "y", "z"))
        x, y, z = ring.gens()
        q = (0, 1, 0)
        self.assertFalse(target_is_in_geometric_image((x*x, x*y, x*z), q))
        self.assertEqual(projective_residual_fibre_ideal((x, y, z), q), ring.ideal(x, z))
        projection = (x, y, ring.zero())
        self.assertEqual(projective_residual_fibre_ideal(projection, q), ring.ideal(x))
        self.assertFalse(target_is_in_geometric_image(projection, (0, 0, 1)))

    def test_separable_and_inseparable_residue_degrees(self):
        k = GF(2)
        plane = ProjectiveSpace(k, 2, names=("x", "y", "z"))
        x, y, z = plane.coordinate_ring().gens()
        separable = scheme_support_summary((x**2+x*z+z**2, y), plane)
        self.assertEqual(separable["geometric_points"], 2)

        field = PolynomialRing(k, "t").fraction_field()
        plane = ProjectiveSpace(field, 2, names=("x", "y", "z"))
        x, y, z = plane.coordinate_ring().gens()
        inseparable = scheme_support_summary((x**2-field.gen()*z**2, y), plane)
        self.assertEqual(inseparable["components"], 1)
        self.assertEqual(inseparable["degree"], 2)
        self.assertIsNone(inseparable["geometric_points"])

    def test_target_over_an_extension(self):
        field = GF(4, name="a")
        a = field.gen()
        ring = PolynomialRing(field, names=("x", "y", "z"))
        x, y, z = ring.gens()
        fibre = projective_residual_fibre_ideal((x, y, z), (1, a, 0))
        self.assertEqual(fibre, ring.ideal(y-a*x, z))


if __name__ == "__main__":
    unittest.main()
