def check_st(n, d, mst_raw, st_lb, ub):
    for s in range(n):
        ds = d[s]
        stk = [(s, -1, 0)]
        while stk:
            u, p, dist = stk.pop()
            if u > s and ds[u] < dist:
                return ub, False
            for nxt, w in mst_raw[u]:
                if nxt != p:
                    stk.append((nxt, u, dist + w))
    if ub == st_lb:
        return ub, True
    eo = []
    stk = [0]
    vis = 1
    while stk:
        u = stk.pop()
        eo.append(u)
        for nxt, _ in mst_raw[u]:
            b = 1 << nxt
            if not (vis & b):
                vis |= b
                stk.append(nxt)
    ec = d[eo[-1]][eo[0]]
    for i in range(n - 1):
        ec += d[eo[i]][eo[i + 1]]
    if ec < ub:
        ub = ec
    return ub, ub == st_lb
