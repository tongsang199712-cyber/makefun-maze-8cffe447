# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/tongsang199712-cyber/makefun-maze-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/tongsang199712-cyber/makefun-maze-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun bounty
[u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447):
write the number of moves in a shortest 4-direction path from `S` to `E`
in each maze of a test file, or `-1` when `E` cannot be reached. Entries
that pass every hidden test are ranked by least CPU time.

## How it works

`main.py` reads the single `.in` file from the input directory
(`/input`, or `$MAKEFUN_INPUT_DIR`) and writes one answer line per maze
to the matching `.out` file in the output directory (`/output`, or
`$MAKEFUN_OUTPUT_DIR`). Mazes in the file are separated by one empty
line. For each maze, cheapest test first:

1. **Trivial cases** — `S` next to `E` answers 1; a maze with no walls
   answers the Manhattan distance.
2. **Monotone-path search** — a depth-first search restricted to moves
   that shrink the Manhattan distance to `E`. If it reaches `E`, the
   path has Manhattan length and is therefore shortest. This settles
   open grids, pillar lattices and sparsely walled grids after visiting
   only a thin band of cells. A visit cap bounds the waste on mazes
   where no monotone path exists.
3. **Bidirectional breadth-first search** over a byte grid padded with
   a wall border (so no bounds checks), expanding the smaller frontier
   one level at a time, neighbours tried goal-first. Frontiers are
   queue lists with head indexes, so a level costs no fresh list.
4. **Corridor restart** — if the frontiers stay at a cell or two for
   thousands of levels (a long thin corridor), the search restarts as
   a plain queue BFS, which has no per-level bookkeeping.

Everything runs on the padded byte grid with integer cell indexes and
in-place visited marks; there is no per-cell tuple or distance array.

## Run

```sh
python3.13 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Standard library only, Python 3.13.

## License

MIT — see [LICENSE](LICENSE).
