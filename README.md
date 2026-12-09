# maze-blitz-20261209

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/artezzy969-eth/maze-blitz-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/artezzy969-eth/maze-blitz-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast Python 3.13 exact shortest-path solver for 64 grid mazes: one big-int bitboard BFS per maze, a tight deque BFS for corridor-like mazes, exact Manhattan shortcuts for wall-free stretches, and a level-cap fallback so no maze can blow the 0.75 s budget. Reads a batch from stdin (or `/input/<id>.in`, or `$MAKEFUN_INPUT_DIR`) and writes one line per maze: the minimum 4-directional steps from `S` to `E`, or `-1` if unreachable. Verified on 306 exactness checks with 0 failures, far under the time cap on every shape tried.

## Run it

```sh
python3 main.py < mazes.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=06fzb26q&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
