"""
Unit tests for J1939 PGN + Source Address (SA) signal matching.

Validates that J1939 signals match by PGN alone by default, and
optionally also require the Source Address to match when
'match_sa': true is set in the signal configuration.
"""

import sys
import traceback
from canbus.signal_matcher import SignalMatcher


class TestRunner:
    """Simple test harness tracking pass/fail counts."""

    def __init__(self):
        self.test_count = 0
        self.passed_count = 0

    def test(self, name, condition, expected=True):
        self.test_count += 1
        if condition == expected:
            self.passed_count += 1
            print(f"  ✓ {name}")
            return True
        else:
            print(f"  ✗ {name} - Expected {expected}, got {condition}")
            return False


def run_tests():
    print("=" * 70)
    print("J1939 PGN + SOURCE ADDRESS (SA) MATCHING TESTS")
    print("=" * 70)

    test = TestRunner()

    # Same PGN (0xF004), different SA (0x01 vs 0x02)
    config_sa_01 = {
        'name': 'Engine 1 RPM',
        'can_id': 0x18F00401,
        'protocol': 'j1939',
        'match_type': 'exact',
        'data': [0x00] * 8,
    }
    config_sa_02 = {
        'name': 'Engine 2 RPM',
        'can_id': 0x18F00402,
        'protocol': 'j1939',
        'match_type': 'exact',
        'data': [0x00] * 8,
    }

    data = [0x00] * 8

    print("\n[TEST 1] Default behaviour: PGN-only matching ignores SA")
    print("-" * 70)
    test.test(
        "SA=0x01 config matches message with SA=0x02 (PGN only)",
        SignalMatcher.match_signal(config_sa_01, 0x18F00402, data),
        True,
    )
    test.test(
        "SA=0x02 config matches message with SA=0x01 (PGN only)",
        SignalMatcher.match_signal(config_sa_02, 0x18F00401, data),
        True,
    )

    print("\n[TEST 2] match_sa=True requires exact SA match")
    print("-" * 70)
    config_sa_01_strict = dict(config_sa_01, match_sa=True)
    config_sa_02_strict = dict(config_sa_02, match_sa=True)

    test.test(
        "SA=0x01 (strict) matches message with SA=0x01",
        SignalMatcher.match_signal(config_sa_01_strict, 0x18F00401, data),
        True,
    )
    test.test(
        "SA=0x01 (strict) does NOT match message with SA=0x02",
        SignalMatcher.match_signal(config_sa_01_strict, 0x18F00402, data),
        False,
    )
    test.test(
        "SA=0x02 (strict) matches message with SA=0x02",
        SignalMatcher.match_signal(config_sa_02_strict, 0x18F00402, data),
        True,
    )
    test.test(
        "SA=0x02 (strict) does NOT match message with SA=0x01",
        SignalMatcher.match_signal(config_sa_02_strict, 0x18F00401, data),
        False,
    )

    print("\n[TEST 3] match_sa=True still rejects mismatched PGN")
    print("-" * 70)
    different_pgn_same_sa = 0x18FEEF01  # PGN 0xFEEF, SA 0x01
    test.test(
        "Different PGN with same SA does not match",
        SignalMatcher.match_signal(config_sa_01_strict, different_pgn_same_sa, data),
        False,
    )

    print("\n[TEST 4] _extract_sa helper")
    print("-" * 70)
    test.test("Extract SA 0x01 from 0x18F00401", SignalMatcher._extract_sa(0x18F00401), 0x01)
    test.test("Extract SA 0x02 from 0x18F00402", SignalMatcher._extract_sa(0x18F00402), 0x02)

    print("\n" + "=" * 70)
    print(f"TESTS COMPLETED: {test.passed_count}/{test.test_count} PASSED")
    print("=" * 70)

    if test.passed_count == test.test_count:
        print("\n✓ All J1939 PGN+SA matching tests passed!")
        return True
    else:
        print(f"\n✗ {test.test_count - test.passed_count} test(s) failed")
        return False


if __name__ == "__main__":
    try:
        success = run_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        traceback.print_exc()
        sys.exit(1)
