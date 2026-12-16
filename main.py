"""32 Road Networks: fastest Python shortest paths.

Reads the single /input/<id>.in file (T maps; per map 'N M S', S hubs,
then M directed roads 'u v w') and writes /output/<id>.out with one
'<reachable count> <sum of distances>' line per map.

Speed choices, all standard library:
- Integers are parsed lazily with map(int, bytes.split()) and consumed
  three at a time via zip(it, it, it) bounded by islice, so no giant
  intermediate list of every number is built.
- Roads are packed into one int each, (v << 20) | w (v < 5000,
  w <= 1_000_000 < 2**20), in per-node adjacency lists.  Self-loops
  are dropped: with w >= 0 they can never improve a distance.
- When M > 4*N*N there are at most N*N distinct directed pairs, so
  parallel roads are collapsed to their minimum length first.
- Dijkstra runs from all hubs at once.  Heap entries are packed ints
  (distance << 13) | node (node < 5000 < 2**13), so heapq compares
  plain ints instead of tuples; stale entries are skipped by comparing
  against the distance array.  Count and sum accumulate as each node
  settles, avoiding a final scan.
- If every surviving road length is at most 5, Dial's circular-bucket
  queue (maxw + 1 buckets) replaces the heap.
"""

from heapq import heappop, heappush, heapify
from itertools import islice
from os import listdir

INF = 1 << 62


def main():
    push = heappush
    pop = heappop
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        it = map(int, f.read().split())
    out = []
    for _ in range(next(it)):
        n = next(it)
        m = next(it)
        s = next(it)
        adj = [[] for _ in range(n)]
        dist = [INF] * n
        heap = []
        for _ in range(s):
            h = next(it)
            dist[h] = 0
            heap.append(h)
        small = True
        maxw = 0
        if m > 4 * n * n:
            best = {}
            for u, v, w in islice(zip(it, it, it), m):
                if u != v:
                    k = (u << 13) | v
                    old = best.get(k)
                    if old is None or w < old:
                        best[k] = w
            for k, w in best.items():
                adj[k >> 13].append(((k & 8191) << 20) | w)
            # Dial eligibility depends only on the roads that survive
            # collapsing, so read the maximum straight from them.
            maxw = max(best.values(), default=0)
            small = maxw <= 5
        else:
            for u, v, w in islice(zip(it, it, it), m):
                if small:
                    if w > 5:
                        small = False
                    elif w > maxw:
                        maxw = w
                if u != v:
                    adj[u].append((v << 20) | w)
        cnt = 0
        total = 0
        if small:
            # Dial's algorithm: queued distances always lie within
            # [d, d + maxw], so maxw + 1 circular buckets suffice.
            nb = maxw + 1
            buckets = [[] for _ in range(nb)]
            buckets[0] = heap
            pending = s
            d = 0
            while pending:
                b = buckets[d % nb]
                while b:
                    u = b.pop()
                    pending -= 1
                    if dist[u] != d:
                        continue
                    cnt += 1
                    total += d
                    for e in adj[u]:
                        nd = d + (e & 1048575)
                        v = e >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % nb].append(v)
                            pending += 1
                d += 1
        else:
            if s > 1:
                heapify(heap)
            while heap:
                key = pop(heap)
                u = key & 8191
                d = key >> 13
                if d != dist[u]:
                    continue
                cnt += 1
                total += d
                for e in adj[u]:
                    nd = d + (e & 1048575)
                    v = e >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{cnt} {total}")
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
