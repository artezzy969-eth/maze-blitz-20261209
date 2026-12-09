#!/usr/bin/env python3
"""64-Maze Blitz solver: exact shortest path (4-dir BFS) for up to 64 mazes.

Reads T mazes (stdin, or every *.in file in $MAKEFUN_INPUT_DIR, or
/input when the grader stages files there) and writes
one line per maze: the minimum number of steps from 'S' to 'E', or -1.

Speed design (stdlib only, Python 3.13):
- Parse: one bytes.split() for tokens; the walkable mask for a whole maze
  is built with a SINGLE int(..., 2) call over the joined padded rows.
- Core search: single-big-int bitboard BFS. The padded grid is one Python
  int (1 bit per cell); one BFS level is ~10 bigint ops, so a level costs
  ~3.5 us on a 120x120 grid. Padding rows/cols are walls, so shifts can
  never leak into a neighbouring row: no edge masks needed.
- Algorithm choice per maze: count junction cells (open cells with >= 3
  open neighbours) with a few bitboard ops. Corridor-like mazes (almost no
  junctions, where the shortest path is thousands of steps) go to a tight
  deque BFS instead, which is ~5x faster there (bitboard cost grows with
  path length, deque cost with visited cells).
- Safety net: the bitboard loop bails to deque BFS after 1000 levels, so
  no maze can blow the 0.75 s budget on a pathological shape (measured:
  a 3567-step corridor maze with many junctions takes 5.25 ms via the
  fallback, vs ~12.5 ms if the bitboard ran it out).
- Cheap exact shortcuts: a wall-free maze is answered by Manhattan
  distance; a clear same-row segment likewise.
"""

import os
import sys

# bytes.translate tables over row bytes ('.'/'S'/'E' walkable, '#' wall).
_TAB_BITS = bytes.maketrans(b".SE#", b"1110")  # -> b'1'/b'0' for int(..., 2)
_TAB_01 = bytes.maketrans(b".SE#", b"\x01\x01\x01\x00")  # -> 1/0 bytes

# Bitboard BFS bails to deque BFS past this many levels (long-path mazes).
_LEVEL_CAP = 1000


def _deque_solve(rows, R, C, s_flat, e_flat):
    """Tight deque BFS on a padded flat grid. Exact; used for corridors."""
    W = C + 2
    n = (R + 2) * W
    parts = [b"\x00" * W]
    for row in rows:
        parts.append(b"\x00" + row.translate(_TAB_01) + b"\x00")
    parts.append(b"\x00" * W)
    grid = bytearray(b"".join(parts))
    dist = [-1] * n
    dist[s_flat] = 0
    q = [s_flat]
    head = 0
    while head < len(q):
        cur = q[head]
        head += 1
        d = dist[cur] + 1
        nb = cur - 1
        if grid[nb] and dist[nb] < 0:
            if nb == e_flat:
                return d
            dist[nb] = d
            q.append(nb)
        nb = cur + 1
        if grid[nb] and dist[nb] < 0:
            if nb == e_flat:
                return d
            dist[nb] = d
            q.append(nb)
        nb = cur - W
        if grid[nb] and dist[nb] < 0:
            if nb == e_flat:
                return d
            dist[nb] = d
            q.append(nb)
        nb = cur + W
        if grid[nb] and dist[nb] < 0:
            if nb == e_flat:
                return d
            dist[nb] = d
            q.append(nb)
    return -1


def _bitboard_solve(walk, W, s_bit, e_bit):
    """Bitboard BFS. Returns distance, or None if the level cap is hit."""
    frontier = s_bit
    todo = walk ^ s_bit  # unvisited walkable cells; frontier always subset
    dist = 0
    while True:
        dist += 1
        frontier = (
            (frontier >> 1)
            | (frontier << 1)
            | (frontier >> W)
            | (frontier << W)
        ) & todo
        if not frontier:
            return -1
        if frontier & e_bit:
            return dist
        todo ^= frontier
        if dist >= _LEVEL_CAP:
            return None


def solve_one(rows, R, C):
    """rows: list of bytes, each of length C. Returns min steps S->E or -1."""
    W = C + 2
    N = (R + 2) * W  # total bits in the padded grid
    parts = [b"0" * W]
    s_pos = -1
    e_pos = -1
    for r, row in enumerate(rows):
        si = row.find(b"S")
        if si >= 0:
            s_pos = (r + 1) * W + si + 1
        ei = row.find(b"E")
        if ei >= 0:
            e_pos = (r + 1) * W + ei + 1
        parts.append(b"0" + row.translate(_TAB_BITS) + b"0")
    parts.append(b"0" * W)
    # Bit layout: char index i (0 = top-left wall) -> bit N-1-i, so moving
    # right/down is >>1/>>W and left/up is <<1/<<W.
    walk = int(b"".join(parts), 2)
    if s_pos < 0 or e_pos < 0:
        return -1
    s_bit = 1 << (N - 1 - s_pos)
    e_bit = 1 << (N - 1 - e_pos)
    open_cells = walk.bit_count()
    sr, sc = divmod(s_pos, W)
    er, ec = divmod(e_pos, W)
    if open_cells == R * C:
        # No walls at all: a monotone path exists, so Manhattan is optimal.
        return abs(sr - er) + abs(sc - ec)
    if sr == er:
        # Clear straight row segment between S and E: Manhattan is optimal.
        lo = sc if sc < ec else ec
        hi = ec if sc < ec else sc
        seg_len = hi - lo + 1
        seg = (walk >> (N - 1 - (sr * W + hi))) & ((1 << seg_len) - 1)
        if seg == (1 << seg_len) - 1:
            return seg_len - 1
    # Junction test: open cells with >= 3 open neighbours. The four
    # bitboards below each have a bit set at a cell iff the neighbour in
    # that direction is open (padding walls + & walk kill edge leakage).
    right = (walk << 1) & walk
    left = (walk >> 1) & walk
    down = (walk << W) & walk
    up = (walk >> W) & walk
    junctions = (
        (right & left & down)
        | (right & left & up)
        | (right & down & up)
        | (left & down & up)
    ).bit_count()
    if junctions < max(8, open_cells // 100):
        # Corridor-like: deque BFS beats bitboard BFS here.
        return _deque_solve(rows, R, C, s_pos, e_pos)
    res = _bitboard_solve(walk, W, s_bit, e_bit)
    if res is None:
        return _deque_solve(rows, R, C, s_pos, e_pos)
    return res


def parse_all(data):
    """Parse the whole input bytes into a list of (R, C, rows)."""
    toks = data.split()
    if not toks:
        return []
    n = int(toks[0])
    out = []
    i = 1
    for _ in range(n):
        if i + 1 >= len(toks):
            break
        R = int(toks[i])
        C = int(toks[i + 1])
        i += 2
        rows = []
        for _ in range(R):
            # rows are contiguous chars; tolerate space-separated cells by
            # concatenating tokens until the row is C chars long
            row = toks[i]
            i += 1
            while len(row) < C and i < len(toks):
                row += toks[i]
                i += 1
            rows.append(row[:C])
        out.append((R, C, rows))
    return out


def solve_bytes(data):
    mazes = parse_all(data)
    return "\n".join(str(solve_one(rows, R, C)) for R, C, rows in mazes)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not (in_dir and out_dir) and os.path.isdir("/input"):
        # Grader staging: /input/<id>.in -> /output/<id>.out, no env vars.
        in_dir, out_dir = "/input", "/output"
    if in_dir and out_dir:
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if not name.endswith(".in"):
                continue
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            res = solve_bytes(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w") as fh:
                fh.write(res)
                if res:
                    fh.write("\n")
        return
    data = sys.stdin.buffer.read()
    res = solve_bytes(data)
    if res:
        sys.stdout.write(res + "\n")


if __name__ == "__main__":
    main()
