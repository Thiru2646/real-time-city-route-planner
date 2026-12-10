# Real-Time City Route Planner — Big Data Project

**Author:** Thirupathi Reddy  
**Programme:** MSc Computer Science, University of East London  
**Project type:** Placement-year Big Data project

## Live website

After GitHub Pages is enabled, the website URL will be:

```text
https://YOUR-GITHUB-USERNAME.github.io/real-time-city-route-planner/
```

Replace `YOUR-GITHUB-USERNAME` with your GitHub username. For example, if your
username is `thirupathi-reddy`, the URL is:

```text
https://thirupathi-reddy.github.io/real-time-city-route-planner/
```

## What the project does

The Real-Time City Route Planner models London as a road network graph and
recalculates the fastest route as traffic congestion changes.

- Places are graph **nodes**.
- Road segments are graph **edges**.
- Each edge has distance, free-flow speed, and live congestion.
- Travel time is recalculated from congestion.
- **Dijkstra's algorithm** selects the route with the lowest total travel time.
- The website simulates streaming traffic events every few seconds.
- The Python demo generates JSON traffic events and aggregates congestion by
  road segment.
- `src/spark_pipeline.py` shows the production Big Data design using
  **Kafka + Apache Spark Structured Streaming**.

> Demo traffic is simulated so the project runs anywhere without API keys.
> It is not live navigation data. In production, the simulated producer would
> be replaced by GPS, road-sensor, or TfL API feeds.

## Architecture

```mermaid
flowchart LR
    A[GPS / sensors / TfL API] --> B[Kafka traffic-events]
    B --> C[Spark Structured Streaming]
    C --> D[Congestion aggregation by segment]
    D --> E[Route engine - Dijkstra]
    E --> F[Website dashboard]
    G[Simulated traffic stream] -. demo mode .-> D
```

### Big Data characteristics

| Characteristic | In this project |
|---|---|
| Volume | Continuous vehicle/sensor events from many road segments |
| Velocity | Events arrive and are processed in near real time |
| Variety | GPS, sensor, incident, weather, and road-network data |
| Veracity | Events need validation, deduplication, and late-data handling |
| Value | Faster routes, lower delay, better transport decisions |

## Project structure

```text
real-time-city-route-planner/
├── index.html                  # Interactive website (GitHub Pages)
├── README.md                   # Project overview and GitHub instructions
├── REPORT.md                   # Start-to-end project report
├── data/
│   └── sample_traffic.csv      # Example traffic events
├── src/
│   ├── route_engine.py         # Graph model + Dijkstra route engine
│   ├── traffic_stream.py       # Local simulated streaming demo
│   └── spark_pipeline.py       # Kafka + Spark production design
├── tests/
│   └── test_route_engine.py    # Unit tests
├── requirements.txt
└── .gitignore
```

## Run the website locally

Open `index.html` in a browser, or run a local server:

```bash
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000
```

## Run the Python demo

```bash
cd src
python3 route_engine.py
python3 traffic_stream.py --events 20 --start Stratford --destination Westminster
```

## Run the tests

```bash
python3 -m unittest discover -s tests -v
```

## Upload to GitHub

### Option A — GitHub website upload

1. Sign in to GitHub.
2. Click **New repository**.
3. Repository name: `real-time-city-route-planner`
4. Choose **Public** if your placement submission needs a public link.
5. Create the repository.
6. Click **uploading an existing file**.
7. Upload all files and folders from this project. Make sure `index.html`
   is in the repository root, not inside another folder.
8. Commit the files.

### Option B — Git commands

```bash
git init
git add .
git commit -m "Add real-time city route planner big data project"
git branch -M main
git remote add origin https://github.com/YOUR-GITHUB-USERNAME/real-time-city-route-planner.git
git push -u origin main
```

## Publish the website with GitHub Pages

1. Open the repository on GitHub.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Branch: `main`
5. Folder: `/ (root)`
6. Click **Save**.
7. Wait a few minutes, then open:

```text
https://YOUR-GITHUB-USERNAME.github.io/real-time-city-route-planner/
```

## How route calculation works

For each road segment:

```text
effective speed = free-flow speed × (1 - congestion × 0.68)
travel time = distance ÷ effective speed
```

Dijkstra's algorithm compares the total travel time of possible routes and
returns the fastest route, distance, ETA, and average congestion. When a new
traffic event changes congestion, the edge weights change and the route is
recalculated.

## Future improvements

- Connect a real traffic API such as TfL Unified API.
- Store historical events in a data lake for trend analysis.
- Add Kafka and Spark deployment with Docker.
- Add incident, weather, and road-closure events.
- Compare Dijkstra with A* search for larger networks.
- Add user accounts, saved journeys, and accessibility preferences.
