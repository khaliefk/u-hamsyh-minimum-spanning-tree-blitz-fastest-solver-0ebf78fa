# Minimum Spanning Tree Blitz solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/khaliefk/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/khaliefk/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty "Minimum Spanning Tree Blitz: Fastest Solver Wins". Python 3.13, standard library only. Reads the single case in `/input/<id>.in`, writes one line to `/output/<id>.out`: the total weight of a minimum spanning tree, or -1 when the graph is not connected. Weights run to 2^62 - 1 and the total can pass 2^63, so every sum stays in exact Python integers.

## How it works

The header line settles two cases before any full parse. One vertex answers 0. Fewer edges than n - 1 answers -1, since no spanning tree can exist.

Parsing splits by size. At 300000 bytes and up, spaces and newlines in the input bytes translate to commas and the result goes through `json.loads`, whose C scanner reads integers about twice as fast as `map(int, data.split())` on the large cases. Below that size the split-and-map route wins because it skips the json import.

The solver is Kruskal's algorithm in three shapes, picked by the largest weight and the graph's proportions. The shapes came out of timed comparisons on graphs built the way the hidden tests are built: a tree laid down first, every extra edge at least as heavy as the tree path it closes.

When the largest weight stays at or below 8192 and the edge count stays within 16 per vertex, edges drop into counting buckets by weight and the scan walks the buckets in order. No sort runs at all. Repeated small weights, the case a sort handles worst, take this path.

Dense graphs (at least 8 edges per vertex) and graphs under 30000 vertices sort edge indices by weight through `sorted(range(m), key=ws.__getitem__)`. Key extraction and comparison stay in C over the original weight integers, and the scan reads endpoints from flat slices.

The remaining graphs, large and sparse, pack each edge into one integer, `(w << 2s) | (u << s) | v` with s the bit width of a vertex number. One C sort of that list orders the edges, and the scan unpacks endpoints with shifts. Packing pays when the scan runs long, which sparse graphs with 50000 vertices force.

All three scans share one union-find. A quick reject compares the two parent pointers first: equal parents mean one component, and most late edges die on that single comparison. Survivors run path halving from the parent, union attaches the smaller tree under the larger, and the scan stops the moment the tree holds n - 1 edges. Self-loops drop out while buckets or packed edges build, and the index sort rejects them through the same parent comparison. A scan that ends short of n - 1 edges writes -1.

## Run

```
python3 main.py
```

The program takes no arguments; it finds the one file in `/input` and writes the matching file in `/output`. Two optional arguments, an input path and an output path, run a single named case instead, which is how the local tests drive it.

## License

MIT, see [LICENSE](LICENSE).
