import os
from heapq import heappop, heappush


def solve(data):
    a = list(map(int, data.split()))
    if not a:
        return b""
    out = []
    p = 1
    for _ in range(a[0]):
        n, m, s = a[p], a[p + 1], a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        adj = [[] for _ in range(n)]
        end = p + 3 * m
        while p < end:
            adj[a[p]].append((a[p + 1] << 20) | a[p + 2])
            p += 3
        dist = [1 << 62] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        count = 0
        total = 0
        while heap:
            key = heappop(heap)
            d = key >> 13
            u = key & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    name = None
    for item in names:
        if item.endswith(".in"):
            name = item
            break
    if name is None:
        import sys
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        answer = solve(f.read())
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(answer)


main()
