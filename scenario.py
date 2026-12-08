from collections import Counter
import os
from pathlib import Path
import subprocess

WIDTH, HEIGHT = 10, 8
FIXTURES = {
    "trunk": [(31, 38)] * 7 + [(21, 28)] * 2,
    "cross": [(31, 38)] * 4 + [(4, 74)] * 4 + [(25, 28), (35, 45)],
}


def route(nets, capacity, penalty):
    binary = Path(__file__).resolve().parent / "build" / ("router.exe" if os.name == "nt" else "router")
    payload = f"{capacity} {penalty} {len(nets)}\n"
    payload += "".join(f"{start} {end}\n" for start, end in nets)
    try:
        result = subprocess.run([binary], input=payload, text=True, check=True, timeout=5, capture_output=True)
    except subprocess.SubprocessError as error:
        raise RuntimeError("Routing failed") from error
    paths = []
    for line, (source, target) in zip(result.stdout.splitlines(), nets, strict=True):
        count, *path = map(int, line.split())
        if count < 2 or count != len(path) or path[0] != source or path[-1] != target:
            raise RuntimeError("Invalid routing output")
        paths.append(path)
    return paths


def inspect(paths, capacity):
    loads = Counter(tuple(sorted(pair)) for path in paths for pair in zip(path, path[1:]))
    overflow = {edge: max(0, load - capacity) for edge, load in loads.items()}
    return loads, overflow


def run(inputs):
    name = inputs.get("scenario")
    if name not in FIXTURES:
        raise ValueError("Choose a bundled interconnect layout.")
    capacity, penalty = int(inputs.get("capacity", "1")), int(inputs.get("penalty", "12"))
    if not (1 <= capacity <= 4 and 1 <= penalty <= 25):
        raise ValueError("Capacity must be 1–4 and penalty 1–25.")
    nets = FIXTURES[name]
    baseline, candidate = route(nets, capacity, 0), route(nets, capacity, penalty)
    old_load, old_over = inspect(baseline, capacity)
    new_load, new_over = inspect(candidate, capacity)
    cells = [0] * (WIDTH * HEIGHT)
    for (first, second), amount in new_load.items():
        cells[first] = max(cells[first], amount)
        cells[second] = max(cells[second], amount)
    points = []
    for index, value in enumerate(cells):
        label = f"Tile {index % WIDTH}, {index // WIDTH}"
        points.append({"label":label, "value":value, "detail":f"{label} · peak incident load {value}/{capacity}"})
    return {
        "summary":"Compare the same net order with an X-first route and a congestion-weighted route.",
        "metrics":[["Baseline overflow",sum(old_over.values())],["Weighted overflow",sum(new_over.values())],
                   ["Baseline wire steps",sum(old_load.values())],["Weighted wire steps",sum(new_load.values())]],
        "chart":{"title":"Peak incident edge load by tile", "columns":WIDTH, "points":points},
        "table":{"title":"Per-net route comparison", "columns":["Net","From tile","To tile","X-first steps","Weighted steps"],
                 "rows":[[f"N{index+1}",src,dst,len(baseline[index])-1,len(candidate[index])-1] for index,(src,dst) in enumerate(nets)]},
    }
