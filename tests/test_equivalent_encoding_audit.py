import unittest

from uiet.continuity_mechanism_comparison import (
    BinaryConstraint, MechanismClass, ObserverConstraintSet, RepresentationFragment,
)
from uiet.equivalent_encoding_audit import (
    ConstraintEncodingVariant, FragmentEncodingVariant, audit_equivalent_encodings,
)


def _equations(payload: bytes):
    value = int.from_bytes(payload, "little")
    return tuple(BinaryConstraint(1 << bit, (value >> bit) & 1)
                 for bit in range(len(payload) * 8))


def _mixed_equations(payload: bytes):
    base = _equations(payload)
    mixed = list(base)
    # Replace adjacent singleton rows with their XOR and retain one singleton
    # from each pair, yielding an invertible equivalent system.
    result = []
    for index in range(0, len(base), 2):
        left, right = base[index], base[index + 1]
        result.extend((
            BinaryConstraint(left.coefficients ^ right.coefficients,
                             left.value ^ right.value),
            right,
        ))
    return tuple(result)


class EquivalentEncodingAuditTests(unittest.TestCase):
    def test_different_fragment_boundaries_recover_same_payload(self):
        target = b"ABCDEFGH"
        variants = (
            FragmentEncodingVariant("one-cut", (
                RepresentationFragment("A", "r1", 0, b"ABCD"),
                RepresentationFragment("B", "r1", 4, b"EFGH"),
            )),
            FragmentEncodingVariant("many-cuts", (
                RepresentationFragment("A", "r2", 0, b"A"),
                RepresentationFragment("B", "r2", 1, b"BC"),
                RepresentationFragment("C", "r2", 3, b"DEF"),
                RepresentationFragment("D", "r2", 6, b"GH"),
            )),
        )
        result = audit_equivalent_encodings(target_payload=target, fragment_variants=variants)
        self.assertTrue(result.fragment_variants_all_recover_exactly)
        self.assertTrue(result.fragment_payloads_agree)
        self.assertEqual([x.recovered_payload for x in result.fragment_results], [target, target])

    def test_reordered_fragments_are_equivalent(self):
        target = b"wxyz"
        fragments = (
            RepresentationFragment("A", "r", 0, b"wx"),
            RepresentationFragment("B", "r", 2, b"yz"),
        )
        result = audit_equivalent_encodings(target_payload=target, fragment_variants=(
            FragmentEncodingVariant("forward", fragments),
            FragmentEncodingVariant("reverse", tuple(reversed(fragments))),
        ))
        self.assertTrue(result.fragment_variants_all_recover_exactly)

    def test_incomplete_partition_fails_exact_recovery(self):
        result = audit_equivalent_encodings(target_payload=b"abcd", fragment_variants=(
            FragmentEncodingVariant("incomplete", (
                RepresentationFragment("A", "r", 0, b"ab"),
            )),
        ))
        self.assertFalse(result.fragment_variants_all_recover_exactly)
        self.assertEqual(result.fragment_results[0].classification, MechanismClass.INSUFFICIENT_EVIDENCE)

    def test_conflicting_overlap_fails(self):
        result = audit_equivalent_encodings(target_payload=b"abc", fragment_variants=(
            FragmentEncodingVariant("conflict", (
                RepresentationFragment("A", "r", 0, b"ab"),
                RepresentationFragment("B", "r", 1, b"Xc"),
            )),
        ))
        self.assertEqual(result.fragment_results[0].classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_distinct_gf2_bases_recover_same_payload(self):
        target = bytes([0xA5, 0x3C])
        variants = (
            ConstraintEncodingVariant("identity-basis", (
                ObserverConstraintSet("A", _equations(target)),
            )),
            ConstraintEncodingVariant("mixed-basis", (
                ObserverConstraintSet("A", _mixed_equations(target)),
            )),
        )
        result = audit_equivalent_encodings(target_payload=target, constraint_variants=variants)
        self.assertTrue(result.constraint_variants_all_recover_exactly)
        self.assertTrue(result.constraint_payloads_agree)

    def test_equation_order_and_redundancy_do_not_change_solution(self):
        target = b"Q"
        equations = _equations(target)
        redundant = equations + (
            BinaryConstraint(equations[0].coefficients ^ equations[1].coefficients,
                             equations[0].value ^ equations[1].value),
            equations[0],
        )
        result = audit_equivalent_encodings(target_payload=target, constraint_variants=(
            ConstraintEncodingVariant("base", (ObserverConstraintSet("A", equations),)),
            ConstraintEncodingVariant("reordered-redundant", (
                ObserverConstraintSet("A", tuple(reversed(redundant))),
            )),
        ))
        self.assertTrue(result.constraint_variants_all_recover_exactly)

    def test_underdetermined_equivalent_claim_is_rejected_by_result(self):
        result = audit_equivalent_encodings(target_payload=b"A", constraint_variants=(
            ConstraintEncodingVariant("underdetermined", (
                ObserverConstraintSet("A", (BinaryConstraint(1, 1),)),
            )),
        ))
        self.assertFalse(result.constraint_variants_all_recover_exactly)
        self.assertIsNone(result.constraint_results[0].recovered_payload)

    def test_each_observer_must_recover(self):
        equations = _equations(b"A")
        result = audit_equivalent_encodings(target_payload=b"A", constraint_variants=(
            ConstraintEncodingVariant("two-observers", (
                ObserverConstraintSet("A", equations),
                ObserverConstraintSet("B", equations[:-1]),
            )),
        ))
        self.assertFalse(result.constraint_variants_all_recover_exactly)

    def test_duplicate_variant_ids_rejected(self):
        with self.assertRaises(ValueError):
            audit_equivalent_encodings(target_payload=b"A", fragment_variants=(
                FragmentEncodingVariant("same", ()),
                FragmentEncodingVariant("same", ()),
            ))

    def test_invalid_target_rejected(self):
        with self.assertRaises(ValueError):
            audit_equivalent_encodings(target_payload=b"")

    def test_constraint_target_bound_enforced(self):
        with self.assertRaises(ValueError):
            audit_equivalent_encodings(target_payload=b"x" * 513, constraint_variants=(
                ConstraintEncodingVariant("too-large", (ObserverConstraintSet("A", ()),)),
            ))

    def test_empty_families_are_not_reported_as_success(self):
        result = audit_equivalent_encodings(target_payload=b"A")
        self.assertFalse(result.fragment_variants_all_recover_exactly)
        self.assertFalse(result.constraint_variants_all_recover_exactly)
        self.assertTrue(result.fragment_payloads_agree)
        self.assertTrue(result.constraint_payloads_agree)


if __name__ == "__main__":
    unittest.main()
