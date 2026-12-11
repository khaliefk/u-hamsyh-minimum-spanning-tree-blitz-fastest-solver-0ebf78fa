import gc
import os
import sys

_TBL = bytes.maketrans(b" \n", b",,")


def _solve(data, n, m):
    if len(data) >= 300000:
        import json
        t = data.translate(_TBL)
        try:
            if t.endswith(b","):
                nums = json.loads(b"[" + t[:-1] + b"]")
            else:
                nums = json.loads(b"[" + t + b"]")
        except ValueError:
            nums = list(map(int, data.split()))
    else:
        nums = list(map(int, data.split()))
    end = 2 + 3 * m
    ws = nums[4:end:3]
    wmax = max(ws)
    need = n - 1
    par = list(range(n))
    sz = [1] * n
    total = 0
    picked = 0
    if wmax <= 8192 and m <= 16 * n:
        shift = max(1, (n - 1).bit_length())
        mask = (1 << shift) - 1
        buckets = [[] for _ in range(wmax + 1)]
        cnt = 0
        for u, v, w in zip(nums[2:end:3], nums[3:end:3], ws):
            if u != v:
                buckets[w].append((u << shift) | v)
                cnt += 1
        if cnt < need:
            return -1
        for w, b in enumerate(buckets):
            for e in b:
                u = e >> shift
                v = e & mask
                pu = par[u]
                pv = par[v]
                if pu == pv:
                    continue
                ru = pu
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                rv = pv
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                if ru != rv:
                    if sz[ru] < sz[rv]:
                        ru, rv = rv, ru
                    par[rv] = ru
                    sz[ru] += sz[rv]
                    total += w
                    picked += 1
                    if picked == need:
                        return total
        return -1
    if m >= 8 * n or n < 30000:
        us = nums[2:end:3]
        vs = nums[3:end:3]
        order = sorted(range(m), key=ws.__getitem__)
        for i in order:
            u = us[i]
            v = vs[i]
            pu = par[u]
            pv = par[v]
            if pu == pv:
                continue
            ru = pu
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            rv = pv
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += ws[i]
                picked += 1
                if picked == need:
                    return total
        return -1
    shift = max(1, (n - 1).bit_length())
    mask = (1 << shift) - 1
    s2 = shift << 1
    edges = [(w << s2) | (u << shift) | v
             for u, v, w in zip(nums[2:end:3], nums[3:end:3], ws) if u != v]
    if len(edges) < need:
        return -1
    edges.sort()
    for e in edges:
        u = (e >> shift) & mask
        v = e & mask
        pu = par[u]
        pv = par[v]
        if pu == pv:
            continue
        ru = pu
        while par[ru] != ru:
            par[ru] = par[par[ru]]
            ru = par[ru]
        rv = pv
        while par[rv] != rv:
            par[rv] = par[par[rv]]
            rv = par[rv]
        if ru != rv:
            if sz[ru] < sz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += e >> s2
            picked += 1
            if picked == need:
                return total
    return -1


def _main():
    gc.disable()
    argv = sys.argv
    if len(argv) > 2:
        in_path = argv[1]
        out_path = argv[2]
    else:
        name = os.listdir("/input")[0]
        in_path = "/input/" + name
        out_path = "/output/" + (name[:-2] + "out" if name.endswith(".in") else name + ".out")
    fd = os.open(in_path, os.O_RDONLY)
    parts = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            break
        parts.append(chunk)
    os.close(fd)
    data = parts[0] if len(parts) == 1 else b"".join(parts)
    nl = data.find(b"\n")
    head = data[:nl].split() if nl >= 0 else data.split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        ans = _solve(data, n, m)
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, (str(ans) + "\n").encode())
    os.close(fd)
    os._exit(0)


_main()
