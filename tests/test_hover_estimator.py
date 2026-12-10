import unittest

from hover_estimator import (
    HoverInput,
    calculate_bare_stack,
    calculate_hover,
    format_condition_summary,
    load_sample_cells,
    round_tenth,
)


class TestHoverEstimator(unittest.TestCase):
    def test_default_condition_a_matches_web_calculator(self):
        inp = HoverInput(capacity_ah=39, reserve_percent=20, current_a=60, target_minutes=30, payload_kg=2)
        res = calculate_hover(inp)
        self.assertEqual(round_tenth(res.net_capacity_ah), 31.2)
        self.assertEqual(round_tenth(res.hover_minutes), 31.2)
        self.assertEqual(round_tenth(res.margin_minutes), 1.2)
        self.assertEqual(round_tenth(res.max_average_current_a), 62.4)
        self.assertEqual(
            format_condition_summary("A", inp, res),
            "Condition A: target 30 min at 60 A average; estimated hover 31.2 min (1.2 min to spare). Payload: 2 kg.",
        )

    def test_default_condition_b_matches_web_calculator(self):
        inp = HoverInput(capacity_ah=39, reserve_percent=20, current_a=80, target_minutes=30, payload_kg=5)
        res = calculate_hover(inp)
        self.assertEqual(round_tenth(res.net_capacity_ah), 31.2)
        self.assertEqual(round_tenth(res.hover_minutes), 23.4)
        self.assertEqual(round_tenth(res.margin_minutes), -6.6)
        self.assertEqual(round_tenth(res.max_average_current_a), 62.4)
        self.assertEqual(
            format_condition_summary("B", inp, res),
            "Condition B: target 30 min at 80 A average; estimated hover 23.4 min (6.6 min short). Payload: 5 kg.",
        )

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            calculate_hover(HoverInput(capacity_ah=0, reserve_percent=20, current_a=60, target_minutes=30))
        with self.assertRaises(ValueError):
            calculate_hover(HoverInput(capacity_ah=39, reserve_percent=100, current_a=60, target_minutes=30))

    def test_bare_cell_stack_calculations(self):
        cells = load_sample_cells()
        s40a = calculate_bare_stack(cells["ER087187H040A"], 12)
        self.assertEqual(s40a["nominal_voltage"], "42 V")
        self.assertEqual(s40a["nominal_energy"], "1.6800 kWh")
        self.assertEqual(s40a["bare_cell_weight"], "4.404 ± 0.120 kg")
        self.assertEqual(s40a["max_continuous_a"], "3C (120 A)")

        s25b = calculate_bare_stack(cells["ER074172H025B"], 12)
        self.assertEqual(s25b["nominal_voltage"], "41.76 V")
        self.assertEqual(s25b["nominal_energy"], "1.0440 kWh")
        self.assertEqual(s25b["bare_cell_weight"], "Confirm via datasheet")

        s39b = calculate_bare_stack(cells["ER087187H039B"], 14)
        self.assertEqual(s39b["nominal_voltage"], "50.4 V")
        self.assertEqual(s39b["nominal_energy"], "1.9656 kWh")
        self.assertEqual(s39b["bare_cell_weight"], "5.516 ± 0.140 kg")


if __name__ == "__main__":
    unittest.main()
