import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from route_engine import RoutePlanner


class RoutePlannerTests(unittest.TestCase):
    def test_route_exists_and_starts_and_ends_correctly(self):
        result = RoutePlanner().fastest_route("Stratford", "Westminster")
        self.assertEqual(result["route"][0], "Stratford")
        self.assertEqual(result["route"][-1], "Westminster")
        self.assertGreater(result["eta_minutes"], 0)
        self.assertGreater(result["distance_km"], 0)

    def test_same_start_and_destination(self):
        result = RoutePlanner().fastest_route("Camden", "Camden")
        self.assertEqual(result["route"], ["Camden"])
        self.assertEqual(result["eta_minutes"], 0.0)

    def test_congestion_update_increases_travel_time(self):
        planner = RoutePlanner()
        edge = planner.edges[0]
        before = edge.travel_minutes
        self.assertTrue(planner.update_congestion(edge.segment, 0.95))
        self.assertGreater(edge.travel_minutes, before)

    def test_unknown_place_is_rejected(self):
        with self.assertRaises(ValueError):
            RoutePlanner().fastest_route("Stratford", "Moon")


if __name__ == "__main__":
    unittest.main()
