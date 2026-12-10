# Supporting Media Evidence Index

**Project:** Real-Time City Route Planner — Big Data Project  
**Author:** Thirupathi Reddy

Use these files as supporting media/evidence with the placement submission.
Review each item and add your own screenshots from GitHub/your browser after
uploading, because those show your own repository and published URL.

| File | What it evidences | Suggested caption |
|---|---|---|
| `01-architecture-diagram.png` | End-to-end Big Data architecture: sources, Kafka, Spark Streaming, route engine, website | Figure 1. System architecture for streaming congestion updates and route recalculation. |
| `02-route-network-demo.png` | London graph network, congestion colours, highlighted fastest route | Figure 2. Example Stratford to Westminster route after congestion updates. |
| `03-streaming-events-evidence.png` | JSON traffic events, aggregation by segment, recalculated route | Figure 3. Simulated streaming events aggregated before route recalculation. |
| `04-test-results.png` | Automated unit tests passing | Figure 4. Unit-test evidence for route logic and congestion handling. |
| `05-github-pages-steps.png` | GitHub upload and Pages publishing checklist | Figure 5. Steps used to publish the website through GitHub Pages. |
| `route-planner-demo.gif` | Animated congestion changes over time | Animation showing simulated live traffic updates on the city network. |
| `test-output.txt` | Raw test command output | Supporting test log. |
| `generate_evidence.py` | Reproducible script used to generate the evidence images | Evidence-generation script. |

## Evidence you should add yourself after GitHub upload

1. Screenshot of your GitHub repository home page showing files.
2. Screenshot of the published GitHub Pages website in your browser.
3. Screenshot of Settings -> Pages showing the live URL.
4. Optional short screen recording: change start/destination, move the
   traffic slider, pause/resume live traffic, and show ETA changing.

## Honesty note for the report

The demo traffic is simulated and the London network is stylised. State this
clearly. The production design explains how real GPS, sensor, or TfL API
data would replace the simulator through Kafka and Spark Structured
Streaming.
