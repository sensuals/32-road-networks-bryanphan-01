import os
from bisect import insort
from _json import make_scanner

INF = 1 << 62
TRANS = bytes.maketrans(b" \n\t\r", b",,,,")


class _Ctx:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    strict = True
    memo = {}


_scan = make_scanner(_Ctx())


def solve(data):
    try:
        # The C JSON scanner parses the whole integer stream about twice
        # as fast as map(int, data.split()).
        a = _scan("[" + data.rstrip().translate(TRANS).decode() + "]", 0)[0]
    except Exception:
        a = list(map(int, data.split()))
    if not a:
        return b""
    it = iter(a)
    out = []
    for _ in range(next(it)):
        n, m, s = next(it), next(it), next(it)
        hubs = [next(it) for _ in range(s)]
        adj = [[] for _ in range(n)]
        maxw = 0
        left = m
        if m:
            for u, v, w in zip(it, it, it):
                if w > maxw:
                    maxw = w
                adj[u].append((v << 20) | w)
                left -= 1
                if not left:
                    break
        dist = [INF] * n
        count = 0
        total = 0
        if maxw <= 256:
            # Dial ring: every queued distance lies within maxw of the
            # distance being settled, so maxw + 1 buckets are enough.
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            pending = s
            d = 0
            empty = 0
            while pending:
                bucket = buckets[d % size]
                if bucket:
                    empty = 0
                else:
                    empty += 1
                    if empty > 128:
                        # Sparse distances: jump straight to the next
                        # nonempty bucket instead of stepping one by one.
                        step = 1
                        while not buckets[(d + step) % size]:
                            step += 1
                        d += step
                        bucket = buckets[d % size]
                        empty = 0
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        v = e >> 20
                        nd = d + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % size].append(v)
                            pending += 1
                d += 1
                if count == n:
                    break
        else:
            # Bucketed sort queue: group packed heap keys by the high bits
            # of their distance, sort each bucket in C when it comes due,
            # and merge late arrivals into the bucket being drained.
            buckets = {0: list(hubs)}
            active = [0]
            for h in hubs:
                dist[h] = 0
            while active:
                idx = active.pop(0)
                lst = buckets.pop(idx, None)
                if lst is None:
                    continue
                lst.sort(reverse=True)
                tail = []
                while lst or tail:
                    if tail and (not lst or min(tail) < lst[-1]):
                        lst += tail
                        tail = []
                        lst.sort(reverse=True)
                    key = lst.pop()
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
                            item = (nd << 13) | v
                            nidx = nd >> 8
                            if nidx == idx:
                                tail.append(item)
                            else:
                                b = buckets.get(nidx)
                                if b is None:
                                    buckets[nidx] = [item]
                                    insort(active, nidx)
                                else:
                                    b.append(item)
                if count == n:
                    break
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
