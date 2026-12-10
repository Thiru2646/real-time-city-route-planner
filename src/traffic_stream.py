"""Simulated real-time traffic stream.

Production version:
    GPS / road sensors / TfL API -> Kafka -> Spark Structured Streaming

Demo version:
    This script generates the same kind of JSON events locally, aggregates
    congestion by road segment, updates the route planner, and prints the
    recalculated fastest route. That keeps the project runnable without
    API keys while showing the streaming pattern clearly.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from datetime import datetime, timezone

from route_engine import RoutePlanner


def generate_event(planner: RoutePlanner, rng: random.Random) -> dict:
    edge = rng.choice(planner.edges)
    # Random walk: congestion changes gradually, like real traffic.
    edge.congestion = min(
        0.97, max(0.03, edge.congestion + rng.uniform(-0.09, 0.10))
    )
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "segment": edge.segment,
        "congestion": round(edge.congestion, 3),
        "estimated_speed_kmh": round(edge.effective_speed_kmh, 1),
        "vehicle_count": rng.randint(20, 420),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate streaming traffic events")
    parser.add_argument("--events", type=int, default=20)
    parser.add_argument("--start", default="Stratford")
    parser.add_argument("--destination", default="Westminster")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    planner = RoutePlanner()
    totals: dict[str, list[float]] = defaultdict(list)

    for _ in range(args.events):
        event = generate_event(planner, rng)
        totals[event["segment"]].append(event["congestion"])
        print(json.dumps(event))

    print("\nAverage congestion by segment (stream aggregation):")
    for segment, values in sorted(totals.items()):
        print(f"- {segment}: {sum(values) / len(values):.2f} from {len(values)} events")

    result = planner.fastest_route(args.start, args.destination)
    print("\nRecalculated fastest route:")
    print(" -> ".join(result["route"]))
    print(f"ETA {result['eta_minutes']} min | {result['distance_km']} km")


if __name__ == "__main__":
    main()
