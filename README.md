# DieRoute

DieRoute makes a global-routing tradeoff visible on a small synthetic die. An X-first baseline and a C++17 congestion-weighted Dijkstra pass route the same ordered list of two-pin nets. A Python adapter converts route paths into a tile heatmap, overflow totals, and a CSV export.

## Run

~~~sh
mkdir -p build
g++ -std=c++17 -O2 -Wall -Wextra -pedantic router.cpp -o build/router
python -m unittest discover -v
python app.py
~~~

On Windows PowerShell, create the build directory with New-Item -ItemType Directory -Force build and set the compiler output to build/router.exe. Open http://127.0.0.1:8092. The shared-channel sample at two tracks per edge has 35 units of baseline overflow. Raise the weighted penalty and inspect the extra wire steps as the router uses alternative edges.

## Model

An undirected edge is one track segment. Overflow sums the demand above capacity on every edge. The candidate's edge cost is one plus penalty times incremental congestion weight, computed from current demand. The final route order is deterministic. The map presents the maximum incident edge demand, while totals count each edge once.

The router uses a single layer and routes each listed net once. It omits vias, obstacles, rip-up and reroute, detailed design rules, and timing constraints. See [OpenROAD global routing](https://openroad.readthedocs.io/en/latest/main/src/grt/README.html) for the industrial workflow.
