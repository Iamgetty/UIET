import unittest

from uiet.recovery_state_minimization import RecoveryStateComponent, StateKind
from uiet.encoding_cost_sensitivity import (
    EncodingCostModel, compare_encoding_cost_sensitivity,
)


class EncodingCostSensitivityTests(unittest.TestCase):
    def test_one_direct_candidate_is_minimum_under_all_models(self):
        result = compare_encoding_cost_sensitivity(
            target_payload=b"X",
            components=(
                RecoveryStateComponent("direct", StateKind.DIRECT, data=b"X"),
                RecoveryStateComponent("noise", StateKind.DIRECT, data=b"Y"),
            ),
        )
        self.assertTrue(result.minimum_sets_identical_across_models)
        self.assertTrue(all(item.minimum_component_sets == (("direct",),)
                            for item in result.model_results))

    def test_raw_label_cost_can_change_winning_route(self):
        target = b"A"
        direct = RecoveryStateComponent("a-very-long-direct-component-name", StateKind.DIRECT, data=target)
        fragments = (
            RecoveryStateComponent("f1", StateKind.FRAGMENT, b"A", "o", "r", 0, 1),
        )
        result = compare_encoding_cost_sensitivity(
            target_payload=target, components=(direct, *fragments),
        )
        raw = next(x for x in result.model_results if x.model is EncodingCostModel.RAW_LABEL_UTF8)
        primitive = next(x for x in result.model_results if x.model is EncodingCostModel.PRIMITIVE_LOWER_BOUND)
        self.assertNotEqual(raw.minimum_component_sets, primitive.minimum_component_sets)

    def test_identifier_renaming_does_not_change_fixed_reference_cost(self):
        first = compare_encoding_cost_sensitivity(
            target_payload=b"AB",
            components=(RecoveryStateComponent("a", StateKind.DIRECT, data=b"AB"),),
        )
        renamed = compare_encoding_cost_sensitivity(
            target_payload=b"AB",
            components=(RecoveryStateComponent("an-extremely-long-label", StateKind.DIRECT, data=b"AB"),),
        )
        a = next(x for x in first.model_results if x.model is EncodingCostModel.FIXED_REFERENCE)
        b = next(x for x in renamed.model_results if x.model is EncodingCostModel.FIXED_REFERENCE)
        self.assertEqual(a.minimum_bits, b.minimum_bits)

    def test_identifier_renaming_changes_raw_label_cost(self):
        first = compare_encoding_cost_sensitivity(
            target_payload=b"AB",
            components=(RecoveryStateComponent("a", StateKind.DIRECT, data=b"AB"),),
        )
        renamed = compare_encoding_cost_sensitivity(
            target_payload=b"AB",
            components=(RecoveryStateComponent("a-much-longer-identifier", StateKind.DIRECT, data=b"AB"),),
        )
        a = next(x for x in first.model_results if x.model is EncodingCostModel.RAW_LABEL_UTF8)
        b = next(x for x in renamed.model_results if x.model is EncodingCostModel.RAW_LABEL_UTF8)
        self.assertGreater(b.minimum_bits, a.minimum_bits)

    def test_fragment_structure_is_charged_by_fixed_reference_model(self):
        result = compare_encoding_cost_sensitivity(
            target_payload=b"AB",
            components=(
                RecoveryStateComponent("left", StateKind.FRAGMENT, b"A", "observer", "rep", 0, 2),
                RecoveryStateComponent("right", StateKind.FRAGMENT, b"B", "observer", "rep", 1, 2),
            ),
        )
        lower = next(x for x in result.model_results if x.model is EncodingCostModel.PRIMITIVE_LOWER_BOUND)
        structural = next(x for x in result.model_results if x.model is EncodingCostModel.FIXED_REFERENCE)
        self.assertGreater(structural.minimum_bits, lower.minimum_bits)

    def test_constraint_equation_cost_is_included(self):
        from uiet.continuity_mechanism_comparison import BinaryConstraint
        value = int.from_bytes(b"A", "little")
        component = RecoveryStateComponent(
            "equations", StateKind.CONSTRAINTS, observer_id="o",
            equations=tuple(
                BinaryConstraint(1 << bit, (value >> bit) & 1)
                for bit in range(8)
            ),
        )
        result = compare_encoding_cost_sensitivity(target_payload=b"A", components=(component,))
        lower = next(x for x in result.model_results if x.model is EncodingCostModel.PRIMITIVE_LOWER_BOUND)
        self.assertIsNotNone(lower.minimum_bits)
        self.assertGreater(lower.minimum_bits, 0)

    def test_no_recovery_returns_no_minimum_for_every_model(self):
        result = compare_encoding_cost_sensitivity(
            target_payload=b"A",
            components=(RecoveryStateComponent("wrong", StateKind.DIRECT, data=b"B"),),
        )
        self.assertTrue(all(x.minimum_bits is None for x in result.model_results))
        self.assertTrue(result.minimum_sets_identical_across_models)
        self.assertTrue(all(item.minimum_component_sets == () for item in result.model_results))

    def test_equal_cost_ties_are_preserved(self):
        result = compare_encoding_cost_sensitivity(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("a", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("b", StateKind.DIRECT, data=b"A"),
            ),
        )
        for item in result.model_results:
            self.assertEqual(len(item.minimum_component_sets), 2)

    def test_subset_count_is_exhaustive(self):
        result = compare_encoding_cost_sensitivity(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("a", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("b", StateKind.DIRECT, data=b"B"),
                RecoveryStateComponent("c", StateKind.DIRECT, data=b"C"),
            ),
        )
        self.assertEqual(result.subsets_evaluated, 7)

    def test_component_limit_is_inherited(self):
        components = tuple(RecoveryStateComponent(str(i), StateKind.DIRECT, data=b"x") for i in range(17))
        with self.assertRaises(ValueError):
            compare_encoding_cost_sensitivity(target_payload=b"A", components=components)

    def test_constraint_solver_bound_is_explicit(self):
        from uiet.continuity_mechanism_comparison import BinaryConstraint
        item = RecoveryStateComponent(
            "eq", StateKind.CONSTRAINTS, observer_id="o",
            equations=(BinaryConstraint(1, 0),),
        )
        with self.assertRaises(ValueError):
            compare_encoding_cost_sensitivity(target_payload=b"A" * 513, components=(item,))

    def test_empty_target_is_rejected(self):
        with self.assertRaises(ValueError):
            compare_encoding_cost_sensitivity(target_payload=b"", components=())

    def test_fragment_id_spelling_affects_raw_cost_not_fixed_cost(self):
        def run(rep):
            return compare_encoding_cost_sensitivity(
                target_payload=b"AB",
                components=(
                    RecoveryStateComponent("f1", StateKind.FRAGMENT, b"A", "o", rep, 0, 2),
                    RecoveryStateComponent("f2", StateKind.FRAGMENT, b"B", "o", rep, 1, 2),
                ),
            )
        short, long = run("r"), run("a-very-long-representation-identifier")
        fixed_short = next(x.minimum_bits for x in short.model_results if x.model is EncodingCostModel.FIXED_REFERENCE)
        fixed_long = next(x.minimum_bits for x in long.model_results if x.model is EncodingCostModel.FIXED_REFERENCE)
        raw_short = next(x.minimum_bits for x in short.model_results if x.model is EncodingCostModel.RAW_LABEL_UTF8)
        raw_long = next(x.minimum_bits for x in long.model_results if x.model is EncodingCostModel.RAW_LABEL_UTF8)
        self.assertEqual(fixed_short, fixed_long)
        self.assertGreater(raw_long, raw_short)


if __name__ == "__main__":
    unittest.main()
