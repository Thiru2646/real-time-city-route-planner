"""Route engine for the Real-Time City Route Planner.

The city is modelled as a weighted graph:
- nodes are places / junctions
- edges are road segments
- edge weight is estimated travel time, which changes with congestion

Dijkstra's algorithm finds the route with the lowest total travel time.
This module uses only the Python standard library so it runs anywhere.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass


@dataclass
class Edge:
    start: str
    end: str
    distance_km: float
    free_flow_speed_kmh: float
    congestion: float = 0.2  # 0 = free flow, 1 = standstill

    @property
    def segment(self) -> str:
        return f"{self.start} - {self.end}"

    @property
    def effective_speed_kmh(self) -> float:
        """Speed falls as congestion rises, with a sensible minimum."""
        congestion = min(0.97, max(0.0, self.congestion))
        return max(6.0, self.free_flow_speed_kmh * (1 - congestion * 0.68))

    @property
    def travel_minutes(self) -> float:
        return self.distance_km / self.effective_speed_kmh * 60


# Stylised London network used by the demo. Distances/speeds are approximate
# teaching values, not live navigation data.
EDGES = [
    Edge("Heathrow", "Hammersmith", 13.5, 55),
    Edge("Hammersmith", "Paddington", 5.8, 32),
    Edge("Hammersmith", "Westminster", 7.4, 30),
    Edge("Paddington", "Camden", 4.6, 28),
    Edge("Paddington", "Westminster", 3.9, 26),
    Edge("Camden", "King's Cross", 3.4, 27),
    Edge("King's Cross", "Liverpool Street", 3.8, 28),
    Edge("Liverpool Street", "Stratford", 6.2, 38),
    Edge("Liverpool Street", "London Bridge", 2.7, 24),
    Edge("Stratford", "Canary Wharf", 5.4, 36),
    Edge("Canary Wharf", "Greenwich", 4.8, 32),
    Edge("Canary Wharf", "London Bridge", 6.4, 34),
    Edge("Greenwich", "London Bridge", 8.1, 36),
    Edge("London Bridge", "Waterloo", 2.9, 24),
    Edge("Waterloo", "Westminster", 2.2, 23),
    Edge("King's Cross", "London Bridge", 4.9, 27),
    Edge("Camden", "Liverpool Street", 6.0, 29),
]


class RoutePlanner:
    def __init__(self, edges: list[Edge] | None = None):
        # Copy edges so congestion updates do not mutate the module defaults.
        source = edges or EDGES
        self.edges = [
            Edge(e.start, e.end, e.distance_km, e.free_flow_speed_kmh, e.congestion)
            for e in source
        ]
        self.places = sorted({e.start for e in self.edges} | {e.end for e in self.edges})

    def update_congestion(self, segment: str, congestion: float) -> bool:
        """Apply one streamed congestion update. Returns True if matched."""
        for edge in self.edges:
            if segment in (edge.segment, f"{edge.end} - {edge.start}"):
                edge.congestion = min(0.97, max(0.0, float(congestion)))
                return True
        return False

    def fastest_route(self, start: str, destination: str) -> dict:
        if start not in self.places or destination not in self.places:
            raise ValueError(f"Unknown place. Choose from: {', '.join(self.places)}")
        if start == destination:
            return {
                "route": [start],
                "distance_km": 0.0,
                "eta_minutes": 0.0,
                "average_congestion": 0.0,
            }

        adjacency: dict[str, list[tuple[str, Edge]]] = {p: [] for p in self.places}
        for edge in self.edges:
            adjacency[edge.start].append((edge.end, edge))
            adjacency[edge.end].append((edge.start, edge))

        best_time = {place: float("inf") for place in self.places}
        previous: dict[str, tuple[str, Edge]] = {}
        best_time[start] = 0.0
        queue: list[tuple[float, str]] = [(0.0, start)]
        visited: set[str] = set()

        while queue:
            current_time, place = heapq.heappop(queue)
            if place in visited:
                continue
            visited.add(place)
            if place == destination:
                break
            for neighbour, edge in adjacency[place]:
                candidate = current_time + edge.travel_minutes
                if candidate < best_time[neighbour]:
                    best_time[neighbour] = candidate
                    previous[neighbour] = (place, edge)
                    heapq.heappush(queue, (candidate, neighbour))

        if best_time[destination] == float("inf"):
            raise ValueError(f"No route from {start} to {destination}")

        route = [destination]
        used_edges: list[Edge] = []
        cursor = destination
        while cursor != start:
            prior, edge = previous[cursor]
            used_edges.append(edge)
            route.append(prior)
            cursor = prior
        route.reverse()
        used_edges.reverse()

        return {
            "route": route,
            "distance_km": round(sum(e.distance_km for e in used_edges), 2),
            "eta_minutes": round(best_time[destination], 1),
            "average_congestion": round(
                sum(e.congestion for e in used_edges) / len(used_edges), 3
            ),
            "segments": [e.segment for e in used_edges],
        }


if __name__ == "__main__":
    planner = RoutePlanner()
    result = planner.fastest_route("Stratford", "Westminster")
    print("Fastest route:", " -> ".join(result["route"]))
    print(f"Distance: {result['distance_km']} km")
    print(f"ETA: {result['eta_minutes']} minutes")
