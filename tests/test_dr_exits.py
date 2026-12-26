"""Offline invariants for the DR/IDR variant. TradingView compiles Pine."""
import math
from pathlib import Path
import re
import unittest

SOURCE = (Path(__file__).parent.parent / 'anthony_strat_fixed.pine').read_text(encoding="utf8")


class ExitChecks(unittest.TestCase):
    def test_brackets_are_owned_once_per_direction(self):
        pairs = re.findall(r'strategy.exit\("([^"]+)", from_entry="([^"]+)", loss=(\w+), profit=(\w+)\)', SOURCE)
        self.assertEqual(len(pairs), SOURCE.count('strategy.exit('))
        for side in ('Long', 'Short'):
            self.assertEqual([(exit_id, loss, profit) for exit_id, owner, loss, profit in pairs if owner == side],
                             [(side + 'Exit', v, 'profit_ticks') for v in ('entry_risk', 'active_risk')])

    def test_variable_tick_sizes_and_gap_fills(self):
        self.assertIn('math.ceil(distance / syminfo.mintick)', SOURCE)
        self.assertIn('math.min(entry_risk, hard_stop_ticks)', SOURCE)
        for tick in (.01, .25, 1):
            for signal, reference in [(500, 499), (500, 480), (500, 500)]:
                distance = max(1, min(100, math.ceil((signal - reference) / tick)))
                for side in (-1, 1):
                    fill = signal + side * 2
                    stop = fill - side * distance * tick
                    tighter = fill - side * min(distance, 40) * tick
                    self.assertGreaterEqual(side * (tighter - stop), -1e-8)
                    self.assertLessEqual(abs(fill - stop), 100 * tick + 1e-8)

    def test_clear_range_before_new_day(self):
        reset = SOURCE.split('if changed_day', 1)[1].split('if dr_time', 1)[0]
        for key in ('final_dr_high', 'final_dr_low', 'dr_high', 'dr_low'):
            self.assertIn(key + ' := na', reset)
        self.assertIn('year(time, tz) * 10000', SOURCE)
        self.assertNotIn('dayofweek(', SOURCE)

    def test_no_new_order_on_exit_or_locked_session(self):
        self.assertLess(SOURCE.index('strategy.closedtrades.profit'), SOURCE.index('bool ready'))
        self.assertIn('not at_close and not session_locked', SOURCE)
        self.assertIn('strategy.opentrades.entry_bar_index(0)', SOURCE)
        self.assertIn('immediately=true', SOURCE)
