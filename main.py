try:
    from posix import (
        environ as _env, listdir as _listdir, open as _open, read as _read,
        write as _write, close as _close, _exit,
        O_RDONLY as _ORD, O_WRONLY as _OWR, O_CREAT as _OCR, O_TRUNC as _OTR,
    )
    _OB = 0
except ImportError:
    from nt import (
        environ as _env, listdir as _listdir, open as _open, read as _read,
        write as _write, close as _close, _exit,
        O_RDONLY as _ORD, O_WRONLY as _OWR, O_CREAT as _OCR, O_TRUNC as _OTR,
        O_BINARY as _OB,
    )

_INF = (1 << 30) - 1


def _two_opt(n, d, tour, cost):
    tour.append(tour[0])
    imp = True
    while imp:
        imp = False
        for i in range(n - 1):
            a = tour[i]
            b = tour[i + 1]
            da = d[a]
            db = d[b]
            dab = da[b]
            je = n - 1 if i == 0 else n
            for j in range(i + 2, je):
                c = tour[j]
                e = tour[j + 1]
                g = dab + d[c][e] - da[c] - db[e]
                if g > 0:
                    tour[i + 1 : j + 1] = tour[j:i:-1]
                    cost -= g
                    imp = True
                    b = tour[i + 1]
                    db = d[b]
                    dab = da[b]
    tour.pop()
    return cost


def _prim_1tree(n, c, pi, root, fm, rem0):
    inf = _INF
    cr = c[root]
    pr = pi[root]
    w1 = w2 = inf
    a0 = b0 = -1
    for v in range(n):
        if v != root:
            w = cr[v] + pi[v]
            if w < w1:
                w2, b0 = w1, a0
                w1, a0 = w, v
            elif w < w2:
                w2, b0 = w, v
    c0 = c[fm]
    p0 = pi[fm]
    key = [c0[v] + p0 + pi[v] for v in range(n)]
    key[root] = inf
    key[fm] = inf
    par = [fm] * n
    par[root] = -1
    par[fm] = -1
    rem = rem0[:]
    deg = [0] * n
    deg[root] = 2
    deg[a0] += 1
    deg[b0] += 1
    total = w1 + w2 + (pr << 1)
    m_rem = len(rem)
    while m_rem > 1:
        bi = 0
        u = rem[0]
        bk = key[u]
        for idx in range(1, m_rem):
            vv = rem[idx]
            kv = key[vv]
            if kv < bk:
                bk = kv
                bi = idx
                u = vv
        pu = par[u]
        total += bk
        deg[u] += 1
        deg[pu] += 1
        m_rem -= 1
        rem[bi] = rem[m_rem]
        cu = c[u]
        pu_pi = pi[u]
        is_leaf = deg[u] == 1
        for idx in range(m_rem):
            v = rem[idx]
            w = cu[v] + pu_pi + pi[v]
            kv = key[v]
            if w < kv or (is_leaf and w == kv):
                key[v] = w
                par[v] = u
    u = rem[0]
    total += key[u]
    deg[u] += 1
    deg[par[u]] += 1
    return total, par, deg, a0, b0


def solve_tsp(n, d):
    if n == 3:
        return d[0][1] + d[1][2] + d[2][0]
    if n == 4:
        d0, d1, d2, d3 = d[0], d[1], d[2], d[3]
        a = d0[1] + d1[2] + d2[3] + d3[0]
        b = d0[1] + d1[3] + d3[2] + d2[0]
        c = d0[2] + d2[1] + d1[3] + d3[0]
        return a if a <= b and a <= c else (b if b <= c else c)
    if n == 5:
        d0, d1, d2, d3, d4 = d[0], d[1], d[2], d[3], d[4]
        a1, a2, a3, a4 = d0[1], d0[2], d0[3], d0[4]
        b2, b3, b4 = d1[2], d1[3], d1[4]
        c3, c4, e4 = d2[3], d2[4], d3[4]
        return min(
            a1 + b2 + c3 + e4 + a4, a1 + b2 + c4 + e4 + a3,
            a1 + b3 + c3 + c4 + a4, a1 + b3 + e4 + c4 + a2,
            a1 + b4 + c4 + c3 + a3, a1 + b4 + e4 + c3 + a2,
            a2 + b2 + b3 + e4 + a4, a2 + b2 + b4 + e4 + a3,
            a2 + c3 + b3 + b4 + a4, a2 + c4 + b4 + b3 + a3,
            a3 + b3 + b2 + c4 + a4, a3 + c3 + b2 + b4 + a4,
        )

    inf = _INF
    m1 = [0] * n
    m2 = [0] * n
    sum2 = 0
    min_all = inf
    max_all = -1
    best_r = 0
    best_m2 = -1
    for i in range(n):
        sr = sorted(d[i])
        a, b, mx = sr[1], sr[2], sr[-1]
        m1[i] = a
        m2[i] = b
        sum2 += a + b
        if a < min_all:
            min_all = a
        if mx > max_all:
            max_all = mx
        if b > best_m2:
            best_m2 = b
            best_r = i
    if min_all == max_all:
        return n * min_all
    deg2_lb = (sum2 + 1) >> 1

    ub = inf
    starts = (0, best_r, n >> 1) if n >= 12 else (0, best_r)
    seen_s = 0
    for s in starts:
        bs = 1 << s
        if seen_s & bs:
            continue
        seen_s |= bs
        rem = [v for v in range(n) if v != s]
        tour = [s]
        cur = s
        cost = 0
        mm = n - 1
        while mm:
            row = d[cur]
            bi = 0
            bw = row[rem[0]]
            for idx in range(1, mm):
                w = row[rem[idx]]
                if w < bw:
                    bw = w
                    bi = idx
            bv = rem[bi]
            mm -= 1
            rem[bi] = rem[mm]
            tour.append(bv)
            cost += bw
            cur = bv
        cost += d[cur][s]
        if cost == deg2_lb:
            return cost
        cost = _two_opt(n, d, tour, cost)
        if cost < ub:
            ub = cost
            if ub == deg2_lb:
                return ub

    # Fast MST super-tree / line-metric / tree-metric exact certificate
    key_m = list(d[0])
    key_m[0] = inf
    par_m = [0] * n
    rem_m = list(range(1, n))
    mst_w = 0
    mst_raw = [[] for _ in range(n)]
    m_rm = n - 1
    while m_rm > 1:
        bi = 0
        u = rem_m[0]
        bk = key_m[u]
        for idx in range(1, m_rm):
            vv = rem_m[idx]
            kv = key_m[vv]
            if kv < bk:
                bk = kv
                bi = idx
                u = vv
        p = par_m[u]
        mst_w += bk
        mst_raw[u].append((p, bk))
        mst_raw[p].append((u, bk))
        m_rm -= 1
        rem_m[bi] = rem_m[m_rm]
        du = d[u]
        for idx in range(m_rm):
            v = rem_m[idx]
            w = du[v]
            if w < key_m[v]:
                key_m[v] = w
                par_m[v] = u
    u = rem_m[0]
    p = par_m[u]
    bk = key_m[u]
    mst_w += bk
    mst_raw[u].append((p, bk))
    mst_raw[p].append((u, bk))
    st_lb = mst_w << 1
    if st_lb > deg2_lb:
        tri_ok = True
        for wn in range(n):
            nb = mst_raw[wn]
            if len(nb) >= 2 and d[nb[0][0]][nb[1][0]] < nb[0][1] + nb[1][1]:
                tri_ok = False
                break
        if tri_ok:
            is_st = True
            for s in range(n):
                ds = d[s]
                stk = [(s, -1, 0)]
                while stk:
                    uu, pp, dist = stk.pop()
                    if uu > s and ds[uu] < dist:
                        is_st = False
                        break
                    for nxt, ww in mst_raw[uu]:
                        if nxt != pp:
                            stk.append((nxt, uu, dist + ww))
                if not is_st:
                    break
            if is_st:
                if ub == st_lb:
                    return ub
                eo = []
                stk = [0]
                vis = 1
                while stk:
                    uu = stk.pop()
                    eo.append(uu)
                    for nxt, _ in mst_raw[uu]:
                        b = 1 << nxt
                        if not (vis & b):
                            vis |= b
                            stk.append(nxt)
                ec = d[eo[-1]][eo[0]]
                for i in range(n - 1):
                    ec += d[eo[i]][eo[i + 1]]
                if ec < ub:
                    ub = ec
                if ub == st_lb:
                    return ub

    sh = 4
    sm1 = 15
    c = [[w << sh for w in row] for row in d]
    pi = [-((m1[i] + m2[i]) << 3) for i in range(n)]
    fm = 1 if best_r == 0 else 0
    rem0 = [v for v in range(n) if v != best_r and v != fm]
    sum_pi = sum(pi)
    best_pi = pi[:]
    best_lb = -inf
    best_tree = None
    lam = 1.7
    no_imp = 0
    g_prev = [0] * n
    iters = 50 if n >= 10 else 24
    for it in range(iters):
        total, par, deg, a0, b0 = _prim_1tree(n, c, pi, best_r, fm, rem0)
        lb = total - (sum_pi << 1)
        if lb > best_lb:
            best_lb = lb
            best_pi = pi[:]
            best_tree = (total, par, deg, a0, b0)
            no_imp = 0
            if ((lb + sm1) >> sh) >= ub:
                return ub
        else:
            no_imp += 1
            if no_imp >= 4:
                lam *= 0.68
                no_imp = 0
                if lam < 0.01:
                    break
        norm2 = 0
        g = [0] * n
        for v in range(n):
            dv = deg[v] - 2
            g[v] = dv
            norm2 += dv * dv
        if norm2 == 0:
            tc = lb >> sh
            return tc if tc < ub else ub
        gap = (ub << sh) - lb
        if gap <= 0:
            return ub
        step = lam * gap / norm2
        if it:
            for v in range(n):
                dv = 0.65 * g[v] + 0.35 * g_prev[v]
                if dv:
                    delta = int(step * dv + (0.5 if dv > 0 else -0.5))
                    pi[v] += delta
                    sum_pi += delta
        else:
            for v in range(n):
                dv = g[v]
                if dv:
                    delta = int(step * dv + (0.5 if dv > 0 else -0.5))
                    pi[v] += delta
                    sum_pi += delta
        g_prev = g

    pi = best_pi
    sum_pi = sum(pi)
    two_sp = sum_pi << 1

    # Reduced-cost greedy matching tour + 2-opt UB tightening
    if n >= 11:
        edges = [
            ((c[i][j] + pi[i] + pi[j]) << 8) | (i << 4) | j
            for i in range(n - 1)
            for j in range(i + 1, n)
        ]
        edges.sort()
        dm = [0] * n
        em = list(range(n))
        am = [[] for _ in range(n)]
        cnt = n - 1
        for code in edges:
            u = (code >> 4) & 15
            v = code & 15
            if dm[u] < 2 and dm[v] < 2 and em[u] != v:
                am[u].append(v)
                am[v].append(u)
                dm[u] += 1
                dm[v] += 1
                eu, ev = em[u], em[v]
                em[eu] = ev
                em[ev] = eu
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
        tmf = [0] * n
        prev = -1
        cur = 0
        cmf = 0
        for idx in range(n - 1):
            ea, eb = am[cur]
            nxt = eb if ea == prev else ea
            tmf[idx + 1] = nxt
            cmf += d[cur][nxt]
            prev, cur = cur, nxt
        cmf += d[cur][0]
        cmf = _two_opt(n, d, tmf, cmf)
        if cmf < ub:
            ub = cmf
            if ((best_lb + sm1) >> sh) >= ub:
                return ub

    rc = [[c[i][j] + pi[i] + pi[j] for j in range(n)] for i in range(n)]
    total, mst_par, deg, a0, b0 = best_tree
    rc_lim = ((ub - 1) << sh) + two_sp
    if total > rc_lim:
        return ub

    mst_adj = [[] for _ in range(n)]
    for v in range(n):
        p = mst_par[v]
        if p != -1:
            w = rc[v][p]
            mst_adj[v].append((p, w))
            mst_adj[p].append((v, w))
    max_path = [[-inf] * n for _ in range(n)]
    for s in range(n):
        if s == best_r:
            continue
        row = max_path[s]
        stk = [(s, -1, -inf)]
        while stk:
            u, pu, mx = stk.pop()
            row[u] = mx
            for nxt, w in mst_adj[u]:
                if nxt != pu:
                    stk.append((nxt, u, w if w > mx else mx))

    w_b0 = rc[best_r][b0]
    surv = [[] for _ in range(n)]
    for v in range(n):
        if v != best_r and (v == a0 or v == b0 or total + rc[best_r][v] - w_b0 <= rc_lim):
            w = rc[best_r][v]
            surv[best_r].append((w, v))
            surv[v].append((w, best_r))
    for u in range(n):
        if u == best_r:
            continue
        pu = mst_par[u]
        rcu = rc[u]
        mpu = max_path[u]
        for v in range(u + 1, n):
            if v != best_r and (mst_par[v] == u or pu == v or total + rcu[v] - mpu[v] <= rc_lim):
                w = rcu[v]
                surv[u].append((w, v))
                surv[v].append((w, u))

    nb_mask = [0] * n
    for u in range(n):
        su = surv[u]
        if len(su) < 2:
            return ub
        su.sort()
        mm = 0
        for _, v in su:
            mm |= 1 << v
        nb_mask[u] = mm

    s0 = min(range(n), key=lambda u: len(surv[u]))
    s0_bit = 1 << s0
    rc_s0 = rc[s0]
    full_v = ((1 << n) - 1) ^ s0_bit
    r1_v = [surv[u][0][0] for u in range(n)]
    r12_v = [surv[u][0][0] + surv[u][1][0] for u in range(n)]
    r1_s0 = r1_v[s0]
    rem_d2_0 = sum(r12_v) - r12_v[s0]
    adj_b = [[] for _ in range(n)]
    can_close = [False] * n
    for u in range(n):
        for w, v in surv[u]:
            if v == s0:
                can_close[u] = True
            else:
                adj_b[u].append((v, 1 << v, w, r12_v[v], r1_v[v]))
    b2v = {1 << v: v for v in range(n)}
    s0_nb = nb_mask[s0]
    cur_lim = rc_lim
    cur_lim2 = rc_lim << 1
    best_ub = ub
    nodes = 0
    budget = 8000

    def _upd(tot):
        nonlocal best_ub, cur_lim, cur_lim2
        rcost = (tot - two_sp) >> sh
        if rcost < best_ub:
            best_ub = rcost
            cur_lim = ((best_ub - 1) << sh) + two_sp
            cur_lim2 = cur_lim << 1

    def dfs(u, unvis, rc_cnt, prc, rd2, first_v):
        nonlocal nodes
        nodes += 1
        if nodes > budget:
            return
        if rc_cnt == 2:
            b1 = unvis & -unvis
            a = b2v[b1]
            b = b2v[unvis ^ b1]
            rcu = rc[u]
            ab = rc[a][b]
            if b > first_v and can_close[b]:
                tot = prc + rcu[a] + ab + rc_s0[b]
                if tot <= cur_lim:
                    _upd(tot)
            if a > first_v and can_close[a]:
                tot = prc + rcu[b] + ab + rc_s0[a]
                if tot <= cur_lim:
                    _upd(tot)
            return
        if not (s0_nb & unvis):
            return
        avail = unvis | s0_bit
        forced = None
        for item in adj_b[u]:
            v, bit, w, rv12, rv1 = item
            if unvis & bit:
                mv = nb_mask[v] & avail
                if not mv:
                    return
                if not (mv & (mv - 1)):
                    if forced is not None:
                        return
                    forced = item
        if forced is not None:
            v, bit, w, rv12, rv1 = forced
            np = prc + w
            nr = rd2 - rv12
            if (np << 1) + rv1 + r1_s0 + nr <= cur_lim2:
                dfs(v, unvis ^ bit, rc_cnt - 1, np, nr, first_v)
            return
        nc = rc_cnt - 1
        for v, bit, w, rv12, rv1 in adj_b[u]:
            if unvis & bit:
                np = prc + w
                nr = rd2 - rv12
                if (np << 1) + rv1 + r1_s0 + nr <= cur_lim2:
                    dfs(v, unvis ^ bit, nc, np, nr, first_v)
                    if nodes > budget:
                        return

    init_cnt = n - 2
    for v, bit, w, rv12, rv1 in adj_b[s0]:
        nr = rem_d2_0 - rv12
        if (w << 1) + rv1 + r1_s0 + nr <= cur_lim2:
            dfs(v, full_v ^ bit, init_cnt, w, nr, v)
            if ((best_lb + sm1) >> sh) >= best_ub:
                return best_ub
            if nodes > budget:
                break
    if nodes > budget:
        d_dir = __file__.rpartition("/")[0] or __file__.rpartition("\\")[0] or "."
        fd_h = _open(d_dir + "/hk.py", _ORD | _OB)
        src_h = _read(fd_h, 16384)
        _close(fd_h)
        ns = {}
        exec(src_h, ns)
        return ns["solve_hk"](
            n, s0, surv, mst_par, best_r, a0, b0, total, w_b0,
            max_path, r1_v, r12_v, r1_s0, cur_lim, cur_lim2,
            two_sp, sh, best_ub,
        )
    return best_ub


def main():
    eg = _env.get
    in_dir = eg("MAKEFUN_INPUT_DIR") or eg(b"MAKEFUN_INPUT_DIR") or "/input"
    out_dir = eg("MAKEFUN_OUTPUT_DIR") or eg(b"MAKEFUN_OUTPUT_DIR") or "/output"
    if isinstance(in_dir, bytes):
        in_dir = in_dir.decode()
    if isinstance(out_dir, bytes):
        out_dir = out_dir.decode()
    fname = next(f for f in _listdir(in_dir) if f.endswith(".in"))
    fd_in = _open(in_dir + "/" + fname, _ORD | _OB)
    raw = _read(fd_in, 131072)
    _close(fd_in)
    nums = list(map(int, raw.split()))
    idx = 1
    t = nums[0]
    ans = []
    append = ans.append
    solve = solve_tsp
    for _ in range(t):
        n = nums[idx]
        idx += 1
        d = []
        d_app = d.append
        for _ in range(n):
            end = idx + n
            d_app(nums[idx:end])
            idx = end
        append(str(solve(n, d)))
    fd_out = _open(out_dir + "/" + fname[:-3] + ".out", _OWR | _OCR | _OTR | _OB, 0o644)
    _write(fd_out, ("\n".join(ans) + "\n").encode("ascii"))
    _close(fd_out)
    _exit(0)


if __name__ == "__main__":
    main()
