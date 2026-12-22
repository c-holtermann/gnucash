import operator
from fractions import Fraction
from unittest import TestCase, main

from gnucash import GncNumeric, GNC_DENOM_AUTO, GNC_HOW_DENOM_FIXED, \
    GNC_HOW_RND_NEVER, GNC_HOW_RND_FLOOR, GNC_HOW_RND_CEIL

class TestGncNumeric(TestCase):
    def test_defaut(self):
        num = GncNumeric()
        self.assertEqual(str(num), "0/1")
        self.assertEqual(num.num(), 0)
        self.assertEqual(num.denom(), 1)

    def test_from_num_denom(self):
        num = GncNumeric(1, 2)
        self.assertEqual(str(num), "1/2")
        self.assertEqual(num.num(), 1)
        self.assertEqual(num.denom(), 2)

    def test_from_int(self):
        num = GncNumeric(3)
        self.assertEqual(str(num), "3/1")
        self.assertEqual(num.num(), 3)
        self.assertEqual(num.denom(), 1)

        with self.assertRaises(Exception) as context:
            GncNumeric((2**64)+1)

        #On Linux it raises an OverflowError while on MacOS it's a TypeError.
        self.assertTrue(isinstance(context.exception, TypeError) or
                        isinstance(context.exception, OverflowError))

    def test_from_float(self):
        num = GncNumeric(3.1, 20, GNC_HOW_DENOM_FIXED | GNC_HOW_RND_NEVER)
        self.assertEqual(str(num), "62/20")
        self.assertEqual(num.num(), 62)
        self.assertEqual(num.denom(), 20)

        num = GncNumeric(1/3.0, 10000000000, GNC_HOW_RND_FLOOR)
        self.assertEqual(str(num), "3333333333/10000000000")
        self.assertEqual(num.num(), 3333333333)
        self.assertEqual(num.denom(), 10000000000)

        num = GncNumeric(1/3.0, 10000000000, GNC_HOW_RND_CEIL)
        self.assertEqual(str(num), "3333333334/10000000000")
        self.assertEqual(num.num(), 3333333334)
        self.assertEqual(num.denom(), 10000000000)

    def test_from_float_auto(self):
        num = GncNumeric(3.1)
        self.assertEqual(str(num), "31/10")
        self.assertEqual(num.num(), 31)
        self.assertEqual(num.denom(), 10)

    def test_from_instance(self):
        orig = GncNumeric(3)
        num = GncNumeric(instance=orig.instance)
        self.assertEqual(str(num), "3/1")
        self.assertEqual(num.num(), 3)
        self.assertEqual(num.denom(), 1)

    def test_from_str(self):
        num = GncNumeric("3.1")
        self.assertEqual(str(num), "31/10")
        self.assertEqual(num.num(), 31)
        self.assertEqual(num.denom(), 10)

        num = GncNumeric("1/3")
        self.assertEqual(str(num), "1/3")
        self.assertEqual(num.num(), 1)
        self.assertEqual(num.denom(), 3)

    def test_from_fraction(self):
        for fraction in (Fraction(0), Fraction(1, 3), Fraction(2, -6),
                         Fraction(2**53 + 1, 2), Fraction(-(2**63)),
                         Fraction(2**63 - 1), Fraction(1, 2**63 - 1)):
            with self.subTest(fraction=fraction):
                num = GncNumeric(fraction)
                self.assertEqual(num.num(), fraction.numerator)
                self.assertEqual(num.denom(), fraction.denominator)
                self.assertEqual(num.to_fraction(), fraction)

    def test_from_fraction_overflow(self):
        for fraction in (Fraction(2**63), Fraction(-2**63 - 1),
                         Fraction(1, 2**63)):
            with self.subTest(fraction=fraction):
                with self.assertRaises(OverflowError):
                    GncNumeric(fraction)

    def test_to_str(self):
        num = GncNumeric("1000/3")
        self.assertEqual(str(num), "1000/3")

        num = GncNumeric(1, 0)
        self.assertEqual(str(num), "1/0")

    def test_to_double(self):
        for test_num in [0.0, 1.1, -1.1, 1/3.0]:
            self.assertEqual(GncNumeric(test_num).to_double(), test_num)

    def test_to_fraction(self):
        fraction = GncNumeric("1000/3").to_fraction()
        self.assertIsInstance(fraction, Fraction)
        self.assertEqual(fraction.numerator, 1000)
        self.assertEqual(fraction.denominator, 3)

    def test_fraction_arithmetic(self):
        operations = (operator.add, operator.sub, operator.mul,
                      operator.truediv, operator.floordiv)
        for num in (GncNumeric(7, 2), GncNumeric(-7, 2),
                    GncNumeric(3, -100)):
            for fraction in (Fraction(3, 2), Fraction(-3, 2)):
                exact = num.to_fraction()
                for op in operations:
                    with self.subTest(num=str(num), fraction=fraction,
                                      op=op.__name__):
                        forward = op(num, fraction)
                        reverse = op(fraction, num)
                        self.assertIsInstance(forward, GncNumeric)
                        self.assertIsInstance(reverse, GncNumeric)
                        self.assertEqual(forward.to_fraction(), op(exact, fraction))
                        self.assertEqual(reverse.to_fraction(), op(fraction, exact))

    def test_fraction_inplace_arithmetic(self):
        operations = ((operator.iadd, operator.add),
                      (operator.isub, operator.sub),
                      (operator.imul, operator.mul),
                      (operator.itruediv, operator.truediv),
                      (operator.ifloordiv, operator.floordiv))
        fraction = Fraction(3, 2)
        for inplace_op, op in operations:
            with self.subTest(op=op.__name__):
                num = GncNumeric(-7, 2)
                exact = num.to_fraction()
                result = inplace_op(num, fraction)
                self.assertIsInstance(result, GncNumeric)
                self.assertEqual(result.to_fraction(), op(exact, fraction))
                self.assertEqual(num.to_fraction(), exact)

    def test_fraction_arithmetic_operand_overflow(self):
        num = GncNumeric(1)
        for fraction in (Fraction(2**63), Fraction(1, 2**63)):
            for op in (operator.add, operator.sub, operator.mul,
                       operator.truediv, operator.floordiv):
                with self.subTest(fraction=fraction, op=op.__name__):
                    with self.assertRaises(OverflowError):
                        op(num, fraction)
                    with self.assertRaises(OverflowError):
                        op(fraction, num)

    def test_fraction_arithmetic_native_error_semantics(self):
        # Mixed operations must retain the native error/overflow policy,
        # not introduce Fraction's ZeroDivisionError or unbounded results.
        def outcome(op, a, b):
            try:
                result = op(a, b)
            except Exception as exc:
                return ('exception', type(exc))
            self.assertIsInstance(result, GncNumeric)
            # Native error values have denominator zero; do not compare
            # those values using GncNumeric.__eq__ or to_fraction().
            return ('numeric', result.num(), result.denom())

        for op, num, fraction in (
                (operator.truediv, GncNumeric(1), Fraction(0)),
                (operator.floordiv, GncNumeric(1), Fraction(0)),
                (operator.truediv, GncNumeric(0), Fraction(1)),
                (operator.floordiv, GncNumeric(0), Fraction(1)),
                (operator.add, GncNumeric(2**62), Fraction(2**62)),
                (operator.mul, GncNumeric(2**62), Fraction(3))):
            with self.subTest(op=op.__name__, num=str(num), fraction=fraction):
                converted = GncNumeric(fraction)
                self.assertEqual(outcome(op, num, fraction),
                                 outcome(op, num, converted))
                self.assertEqual(outcome(op, fraction, num),
                                 outcome(op, converted, num))

    def test_native_numeric_comparisons(self):
        num = GncNumeric(2, 4)
        exact = Fraction(1, 2)
        operations = (operator.eq, operator.ne, operator.lt, operator.le,
                      operator.gt, operator.ge)
        # Compare with native representations of equal and unequal
        # values. These floats are exactly representable in binary.
        for other, expected in ((GncNumeric(1, 4), Fraction(1, 4)),
                                (GncNumeric(1, 2), exact),
                                (GncNumeric(3, 4), Fraction(3, 4)),
                                (0, 0), (1, 1),
                                (0.25, Fraction(1, 4)),
                                (0.5, exact),
                                (0.75, Fraction(3, 4))):
            for op in operations:
                with self.subTest(other=other, op=op.__name__):
                    self.assertEqual(op(num, other), op(exact, expected))
                    self.assertEqual(op(other, num), op(expected, exact))

    def test_comparison_unsupported_operand(self):
        num = GncNumeric(1, 2)
        other = object()
        self.assertIs(num.__eq__(other), NotImplemented)
        self.assertIs(num.__lt__(other), NotImplemented)
        self.assertNotEqual(num, other)
        self.assertNotEqual(other, num)
        with self.assertRaises(TypeError):
            num < other
        with self.assertRaises(TypeError):
            other < num

    def test_fraction_comparisons(self):
        # Also compare values that cannot themselves be converted into a
        # GncNumeric, and distinguish numbers past the float precision limit.
        for num in (GncNumeric(2, 4), GncNumeric(-1, 2),
                    GncNumeric(3, -100), GncNumeric(-3, -100),
                    GncNumeric(2**53 + 1), GncNumeric()):
            exact = num.to_fraction()
            for fraction in (exact, exact - Fraction(1, 2**70),
                             exact + Fraction(1, 2**70),
                             Fraction(2**100), Fraction(-2**100)):
                with self.subTest(num=str(num), fraction=fraction):
                    self.assertEqual(num == fraction, exact == fraction)
                    self.assertEqual(fraction == num, fraction == exact)
                    self.assertEqual(num != fraction, exact != fraction)
                    self.assertEqual(fraction != num, fraction != exact)
                    self.assertEqual(num < fraction, exact < fraction)
                    self.assertEqual(fraction < num, fraction < exact)
                    self.assertEqual(num <= fraction, exact <= fraction)
                    self.assertEqual(fraction <= num, fraction <= exact)
                    self.assertEqual(num > fraction, exact > fraction)
                    self.assertEqual(fraction > num, fraction > exact)
                    self.assertEqual(num >= fraction, exact >= fraction)
                    self.assertEqual(fraction >= num, fraction >= exact)

    def test_fraction_comparison_invalid_numeric(self):
        invalid = GncNumeric(1, 0)
        fraction = Fraction(1)
        self.assertNotEqual(invalid, fraction)
        self.assertNotEqual(fraction, invalid)
        with self.assertRaises(TypeError):
            invalid < fraction
        with self.assertRaises(TypeError):
            fraction < invalid

    def test_reflected_operators(self):
        # A plain number on the left must stay the left-hand operand.
        self.assertEqual(10 - GncNumeric(3), GncNumeric(7))
        self.assertEqual(1.5 - GncNumeric(1, 2), GncNumeric(1))
        self.assertEqual(10 / GncNumeric(4), GncNumeric(5, 2))
        self.assertEqual(1 / GncNumeric(3), GncNumeric(1, 3))
        self.assertEqual(7 // GncNumeric(2), GncNumeric(3))
        self.assertEqual(10 + GncNumeric(3), GncNumeric(13))
        self.assertEqual(10 * GncNumeric(3), GncNumeric(30))

    def test_to_int(self):
        # int() truncates towards zero and must not round through a float.
        self.assertEqual(int(GncNumeric(7, 2)), 3)
        self.assertEqual(int(GncNumeric(-7, 2)), -3)
        self.assertEqual(int(GncNumeric(2**53 + 1)), 2**53 + 1)
        self.assertEqual(int(GncNumeric(-(2**62 + 1), 1)), -(2**62 + 1))
        self.assertEqual(int(GncNumeric(3, -100)), 300)
        self.assertEqual(int(GncNumeric(-3, -100)), -300)

    def test_floordiv(self):
        # // rounds towards negative infinity, as it does for int and Fraction.
        self.assertEqual(GncNumeric(7, 2) // 1, GncNumeric(3))
        self.assertEqual(GncNumeric(-7, 2) // 1, GncNumeric(-4))
        self.assertEqual(GncNumeric(-1, 2) // 1, GncNumeric(-1))
        self.assertEqual(GncNumeric(-7) // GncNumeric(2), GncNumeric(-4))
        self.assertEqual(-7 // GncNumeric(2), GncNumeric(-4))
        self.assertEqual(GncNumeric(-6) // 3, GncNumeric(-2))
        self.assertEqual(GncNumeric(7) // -2, GncNumeric(-4))
        self.assertEqual(GncNumeric(-7) // GncNumeric(-2), GncNumeric(3))
        self.assertEqual(GncNumeric(7) // GncNumeric(3, 2), GncNumeric(4))
        self.assertEqual(GncNumeric(-7) // GncNumeric(3, 2), GncNumeric(-5))

    def test_incorect_args(self):
        with self.assertRaises(TypeError):
            GncNumeric(1, 2, 3)

        with self.assertRaises(TypeError):
            GncNumeric("1", 2)

        with self.assertRaises(TypeError):
            GncNumeric(1.1, "round")

        with self.assertRaises(TypeError):
            GncNumeric(complex(1, 1))

    def test_num_denom_read_only(self):
        # num/denom are read-only accessor methods, not writable fields.
        # Assigning to them used to silently do nothing and corrupt data
        # (Bug 799796); it must now raise instead.
        num = GncNumeric(1, 2)
        with self.assertRaises(AttributeError):
            num.num = 5
        with self.assertRaises(AttributeError):
            num.denom = 5
        # The value is unchanged and the accessors still work.
        self.assertEqual(num.num(), 1)
        self.assertEqual(num.denom(), 2)

if __name__ == '__main__':
    main()
