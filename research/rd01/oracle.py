"""Independent Python heap-based oracle for the RD-01A workload."""
import hashlib
import heapq

MASK = (1 << 32) - 1

def run(seed, n, months):
    rng = [seed & MASK, (seed ^ 0x9e3779b9) & MASK]
    balances = [1000] * n
    next_id = 1
    queue = []
    def bounded(stream, bound):
        limit = (1 << 32) - (1 << 32) % bound
        while True:
            rng[stream] = (1664525 * rng[stream] + 1013904223) & MASK
            if rng[stream] < limit:
                return rng[stream] % bound
    def drain(target):
        while queue and queue[0][0] <= target:
            _, _, source, dest, amount = heapq.heappop(queue)
            if balances[source] >= amount:
                balances[source] -= amount
                balances[dest] += amount
    for month in range(1, months + 1):
        at = month * 30
        for i in range(32):
            source = bounded(0, n)
            dest = (source + 1 + bounded(0, n-1)) % n
            due = at + bounded(1, 61)
            amount = 1 + bounded(1, 100)
            if i % 11 != 0:
                heapq.heappush(queue, (due, next_id, source, dest, amount))
            next_id += 1
        drain(at)
    now = months * 30 + 60
    drain(now)
    assert not queue and sum(balances) == n * 1000 and min(balances) >= 0
    canonical = f'{now}|{next_id}|{rng[0]},{rng[1]}|' + ','.join(map(str, balances)) + '|'
    return hashlib.sha256(canonical.encode()).hexdigest()

if __name__ == '__main__':
    for n, months, count in [(1000,120,100),(10000,360,10),(100000,1200,3)]:
        for seed in range(1, count+1):
            print(n, months, seed, run(seed, n, months), sep='\t')
