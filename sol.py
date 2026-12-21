_INF = (1 << 30) - 1
_P5 = (
    (1, 7, 13, 19, 4), (1, 7, 14, 19, 3), (1, 8, 13, 14, 4), (1, 8, 19, 14, 2),
    (1, 9, 14, 13, 3), (1, 9, 19, 13, 2), (2, 7, 8, 19, 4), (2, 7, 9, 19, 3),
    (2, 13, 8, 9, 4), (2, 14, 9, 8, 3), (3, 8, 7, 14, 4), (3, 13, 7, 9, 4),
)


_CACHE = {}


def _load(name):
    fn = _CACHE.get(name)
    if fn is None:
        fd = _open(__file_dir + name, _ORD | _OB)
        src = _read(fd, 16384)
        _close(fd)
        ns = {}
        exec(src, ns)
        fn = ns["check_st" if name == "st.py" else "solve_hk"]
        _CACHE[name] = fn
    return fn


def _two_opt(n, d, tr, cost):
    tr.append(tr[0])
    imp = True
    while imp:
        imp = False
        for i in range(n - 1):
            a, b = tr[i], tr[i + 1]
            da, db = d[a], d[b]
            dab = da[b]
            je = n - 1 if i == 0 else n
            for j in range(i + 2, je):
                c, e = tr[j], tr[j + 1]
                g = dab + d[c][e] - da[c] - db[e]
                if g > 0:
                    tr[i + 1 : j + 1] = tr[j:i:-1]
                    cost -= g
                    imp = True
                    b = tr[i + 1]
                    db = d[b]
                    dab = da[b]
    tr.pop()
    return cost


def _prim(n, c, pi, root, fm, rem0):
    inf = _INF
    cr, pr = c[root], pi[root]
    w1 = w2 = inf
    a0 = b0 = -1
    for v in range(n):
        if v != root:
            w = cr[v] + pi[v]
            if w < w1:
                w2, b0, w1, a0 = w1, a0, w, v
            elif w < w2:
                w2, b0 = w, v
    c0, p0 = c[fm], pi[fm]
    key = [c0[v] + p0 + pi[v] for v in range(n)]
    key[root] = key[fm] = inf
    par = [fm] * n
    par[root] = par[fm] = -1
    rem = rem0[:]
    deg = [0] * n
    deg[root], deg[a0], deg[b0] = 2, deg[a0] + 1, deg[b0] + 1
    tot = w1 + w2 + (pr << 1)
    mr = len(rem)
    while mr > 1:
        bi, u = 0, rem[0]
        bk = key[u]
        for i in range(1, mr):
            vv = rem[i]
            kv = key[vv]
            if kv < bk:
                bk, bi, u = kv, i, vv
        pu = par[u]
        tot += bk
        deg[u] += 1
        deg[pu] += 1
        mr -= 1
        rem[bi] = rem[mr]
        cu, pup = c[u], pi[u]
        lf = deg[u] == 1
        for i in range(mr):
            v = rem[i]
            w = cu[v] + pup + pi[v]
            kv = key[v]
            if w < kv or (lf and w == kv):
                key[v], par[v] = w, u
    u = rem[0]
    tot += key[u]
    deg[u] += 1
    deg[par[u]] += 1
    return tot, par, deg, a0, b0


def s(n, flat):
    if n == 5:
        return min(flat[a] + flat[b] + flat[c] + flat[e] + flat[f] for a, b, c, e, f in _P5)
    d = [flat[i * n : (i + 1) * n] for i in range(n)]
    inf = _INF
    m1, m2 = [0] * n, [0] * n
    sum2 = 0
    mn, mx, br, bm2 = inf, -1, 0, -1
    for i in range(n):
        sr = sorted(d[i])
        a, b, hi = sr[1], sr[2], sr[-1]
        m1[i], m2[i] = a, b
        sum2 += a + b
        if a < mn:
            mn = a
        if hi > mx:
            mx = hi
        if b > bm2:
            bm2, br = b, i
    if mn == mx:
        return n * mn
    d2_lb = (sum2 + 1) >> 1
    ub = inf
    starts = (0, br, n >> 1) if n >= 12 else (0, br)
    seen = 0
    for st in starts:
        bs = 1 << st
        if seen & bs:
            continue
        seen |= bs
        rem = [v for v in range(n) if v != st]
        tr, cur, cost, mm = [st], st, 0, n - 1
        while mm:
            row = d[cur]
            bi, bw = 0, row[rem[0]]
            for i in range(1, mm):
                w = row[rem[i]]
                if w < bw:
                    bw, bi = w, i
            bv = rem[bi]
            mm -= 1
            rem[bi] = rem[mm]
            tr.append(bv)
            cost += bw
            cur = bv
        cost += d[cur][st]
        if cost == d2_lb:
            return cost
        cost = _two_opt(n, d, tr, cost)
        if cost < ub:
            ub = cost
            if ub == d2_lb:
                return ub

    km = list(d[0])
    km[0] = inf
    pm, rm = [0] * n, list(range(1, n))
    mw, mraw, mr = 0, [[] for _ in range(n)], n - 1
    while mr > 1:
        bi, u = 0, rm[0]
        bk = km[u]
        for i in range(1, mr):
            vv = rm[i]
            kv = km[vv]
            if kv < bk:
                bk, bi, u = kv, i, vv
        p = pm[u]
        mw += bk
        mraw[u].append((p, bk))
        mraw[p].append((u, bk))
        mr -= 1
        rm[bi] = rm[mr]
        du = d[u]
        for i in range(mr):
            v = rm[i]
            w = du[v]
            if w < km[v]:
                km[v], pm[v] = w, u
    u = rm[0]
    p, bk = pm[u], km[u]
    mw += bk
    mraw[u].append((p, bk))
    mraw[p].append((u, bk))
    st_lb = mw << 1
    if st_lb > d2_lb:
        tri = True
        for wn in range(n):
            nb = mraw[wn]
            if len(nb) >= 2 and d[nb[0][0]][nb[1][0]] < nb[0][1] + nb[1][1]:
                tri = False
                break
        if tri:
            ub, exact = _load("st.py")(n, d, mraw, st_lb, ub)
            if exact:
                return ub

    sh, sm1 = 4, 15
    c = [[w << sh for w in row] for row in d]
    pi = [-((m1[i] + m2[i]) << 3) for i in range(n)]
    fm = 1 if br == 0 else 0
    rem0 = [v for v in range(n) if v != br and v != fm]
    sp = sum(pi)
    bpi, blb, btr = pi[:], -inf, None
    lam, ni, gp = 1.7, 0, [0] * n
    for it in range(50 if n >= 10 else 24):
        tot, par, deg, a0, b0 = _prim(n, c, pi, br, fm, rem0)
        lb = tot - (sp << 1)
        if lb > blb:
            blb, bpi, btr, ni = lb, pi[:], (tot, par, deg, a0, b0), 0
            if ((lb + sm1) >> sh) >= ub:
                return ub
        else:
            ni += 1
            if ni >= 4:
                lam, ni = lam * 0.68, 0
                if lam < 0.01:
                    break
        n2, g = 0, [0] * n
        for v in range(n):
            dv = deg[v] - 2
            g[v] = dv
            n2 += dv * dv
        if not n2:
            tc = lb >> sh
            return tc if tc < ub else ub
        gap = (ub << sh) - lb
        if gap <= 0:
            return ub
        step = lam * gap / n2
        for v in range(n):
            dv = (0.65 * g[v] + 0.35 * gp[v]) if it else g[v]
            if dv:
                dl = int(step * dv + (0.5 if dv > 0 else -0.5))
                pi[v] += dl
                sp += dl
        gp = g

    pi = bpi
    sp = sum(pi)
    tsp = sp << 1
    if n >= 11:
        ed = sorted(((c[i][j] + pi[i] + pi[j]) << 8) | (i << 4) | j for i in range(n - 1) for j in range(i + 1, n))
        dm, em, am, cnt = [0] * n, list(range(n)), [[] for _ in range(n)], n - 1
        for code in ed:
            u, v = (code >> 4) & 15, code & 15
            if dm[u] < 2 and dm[v] < 2 and em[u] != v:
                am[u].append(v)
                am[v].append(u)
                dm[u] += 1
                dm[v] += 1
                eu, ev = em[u], em[v]
                em[eu], em[ev] = ev, eu
                cnt -= 1
                if not cnt:
                    break
        e0 = e1 = -1
        for i in range(n):
            if dm[i] == 1:
                if e0 == -1:
                    e0 = i
                else:
                    e1 = i
                    break
        am[e0].append(e1)
        am[e1].append(e0)
        tmf, prev, cur, cmf = [0] * n, -1, 0, 0
        for i in range(n - 1):
            ea, eb = am[cur]
            nxt = eb if ea == prev else ea
            tmf[i + 1] = nxt
            cmf += d[cur][nxt]
            prev, cur = cur, nxt
        cmf = _two_opt(n, d, tmf, cmf + d[cur][0])
        if cmf < ub:
            ub = cmf
            if ((blb + sm1) >> sh) >= ub:
                return ub

    rc = [[c[i][j] + pi[i] + pi[j] for j in range(n)] for i in range(n)]
    total, mpar, deg, a0, b0 = btr
    rlim = ((ub - 1) << sh) + tsp
    if total > rlim:
        return ub
    madj = [[] for _ in range(n)]
    for v in range(n):
        p = mpar[v]
        if p != -1:
            w = rc[v][p]
            madj[v].append((p, w))
            madj[p].append((v, w))
    mp = [[-inf] * n for _ in range(n)]
    for st in range(n):
        if st != br:
            row, stk = mp[st], [(st, -1, -inf)]
            while stk:
                u, pu, mxx = stk.pop()
                row[u] = mxx
                for nxt, w in madj[u]:
                    if nxt != pu:
                        stk.append((nxt, u, w if w > mxx else mxx))
    wb0, surv = rc[br][b0], [[] for _ in range(n)]
    for v in range(n):
        if v != br and (v == a0 or v == b0 or total + rc[br][v] - wb0 <= rlim):
            w = rc[br][v]
            surv[br].append((w, v))
            surv[v].append((w, br))
    for u in range(n):
        if u != br:
            pu, rcu, mpu = mpar[u], rc[u], mp[u]
            for v in range(u + 1, n):
                if v != br and (mpar[v] == u or pu == v or total + rcu[v] - mpu[v] <= rlim):
                    w = rcu[v]
                    surv[u].append((w, v))
                    surv[v].append((w, u))
    nbm = [0] * n
    for u in range(n):
        su = surv[u]
        if len(su) < 2:
            return ub
        su.sort()
        mm = 0
        for _, v in su:
            mm |= 1 << v
        nbm[u] = mm
    s0 = min(range(n), key=lambda u: len(surv[u]))
    s0b, rcs, fv = 1 << s0, rc[s0], ((1 << n) - 1) ^ (1 << s0)
    r1v = [surv[u][0][0] for u in range(n)]
    r12v = [surv[u][0][0] + surv[u][1][0] for u in range(n)]
    r1s, rd0 = r1v[s0], sum(r12v) - r12v[s0]
    adj, cc = [[] for _ in range(n)], [False] * n
    for u in range(n):
        for w, v in surv[u]:
            if v == s0:
                cc[u] = True
            else:
                adj[u].append((v, 1 << v, w, r12v[v], r1v[v]))
    b2v = {1 << v: v for v in range(n)}
    s0n, cl, cl2, bub, nodes, bgt = nbm[s0], rlim, rlim << 1, ub, 0, 8000

    def upd(tt):
        nonlocal bub, cl, cl2
        rco = (tt - tsp) >> sh
        if rco < bub:
            bub, cl = rco, ((rco - 1) << sh) + tsp
            cl2 = cl << 1

    def dfs(u, unv, rcc, prc, rd2, fv0):
        nonlocal nodes
        nodes += 1
        if nodes > bgt:
            return
        if rcc == 2:
            b1 = unv & -unv
            a, b = b2v[b1], b2v[unv ^ b1]
            rcu, ab = rc[u], rc[a][b]
            if b > fv0 and cc[b]:
                tt = prc + rcu[a] + ab + rcs[b]
                if tt <= cl:
                    upd(tt)
            if a > fv0 and cc[a]:
                tt = prc + rcu[b] + ab + rcs[a]
                if tt <= cl:
                    upd(tt)
            return
        if not (s0n & unv):
            return
        av, frc = unv | s0b, None
        for itm in adj[u]:
            v, bit, w, rv12, rv1 = itm
            if unv & bit:
                mv = nbm[v] & av
                if not mv:
                    return
                if not (mv & (mv - 1)):
                    if frc is not None:
                        return
                    frc = itm
        if frc is not None:
            v, bit, w, rv12, rv1 = frc
            np, nr = prc + w, rd2 - rv12
            if (np << 1) + rv1 + r1s + nr <= cl2:
                dfs(v, unv ^ bit, rcc - 1, np, nr, fv0)
            return
        nc = rcc - 1
        for v, bit, w, rv12, rv1 in adj[u]:
            if unv & bit:
                np, nr = prc + w, rd2 - rv12
                if (np << 1) + rv1 + r1s + nr <= cl2:
                    dfs(v, unv ^ bit, nc, np, nr, fv0)
                    if nodes > bgt:
                        return

    ic = n - 2
    for v, bit, w, rv12, rv1 in adj[s0]:
        nr = rd0 - rv12
        if (w << 1) + rv1 + r1s + nr <= cl2:
            dfs(v, fv ^ bit, ic, w, nr, v)
            if ((blb + sm1) >> sh) >= bub:
                return bub
            if nodes > bgt:
                break
    if nodes > bgt:
        return _load("hk.py")(
            n, s0, surv, mpar, br, a0, b0, total, wb0, mp, r1v, r12v, r1s, cl, cl2, tsp, sh, bub
        )
    return bub
