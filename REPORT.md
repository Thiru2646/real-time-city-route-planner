# Real-Time City Route Planner Using Big Data

**Author:** Thirupathi Reddy  
**Programme:** MSc Computer Science, University of East London  
**Context:** Placement-year project

> Important: review and personalise this report before submission. Make sure
> every statement matches what you can explain and demonstrate, and follow
> your university's academic-integrity and AI-use rules.

## Abstract

Urban travellers need routes that respond to changing traffic, not only the
shortest distance on a static map. This project presents a Real-Time City
Route Planner that models London as a weighted graph, simulates streaming
traffic events, updates congestion for each road segment, and recalculates
the fastest route using Dijkstra's algorithm. The interactive website lets a
user select start and destination locations, view live congestion, and see
the recommended route, ETA, and distance. A Python implementation provides
the route engine and a local streaming demonstration, while an Apache Spark
Structured Streaming design shows how the same idea scales to production Big
Data processing with Kafka. The demo uses simulated data so it can run without
API keys; the architecture is designed so real GPS, sensor, or TfL API feeds
can replace the simulator.

**Keywords:** Big Data, streaming analytics, route planning, Dijkstra,
Apache Spark, Kafka, congestion, smart transport.

## 1. Introduction

### 1.1 Problem

Static route planners can recommend a road that is short in distance but slow
because of congestion, incidents, or peak-hour demand. City transport systems
generate large volumes of fast-moving data from vehicles, sensors, cameras,
and public-transport feeds. The challenge is to process that data quickly
enough to support a useful route decision.

### 1.2 Aim

To design and implement a real-time city route planner that uses streaming
traffic data and graph optimisation to recommend the fastest route between
two locations.

### 1.3 Objectives

1. Model a city road network as a weighted graph.
2. Simulate real-time traffic events for road segments.
3. Aggregate congestion and update edge travel times.
4. Implement Dijkstra's algorithm for fastest-route selection.
5. Build an interactive website showing the network, congestion, route, ETA,
   and distance.
6. Design a scalable Big Data pipeline using Kafka and Spark Structured
   Streaming.
7. Test the route engine with unit tests.

## 2. Background

### 2.1 Big Data in transport

Transport data has high volume, velocity, and variety. Vehicles and sensors
can produce location and speed events continuously. Processing must therefore
move from batch-only analysis toward stream processing, where each event or
small time window is processed as it arrives.

### 2.2 Graph model

A road network is naturally represented as a graph. Locations and junctions
are nodes. Road segments are edges. In a static shortest-path problem, edge
weight might be distance. In this project, edge weight is estimated travel
time, which changes with congestion. This makes the fastest route dynamic:
the best route at 08:00 may not be the best route at 11:00.

### 2.3 Dijkstra's algorithm

Dijkstra's algorithm finds the lowest-cost path from a start node to other
nodes in a graph with non-negative edge weights. Travel times are always
positive, so Dijkstra is suitable. A priority queue repeatedly selects the
unvisited place with the smallest known travel time and relaxes its outgoing
edges. For a much larger network, A* search could use a geographic heuristic
to explore fewer nodes.

### 2.4 Stream processing

Apache Kafka is commonly used to ingest and buffer event streams. Apache
Spark Structured Streaming processes those events using DataFrame operations,
event-time windows, and watermarks for late data. In this project, Spark
would aggregate average congestion and speed by road segment over a sliding
window, then publish the result for route calculation.

## 3. System design

### 3.1 Architecture

```text
GPS / road sensors / TfL API
            |
            v
Kafka topic: traffic-events
            |
            v
Spark Structured Streaming
            |
            v
Congestion aggregation by road segment
            |
            v
Route engine (Dijkstra)
            |
            v
Interactive website dashboard
```

For the submitted demo, a simulator generates JSON events with the same
fields a real feed would provide: timestamp, segment, congestion, estimated
speed, and vehicle count.

### 3.2 Data model

Each traffic event contains:

| Field | Meaning |
|---|---|
| `timestamp` | When the event was produced |
| `segment` | Road segment, for example `London Bridge - Waterloo` |
| `congestion` | Value from 0 to 1 |
| `estimated_speed_kmh` | Estimated current speed |
| `vehicle_count` | Observed or simulated vehicle volume |

### 3.3 Travel-time calculation

```text
effective speed = free-flow speed × (1 - congestion × 0.68)
travel time = distance ÷ effective speed
```

A minimum effective speed prevents unrealistic zero or negative values.
Congestion therefore increases edge weight and may cause Dijkstra's algorithm
to select an alternative route.

### 3.4 Website design

The website is a single `index.html` file so it can be hosted on GitHub
Pages. It provides:

- start and destination selectors;
- traffic-level control;
- live simulated traffic updates;
- colour-coded congestion on a stylised London network;
- highlighted fastest route;
- ETA, distance, and average congestion;
- a streaming-event log.

## 4. Implementation

### 4.1 Route engine

`src/route_engine.py` defines road edges, congestion updates, effective
speed, travel time, and the `RoutePlanner.fastest_route()` method. It uses a
heap-based priority queue for Dijkstra's algorithm.

### 4.2 Traffic stream simulator

`src/traffic_stream.py` generates JSON traffic events, aggregates congestion
by segment, updates the planner, and prints the recalculated route. This
demonstrates the streaming pattern locally without external services.

### 4.3 Spark pipeline

`src/spark_pipeline.py` defines the production-scale design. It reads JSON
events from Kafka, applies a schema, uses a watermark, groups by segment and
sliding time window, and calculates average congestion and speed.

### 4.4 Website

`index.html` implements the same graph and Dijkstra logic in JavaScript for
interactive demonstration. Traffic events update congestion and trigger route
recalculation.

## 5. Testing

Unit tests in `tests/test_route_engine.py` check that:

1. a route starts and ends at the requested places;
2. ETA and distance are positive;
3. start equal to destination returns a zero journey;
4. increased congestion increases travel time;
5. unknown places are rejected.

Run:

```bash
python3 -m unittest discover -s tests -v
```

Manual website testing should include changing start/destination, swapping
the journey, moving the traffic slider, pausing live traffic, and confirming
that the highlighted route and ETA update.

## 6. Results and discussion

The system demonstrates the complete loop from traffic event to route
decision. As congestion rises on a segment, its travel-time weight rises and
the planner can prefer another path. This is the key difference from a static
distance-only planner.

The project also separates concerns clearly:

- ingestion is represented by the traffic producer;
- stream processing aggregates congestion;
- the route engine performs optimisation;
- the website presents the result.

That separation makes the design easier to scale and explain. The main
limitation is data realism: the demo network and traffic are simulated and
simplified. Real deployment would need a complete road graph, map matching,
real traffic feeds, incident data, validation, privacy controls for location
data, and load testing.

## 7. Limitations

- Simulated traffic, not live TfL/GPS data.
- Small stylised London network rather than every street.
- No turn restrictions, traffic lights, road closures, or vehicle type rules.
- Congestion-to-speed formula is a teaching model, not calibrated from data.
- Spark/Kafka code is a production design and needs infrastructure to run.
- Location data in a real system would require privacy and security controls.

## 8. Conclusion

This project shows how Big Data streaming and graph algorithms can work
together for smart-city transport. Traffic events update congestion, edge
weights change, and Dijkstra's algorithm recalculates the fastest route. The
website makes the process visible, the Python code provides a testable route
engine, and the Spark design shows the path to production scale.

## 9. Future work

- Integrate TfL Unified API or another real traffic feed.
- Deploy Kafka and Spark with Docker.
- Store historical data in a lakehouse for congestion prediction.
- Add machine-learning ETA prediction.
- Compare Dijkstra and A* on a larger OpenStreetMap network.
- Add incidents, weather, accessibility, and public-transport options.

## References to review and cite properly

- Apache Spark Structured Streaming documentation.
- Apache Kafka documentation.
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs.
- Transport for London Unified API documentation.
- OpenStreetMap documentation.

Add full references in your university's required style and only cite sources
you have actually read.
