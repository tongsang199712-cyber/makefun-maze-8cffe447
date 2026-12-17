import os


def monotone_path(grid, width, start, goal, sr, sc, er, ec, cap):
    """True if E is reachable from S using only moves that shrink the
    Manhattan distance to E. Such a path has exactly Manhattan length,
    so it is a shortest path. Gives up (False) after `cap` visits."""
    visited = bytearray(len(grid))
    visited[start] = 1
    stack = [start]
    visits = 1
    w = width
    g = grid
    while stack:
        u = stack.pop()
        if u == goal:
            return True
        r, c = divmod(u, w)
        # Horizontal decreasing move.
        if c < ec:
            nb = u + 1
            if not visited[nb] and g[nb] != 35:
                visited[nb] = 1
                stack.append(nb)
                visits += 1
        elif c > ec:
            nb = u - 1
            if not visited[nb] and g[nb] != 35:
                visited[nb] = 1
                stack.append(nb)
                visits += 1
        # Vertical decreasing move (explored first: pushed last).
        if r < er:
            nb = u + w
            if not visited[nb] and g[nb] != 35:
                visited[nb] = 1
                stack.append(nb)
                visits += 1
        elif r > er:
            nb = u - w
            if not visited[nb] and g[nb] != 35:
                visited[nb] = 1
                stack.append(nb)
                visits += 1
        if visits > cap:
            return False
    return False


def bidirectional_bfs(grid, width, start, goal, offs_a, offs_b):
    """Breadth-first search from both ends over the padded byte grid,
    expanding the smaller frontier one level at a time. Cells visited
    from S are marked 1, from E marked 2; a frontier cell touching a
    cell of the other side closes a shortest path. Neighbours are
    tried goal-first (offs_a / offs_b) so the closing touch tends to
    come early in the final level. Each frontier is a queue list
    with a head index and a level end, so a level costs no fresh
    list even when the frontier is a single corridor cell. Returns
    None instead of an answer when the maze proves to be a long
    thin corridor, where a plain queue search is faster."""
    g = grid
    g[start] = 1
    g[goal] = 2
    qa = [start]
    qb = [goal]
    app_a = qa.append
    app_b = qb.append
    head_a = 0
    head_b = 0
    end_a = 1
    end_b = 1
    depth_a = 0
    depth_b = 0
    levels = 0
    a1, a2, a3, a4 = offs_a
    b1, b2, b3, b4 = offs_b
    while head_a < end_a and head_b < end_b:
        levels += 1
        if levels == 3000 and end_a - head_a + end_b - head_b <= 8:
            # A corridor: frontiers of a cell or two for thousands of
            # levels. Level bookkeeping costs more than it saves here;
            # let the caller restart with a plain queue search.
            return None
        if end_a - head_a <= end_b - head_b:
            meet = depth_a + depth_b + 1
            while head_a < end_a:
                u = qa[head_a]
                head_a += 1
                nb = u + a1
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    app_a(nb)
                elif c == 2:
                    return meet
                nb = u + a2
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    app_a(nb)
                elif c == 2:
                    return meet
                nb = u + a3
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    app_a(nb)
                elif c == 2:
                    return meet
                nb = u + a4
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    app_a(nb)
                elif c == 2:
                    return meet
            end_a = len(qa)
            depth_a += 1
        else:
            meet = depth_a + depth_b + 1
            while head_b < end_b:
                u = qb[head_b]
                head_b += 1
                nb = u + b1
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    app_b(nb)
                elif c == 1:
                    return meet
                nb = u + b2
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    app_b(nb)
                elif c == 1:
                    return meet
                nb = u + b3
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    app_b(nb)
                elif c == 1:
                    return meet
                nb = u + b4
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    app_b(nb)
                elif c == 1:
                    return meet
            end_b = len(qb)
            depth_b += 1
    return -1


def unidirectional_bfs(grid, start, goal, offs):
    """Plain queue breadth-first search from S over a fresh padded
    grid (E still marked 69). No per-level frontier bookkeeping, so
    it is the fastest shape for long thin corridors."""
    g = grid
    g[start] = 1
    q = [start]
    app = q.append
    head = 0
    end = 1
    depth = 0
    o1, o2, o3, o4 = offs
    while head < end:
        u = q[head]
        head += 1
        nb = u + o1
        c = g[nb]
        if c == 46:
            g[nb] = 1
            app(nb)
        elif c == 69:
            return depth + 1
        nb = u + o2
        c = g[nb]
        if c == 46:
            g[nb] = 1
            app(nb)
        elif c == 69:
            return depth + 1
        nb = u + o3
        c = g[nb]
        if c == 46:
            g[nb] = 1
            app(nb)
        elif c == 69:
            return depth + 1
        nb = u + o4
        c = g[nb]
        if c == 46:
            g[nb] = 1
            app(nb)
        elif c == 69:
            return depth + 1
        if head == end:
            end = len(q)
            depth += 1
    return -1


def build_grid(lines, cols, rows):
    width = cols + 2
    grid = bytearray(b"#" * (width * (rows + 2)))
    off = width + 1
    for line in lines:
        grid[off:off + cols] = line
        off += width
    return grid, width


def solve(block):
    lines = block.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    cols = len(lines[0])
    rows = len(lines)
    stride = cols + 1
    sr, sc = divmod(block.find(b"S"), stride)
    er, ec = divmod(block.find(b"E"), stride)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    if block.find(b"#") < 0:
        return manhattan

    # Padded grid: a wall border removes every bounds check.
    grid, width = build_grid(lines, cols, rows)
    start = (sr + 1) * width + sc + 1
    goal = (er + 1) * width + ec + 1

    # Fast path: a monotone (Manhattan-length) path, common in open
    # and sparsely walled grids. The visit cap bounds the waste on
    # mazes where no monotone path exists.
    if monotone_path(grid, width, start, goal,
                     sr + 1, sc + 1, er + 1, ec + 1,
                     manhattan * 40 + 2048):
        return manhattan

    # Neighbour offsets, goal-ward first for each side.
    dv = width if er > sr else -width
    dh = 1 if ec > sc else -1
    offs_a = (dv, dh, -dh, -dv)
    offs_b = (-dv, -dh, dh, dv)
    result = bidirectional_bfs(grid, width, start, goal, offs_a, offs_b)
    if result is None:
        # Corridor detected: restart on a fresh grid with the plain
        # queue search (the bidirectional marks are discarded).
        grid, width = build_grid(lines, cols, rows)
        result = unidirectional_bfs(grid, start, goal, offs_a)
    return result


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(block)) for block in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
