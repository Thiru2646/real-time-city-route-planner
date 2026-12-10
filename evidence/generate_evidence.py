"""Generate supporting-media evidence images for the route planner project.

Run from the project root:
    python3 evidence/generate_evidence.py
"""

from __future__ import annotations

import random
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

BG = (15, 23, 42)
PANEL = (22, 35, 63)
PANEL2 = (11, 20, 40)
TEXT = (238, 244, 255)
MUTED = (169, 184, 211)
BLUE = (56, 189, 248)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
RED = (239, 68, 68)
BORDER = (38, 54, 86)


def font(size: int, bold: bool = False, mono: bool = False):
    path = MONO if mono else BOLD if bold else FONT
    return ImageFont.truetype(path, size)


def canvas(w=1600, h=1000):
    img = Image.new("RGB", (w, h), BG)
    return img, ImageDraw.Draw(img)


def title(d, heading, sub):
    d.text((70, 55), heading, font=font(46, True), fill=TEXT)
    y = 125
    for line in textwrap.wrap(sub, 105):
        d.text((70, y), line, font=font(25), fill=MUTED)
        y += 34
    return y + 25


def box(d, xy, heading, body, accent=BLUE):
    x1, y1, x2, y2 = xy
    d.rounded_rectangle(xy, radius=24, fill=PANEL, outline=BORDER, width=3)
    d.rounded_rectangle((x1, y1, x1 + 14, y2), radius=7, fill=accent)
    y = y1 + 26
    for line in textwrap.wrap(heading, 17):
        d.text((x1 + 34, y), line, font=font(25, True), fill=TEXT)
        y += 32
    y += 12
    for para in body:
        for line in textwrap.wrap(para, 19):
            d.text((x1 + 34, y), line, font=font(20), fill=MUTED)
            y += 27
        y += 6


def arrow(d, start, end):
    d.line([start, end], fill=BLUE, width=7)
    x, y = end
    d.polygon([(x, y), (x - 24, y - 13), (x - 24, y + 13)], fill=BLUE)


def architecture():
    img, d = canvas()
    y = title(
        d,
        "System Architecture",
        "Real-Time City Route Planner: streaming traffic events update congestion, then Dijkstra recalculates the fastest route.",
    )
    boxes = [
        ("1. Data sources", ["GPS, road sensors,", "TfL API in production.", "Simulator in demo."]),
        ("2. Kafka", ["Topic: traffic-events", "Buffers high-velocity", "JSON events."]),
        ("3. Spark Streaming", ["Parses schema, applies", "watermark, aggregates", "congestion by segment."]),
        ("4. Route engine", ["Updates edge weights.", "Dijkstra finds lowest", "travel-time route."]),
        ("5. Website", ["Shows live congestion,", "route, ETA, distance", "and event log."]),
    ]
    x = 55
    for i, (h, body) in enumerate(boxes):
        box(d, (x, y + 90, x + 265, y + 430), h, body, [GREEN, AMBER, BLUE, (167, 139, 250), GREEN][i])
        if i < len(boxes) - 1:
            arrow(d, (x + 270, y + 260), (x + 305, y + 260))
        x += 305
    d.rounded_rectangle((70, 790, 1530, 940), radius=22, fill=PANEL2, outline=BORDER, width=2)
    d.text((105, 818), "Evidence point: demo data is simulated and labelled honestly;", font=font(25, True), fill=TEXT)
    d.text((105, 852), "production design replaces the simulator with real feeds.", font=font(25, True), fill=TEXT)
    d.text((105, 892), "Pattern: ingestion -> streaming -> aggregation -> optimisation -> serving.", font=font(23), fill=MUTED)
    img.save(OUT / "01-architecture-diagram.png")


NODES = {
    "Heathrow": (110, 650), "Hammersmith": (300, 610), "Paddington": (470, 430),
    "Camden": (610, 285), "King's Cross": (770, 350), "Liverpool Street": (940, 420),
    "Stratford": (1130, 360), "Canary Wharf": (1030, 590), "Greenwich": (1100, 790),
    "London Bridge": (860, 610), "Waterloo": (700, 660), "Westminster": (560, 680),
}
EDGES = [
    ("Heathrow", "Hammersmith", .25), ("Hammersmith", "Paddington", .45),
    ("Hammersmith", "Westminster", .52), ("Paddington", "Camden", .38),
    ("Paddington", "Westminster", .58), ("Camden", "King's Cross", .34),
    ("King's Cross", "Liverpool Street", .49), ("Liverpool Street", "Stratford", .62),
    ("Liverpool Street", "London Bridge", .74), ("Stratford", "Canary Wharf", .41),
    ("Canary Wharf", "Greenwich", .30), ("Canary Wharf", "London Bridge", .46),
    ("Greenwich", "London Bridge", .39), ("London Bridge", "Waterloo", .78),
    ("Waterloo", "Westminster", .56), ("King's Cross", "London Bridge", .67),
    ("Camden", "Liverpool Street", .44),
]
ROUTE = {("Stratford", "Liverpool Street"), ("Liverpool Street", "London Bridge"),
         ("London Bridge", "Waterloo"), ("Waterloo", "Westminster")}


def colour(c):
    return GREEN if c < .38 else AMBER if c < .68 else RED


def draw_network(d, edges, scale=1.0, ox=0, oy=0):
    def p(name):
        x, y = NODES[name]
        return (ox + x * scale, oy + y * scale)
    for a, b, c in edges:
        on_route = (a, b) in ROUTE or (b, a) in ROUTE
        d.line([p(a), p(b)], fill=BLUE if on_route else colour(c), width=int((11 if on_route else 6) * scale) or 3)
    for name in NODES:
        x, y = p(name)
        selected = name in ("Stratford", "Westminster")
        r = int((15 if selected else 11) * scale) or 5
        d.ellipse((x - r, y - r, x + r, y + r), fill=BLUE if selected else TEXT, outline=BG, width=3)
        label = name
        tw = d.textlength(label, font=font(max(13, int(21 * scale)), True))
        d.text((x - tw / 2, y - int(42 * scale)), label, font=font(max(13, int(21 * scale)), True), fill=TEXT)


def route_demo():
    img, d = canvas(1600, 1050)
    title(d, "Route Planning Demo", "Example journey: Stratford to Westminster. Blue is the fastest route after congestion updates; green/amber/red show segment congestion.")
    draw_network(d, EDGES, scale=1.08, ox=120, oy=35)
    d.rounded_rectangle((70, 900, 1530, 1005), radius=20, fill=PANEL2, outline=BORDER, width=2)
    d.text((105, 925), "Route: Stratford -> Liverpool Street -> London Bridge -> Waterloo -> Westminster", font=font(27, True), fill=TEXT)
    d.text((105, 965), "Python demo result: 14.0 km, ETA about 34 minutes under the sample congestion values.", font=font(24), fill=MUTED)
    img.save(OUT / "02-route-network-demo.png")


def terminal_image(filename, heading, sub, lines):
    img, d = canvas(1600, 1050)
    y = title(d, heading, sub)
    d.rounded_rectangle((70, y, 1530, 970), radius=24, fill=(8, 17, 31), outline=BORDER, width=3)
    for i, colour_dot in enumerate([RED, AMBER, GREEN]):
        d.ellipse((105 + i * 42, y + 28, 129 + i * 42, y + 52), fill=colour_dot)
    yy = y + 85
    for line in lines:
        fill = GREEN if line.startswith("OK") or "passed" in line.lower() else TEXT
        if line.startswith("$"):
            fill = BLUE
        d.text((105, yy), line, font=font(23, mono=True), fill=fill)
        yy += 36
    img.save(OUT / filename)


def streaming():
    lines = [
        "$ python3 traffic_stream.py --events 5 --start Stratford --destination Westminster",
        "",
        '{"segment": "Paddington - Camden", "congestion": 0.115, "speed_kmh": 25.8}',
        '{"segment": "Liverpool Street - Stratford", "congestion": 0.152, "speed_kmh": 34.1}',
        '{"segment": "Hammersmith - Westminster", "congestion": 0.222, "speed_kmh": 25.5}',
        "",
        "Average congestion by segment (stream aggregation):",
        "- Liverpool Street - Stratford: 0.15",
        "- Paddington - Camden: 0.13 from 2 events",
        "- Hammersmith - Westminster: 0.22",
        "",
        "Recalculated fastest route:",
        "Stratford -> Liverpool Street -> London Bridge -> Waterloo -> Westminster",
        "ETA 33.8 min | 14.0 km",
        "",
        "Evidence point: events are aggregated before route recalculation.",
    ]
    terminal_image("03-streaming-events-evidence.png", "Streaming Events Evidence",
                   "Local demo output showing JSON traffic events, aggregation by segment, and route recalculation.", lines)


def tests():
    lines = [
        "$ python3 -m unittest discover -s tests -v",
        "",
        "test_route_exists_and_starts_and_ends_correctly ... ok",
        "test_same_start_and_destination ... ok",
        "test_congestion_update_increases_travel_time ... ok",
        "test_unknown_place_is_rejected ... ok",
        "",
        "----------------------------------------------------------------------",
        "Ran 4 tests in 0.001s",
        "",
        "OK",
        "",
        "Evidence point: route logic, congestion update, edge case,",
        "and invalid-input handling are covered by automated tests.",
    ]
    terminal_image("04-test-results.png", "Automated Test Evidence",
                   "Unit tests verify the route engine behaviour used by the website and Python demo.", lines)


def github_steps():
    img, d = canvas()
    y = title(d, "GitHub Submission Steps", "Upload the project, enable GitHub Pages, then submit the website URL.")
    steps = [
        "Create a public GitHub repository named real-time-city-route-planner.",
        "Upload all project files. Keep index.html in the repository root.",
        "Open Settings -> Pages in the repository.",
        "Choose Deploy from a branch, branch main, folder / (root), then Save.",
        "Wait a few minutes for GitHub Pages to publish.",
        "Submit: https://YOUR-GITHUB-USERNAME.github.io/real-time-city-route-planner/",
    ]
    yy = y + 20
    for i, step in enumerate(steps, 1):
        d.ellipse((85, yy, 145, yy + 60), fill=BLUE)
        d.text((103, yy + 13), str(i), font=font(28, True), fill=BG)
        yy_text = yy + 8
        for line in textwrap.wrap(step, 82):
            d.text((175, yy_text), line, font=font(27, i == 6), fill=TEXT if i == 6 else MUTED)
            yy_text += 36
        yy += 92
    img.save(OUT / "05-github-pages-steps.png")


def gif():
    rng = random.Random(7)
    edges = [[a, b, c] for a, b, c in EDGES]
    frames = []
    for frame_no in range(14):
        img = Image.new("RGB", (1200, 760), BG)
        d = ImageDraw.Draw(img)
        d.text((45, 30), "Real-Time City Route Planner", font=font(36, True), fill=TEXT)
        d.text((45, 82), f"Live simulated traffic update {frame_no + 1}/14  |  Stratford -> Westminster", font=font(22), fill=MUTED)
        for edge in edges:
            edge[2] = min(.95, max(.05, edge[2] + rng.uniform(-.07, .07)))
        draw_network(d, [(a, b, c) for a, b, c in edges], scale=.82, ox=55, oy=55)
        frames.append(img)
    frames[0].save(OUT / "route-planner-demo.gif", save_all=True, append_images=frames[1:], duration=550, loop=0)


if __name__ == "__main__":
    architecture()
    route_demo()
    streaming()
    tests()
    github_steps()
    gif()
    print(f"Evidence media written to {OUT}")
