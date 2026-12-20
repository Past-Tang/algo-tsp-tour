import gc

gc.disable()
try:
    from posix import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
    )
    _OB = 0
except ImportError:
    from nt import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
        O_BINARY as _OB,
    )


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


def _or_opt_2opt(n, d, tour, cost):
    imp = True
    while imp:
        imp = False
        cost = _two_opt(n, d, tour, cost)
        for i in range(n):
            u = tour[i]
            p = tour[i - 1]
            q = tour[i + 1] if i + 1 < n else tour[0]
            du = d[u]
            rg = d[p][u] + du[q] - d[p][q]
            bg = 0
            bp = -1
            prev_i = i - 1 if i > 0 else n - 1
            for j in range(n):
                if j == i or j == prev_i:
                    continue
                x = tour[j]
                y = tour[j + 1] if j + 1 < n else tour[0]
                g = rg - (du[x] + du[y] - d[x][y])
                if g > bg:
                    bg = g
                    bp = j
            if bg > 0:
                tour.pop(i)
                if bp > i:
                    bp -= 1
                tour.insert(bp + 1, u)
                cost -= bg
                imp = True
    return cost


def _prim_1tree(n, c, pi, root, fm, rem0):
    inf = (1 << 30) - 1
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


def _bipartition_boost(n, c, pi, root, fm, rem0):
    inf = (1 << 30) - 1
    tot, mst_par, _, a0, _ = _prim_1tree(n, c, pi, root, fm, rem0)
    adj = [[] for _ in range(n)]
    max_tr = -inf
    for v in range(n):
        p = mst_par[v]
        if p != -1:
            adj[v].append(p)
            adj[p].append(v)
            w = c[v][p] + pi[v] + pi[p]
            if w > max_tr:
                max_tr = w
    adj[root].append(a0)
    adj[a0].append(root)
    wa0 = c[root][a0] + pi[root] + pi[a0]
    if wa0 > max_tr:
        max_tr = wa0

    col = [-1] * n
    col[root] = 0
    stk = [root]
    while stk:
        u = stk.pop()
        nc = 1 - col[u]
        for nxt in adj[u]:
            if col[nxt] == -1:
                col[nxt] = nc
                stk.append(nxt)

    cnt1 = sum(col)
    if (cnt1 << 1) == n:
        return False
    big_c = 1 if (cnt1 << 1) > n else 0
    b_nodes = [v for v in range(n) if col[v] == big_c]
    min_bb = inf
    blen = len(b_nodes)
    for i in range(blen - 1):
        u = b_nodes[i]
        cu = c[u]
        pu = pi[u]
        for j in range(i + 1, blen):
            v = b_nodes[j]
            w = cu[v] + pu + pi[v]
            if w < min_bb:
                min_bb = w
    delta = (min_bb - max_tr) >> 1
    if delta <= 0:
        return False
    cand = [pi[v] - delta if col[v] == big_c else pi[v] + delta for v in range(n)]
    ctot, _, _, _, _ = _prim_1tree(n, c, cand, root, fm, rem0)
    if ctot - (sum(cand) << 1) > tot - (sum(pi) << 1):
        pi[:] = cand
        return True
    return False


def _cut_boost(n, c, pi, root, fm, rem0):
    inf = (1 << 30) - 1
    changed = False
    for _ in range(n):
        _, mst_par, _, a0, b0 = _prim_1tree(n, c, pi, root, fm, rem0)
        adj = [[] for _ in range(n)]
        for v in range(n):
            p = mst_par[v]
            if p != -1:
                w = c[v][p] + pi[v] + pi[p]
                adj[v].append((p, w))
                adj[p].append((v, w))
        par = [-1] * n
        order = [a0]
        par[a0] = a0
        for u in order:
            for v, _ in adj[u]:
                if par[v] == -1:
                    par[v] = u
                    order.append(v)
        on_ab = [False] * n
        cur = b0
        while cur != a0:
            on_ab[cur] = True
            cur = par[cur]
        on_ab[a0] = True
        sub = [[u] for u in range(n)]
        for u in reversed(order):
            if u != a0:
                sub[par[u]].extend(sub[u])
        cr = c[root]
        pr = pi[root]
        rc_b0 = cr[b0] + pr + pi[b0]
        best_d = 0
        best_c2 = None
        for u in order:
            if u == a0 or on_ab[u]:
                continue
            c2 = sub[u]
            p = par[u]
            d_lim = inf
            for x in c2:
                rx = cr[x] + pr + pi[x] - rc_b0
                if rx < d_lim:
                    d_lim = rx
            if d_lim <= best_d:
                continue
            in_c2_m = 1 << root
            for x in c2:
                in_c2_m |= 1 << x
            mp = [-inf] * n
            stk = [(p, -1, -inf)]
            c1_nodes = []
            while stk:
                curr, prev, mx = stk.pop()
                mp[curr] = mx
                c1_nodes.append(curr)
                for nxt, w in adj[curr]:
                    if nxt != prev and not (in_c2_m & (1 << nxt)):
                        stk.append((nxt, curr, w if w > mx else mx))
            for x in c2:
                cx = c[x]
                px = pi[x]
                for y in c1_nodes:
                    if y == p:
                        continue
                    diff = (cx[y] + px + pi[y]) - mp[y]
                    if diff < d_lim:
                        d_lim = diff
                        if d_lim <= best_d:
                            break
                if d_lim <= best_d:
                    break
            if d_lim > best_d:
                best_d = d_lim
                best_c2 = c2
        if best_d <= 0 or best_c2 is None:
            break
        for x in best_c2:
            pi[x] -= best_d
        changed = True
    return changed


def _solve_small(n, d):
    sr = [sorted(r) for r in d]
    r1 = [s[1] for s in sr]
    r2 = [s[2] for s in sr]
    if min(r1) == max(s[-1] for s in sr):
        return n * r1[0]
    tot2 = sum(r1) + sum(r2)
    deg2_lb = (tot2 + 1) >> 1
    rem = list(range(1, n))
    tour = [0]
    cur = 0
    ub = 0
    mm = n - 1
    while mm:
        row = d[cur]
        bi = 0
        bw = row[rem[0]]
        for i in range(1, mm):
            w = row[rem[i]]
            if w < bw:
                bw = w
                bi = i
        bv = rem[bi]
        mm -= 1
        rem[bi] = rem[mm]
        tour.append(bv)
        ub += bw
        cur = bv
    ub += d[cur][0]
    if ub == deg2_lb:
        return ub
    ub = _two_opt(n, d, tour, ub)
    if ub == deg2_lb:
        return ub

    adj = [sorted((d[u][v], v, 1 << v, r1[v] + r2[v], r1[v]) for v in range(1, n) if v != u) for u in range(n)]
    d0 = d[0]
    r1_0 = r1[0]
    lim2 = (ub << 1) - 1
    rem0 = tot2 - r1[0] - r2[0]
    full = (1 << n) - 2

    def dfs_s(u, unvis, cost2, rem2, first):
        nonlocal ub, lim2
        for w, v, bit, sv, r1v in adj[u]:
            if unvis & bit:
                if unvis == bit:
                    if v > first:
                        c = (cost2 >> 1) + w + d0[v]
                        if c < ub:
                            ub = c
                            lim2 = (ub << 1) - 1
                    return
                nc2 = cost2 + (w << 1)
                nr2 = rem2 - sv
                if nc2 + r1v + r1_0 + nr2 <= lim2:
                    dfs_s(v, unvis ^ bit, nc2, nr2, first)

    for w, v, bit, sv, r1v in adj[0]:
        nr2 = rem0 - sv
        if (w << 1) + r1v + r1_0 + nr2 <= lim2:
            dfs_s(v, full ^ bit, w << 1, nr2, v)
    return ub


def _solve_asym(n, d):
    m = n - 1
    size = 1 << m
    full = size - 1
    inf = (1 << 30) - 1
    k_f = (m + 1) >> 1
    k_b = m + 1 - k_f

    dp_f = [[inf] * size for _ in range(m)]
    act_f = [[] for _ in range(m)]
    for j in range(m):
        msk = 1 << j
        dp_f[j][msk] = d[0][j + 1]
        act_f[j].append(msk)
    for _ in range(2, k_f + 1):
        nxt = [[] for _ in range(m)]
        for j in range(m):
            dp_j = dp_f[j]
            dj = d[j + 1]
            for msk in act_f[j]:
                cj = dp_j[msk]
                for k in range(m):
                    bk = 1 << k
                    if not (msk & bk):
                        nm = msk | bk
                        nv = cj + dj[k + 1]
                        old = dp_f[k][nm]
                        if nv < old:
                            if old == inf:
                                nxt[k].append(nm)
                            dp_f[k][nm] = nv
        act_f = nxt

    dp_b = [[inf] * size for _ in range(m)]
    act_b = [[] for _ in range(m)]
    for j in range(m):
        msk = 1 << j
        dp_b[j][msk] = d[j + 1][0]
        act_b[j].append(msk)
    for _ in range(2, k_b + 1):
        nxt = [[] for _ in range(m)]
        for j in range(m):
            dp_j = dp_b[j]
            for msk in act_b[j]:
                cj = dp_j[msk]
                for k in range(m):
                    bk = 1 << k
                    if not (msk & bk):
                        nm = msk | bk
                        nv = cj + d[k + 1][j + 1]
                        old = dp_b[k][nm]
                        if nv < old:
                            if old == inf:
                                nxt[k].append(nm)
                            dp_b[k][nm] = nv
        act_b = nxt

    best = inf
    for u in range(m):
        bu = 1 << u
        cx = full ^ bu
        df_u = dp_f[u]
        db_u = dp_b[u]
        for msk in act_f[u]:
            tot = df_u[msk] + db_u[cx ^ msk]
            if tot < best:
                best = tot
    return best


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
        d01, d02, d03, d04 = d0[1], d0[2], d0[3], d0[4]
        d12, d13, d14 = d1[2], d1[3], d1[4]
        d23, d24 = d2[3], d2[4]
        d34 = d3[4]
        return min(
            d01 + d12 + d23 + d34 + d04,
            d01 + d12 + d24 + d34 + d03,
            d01 + d13 + d23 + d24 + d04,
            d01 + d13 + d34 + d24 + d02,
            d01 + d14 + d24 + d23 + d03,
            d01 + d14 + d34 + d23 + d02,
            d02 + d12 + d13 + d34 + d04,
            d02 + d12 + d14 + d34 + d03,
            d02 + d23 + d13 + d14 + d04,
            d02 + d24 + d14 + d13 + d03,
            d03 + d13 + d12 + d24 + d04,
            d03 + d23 + d12 + d14 + d04,
        )
    if n <= 7:
        return _solve_small(n, d)

    inf = (1 << 30) - 1
    m1_arr = [0] * n
    m2_arr = [0] * n
    sum_2 = 0
    min_all = inf
    max_all = -1
    best_r = 0
    best_m2 = -1
    for i in range(n):
        sr = sorted(d[i])
        m1, m2, mx = sr[1], sr[2], sr[-1]
        m1_arr[i] = m1
        m2_arr[i] = m2
        sum_2 += m1 + m2
        if m1 < min_all:
            min_all = m1
        if mx > max_all:
            max_all = mx
        if m2 > best_m2:
            best_m2 = m2
            best_r = i

    if min_all == max_all:
        return n * min_all
    deg2_lb = (sum_2 + 1) >> 1

    ub = inf
    starts = (0, best_r, n >> 1, n - 1) if n >= 12 else (0, best_r)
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

    # Fast triangle-filtered MST Super-Tree / Line-Metric exact certificate
    key_m = list(d[0])
    key_m[0] = inf
    par_m = [0] * n
    rem_m = list(range(1, n))
    mst_w = 0
    mst_adj_raw = [[] for _ in range(n)]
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
        mst_adj_raw[u].append((p, bk))
        mst_adj_raw[p].append((u, bk))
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
    mst_adj_raw[u].append((p, bk))
    mst_adj_raw[p].append((u, bk))

    if (mst_w << 1) > deg2_lb:
        tri_ok = True
        for w_node in range(n):
            nb_w = mst_adj_raw[w_node]
            if len(nb_w) >= 2:
                a_n, wa = nb_w[0]
                b_n, wb = nb_w[1]
                if d[a_n][b_n] < wa + wb:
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
                    for nxt, ww in mst_adj_raw[uu]:
                        if nxt != pp:
                            stk.append((nxt, uu, dist + ww))
                if not is_st:
                    break
            if is_st:
                st_lb = mst_w << 1
                if ub == st_lb:
                    return ub
                e_ord = []
                stk_e = [0]
                vis_e = [False] * n
                vis_e[0] = True
                while stk_e:
                    uu = stk_e.pop()
                    e_ord.append(uu)
                    for nxt, _ in mst_adj_raw[uu]:
                        if not vis_e[nxt]:
                            vis_e[nxt] = True
                            stk_e.append(nxt)
                ec = d[e_ord[-1]][e_ord[0]]
                for i in range(n - 1):
                    ec += d[e_ord[i]][e_ord[i + 1]]
                if ec < ub:
                    ub = ec
                if ub == st_lb:
                    return ub

    sh = 4
    sm1 = (1 << sh) - 1
    c = [[w << sh for w in row] for row in d]
    pi = [-((m1_arr[i] + m2_arr[i]) << (sh - 1)) for i in range(n)]
    fm = 1 if best_r == 0 else 0
    rem0 = [v for v in range(n) if v != best_r and v != fm]

    sum_pi = sum(pi)
    best_pi = pi[:]
    best_lb = -inf
    best_tree = None
    lam = 1.7
    no_imp = 0
    g_prev = [0] * n
    cut_boosted = 0
    avg_pi = [0] * n
    avg_cnt = 0

    max_iters = 64 if n >= 12 else 40
    for it in range(max_iters):
        total, mst_par, deg, a0, b0 = _prim_1tree(n, c, pi, best_r, fm, rem0)
        lb = total - (sum_pi << 1)
        if lb > best_lb:
            best_lb = lb
            best_pi = pi[:]
            best_tree = (total, mst_par, deg, a0, b0)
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

        if it >= 12:
            for v in range(n):
                avg_pi[v] += pi[v]
            avg_cnt += 1
            if avg_cnt == 16:
                epi = [avg_pi[v] >> 4 for v in range(n)]
                etot, epar, edeg, ea0, eb0 = _prim_1tree(n, c, epi, best_r, fm, rem0)
                elb = etot - (sum(epi) << 1)
                if elb > best_lb:
                    best_lb = elb
                    best_pi = epi
                    best_tree = (etot, epar, edeg, ea0, eb0)
                    if ((elb + sm1) >> sh) >= ub:
                        return ub
                    pi = epi[:]
                    sum_pi = sum(pi)
                avg_pi = [0] * n
                avg_cnt = 0

        if (it == 1 and cut_boosted == 0 and ((ub << sh) - best_lb) * 35 > (ub << sh)) or (
            it == 14 and cut_boosted == 1 and ((ub << sh) - best_lb) * 40 > (ub << sh)
        ):
            cut_boosted += 1
            cpi = best_pi[:]
            b1 = _bipartition_boost(n, c, cpi, best_r, fm, rem0)
            b2 = _cut_boost(n, c, cpi, best_r, fm, rem0) if ((ub << sh) - best_lb) * 35 > (ub << sh) else False
            if b1 or b2:
                pi = cpi
                sum_pi = sum(pi)
                lam = 1.6
                no_imp = 0
                g_prev = [0] * n
                avg_pi = [0] * n
                avg_cnt = 0
                continue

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
        for v in range(n):
            dv = 0.65 * g[v] + 0.35 * g_prev[v] if it else g[v]
            if dv:
                delta = int(step * dv + (0.5 if dv > 0 else -0.5))
                pi[v] += delta
                sum_pi += delta
        g_prev = g

    if avg_cnt >= 4:
        epi = [avg_pi[v] // avg_cnt for v in range(n)]
        etot, epar, edeg, ea0, eb0 = _prim_1tree(n, c, epi, best_r, fm, rem0)
        elb = etot - (sum(epi) << 1)
        if elb > best_lb:
            best_lb = elb
            best_pi = epi
            best_tree = (etot, epar, edeg, ea0, eb0)
            if ((elb + sm1) >> sh) >= ub:
                return ub

    pi = best_pi
    sum_pi = sum(pi)
    edges = []
    for i in range(n - 1):
        ci = c[i]
        pii = pi[i]
        i4 = i << 4
        for j in range(i + 1, n):
            edges.append(((ci[j] + pii + pi[j]) << 8) | i4 | j)
    edges.sort()
    deg_m = [0] * n
    end_m = list(range(n))
    adj_m = [[] for _ in range(n)]
    cnt = n - 1
    for code in edges:
        u = (code >> 4) & 15
        v = code & 15
        if deg_m[u] < 2 and deg_m[v] < 2 and end_m[u] != v:
            adj_m[u].append(v)
            adj_m[v].append(u)
            deg_m[u] += 1
            deg_m[v] += 1
            eu, ev = end_m[u], end_m[v]
            end_m[eu] = ev
            end_m[ev] = eu
            cnt -= 1
            if cnt == 0:
                break
    e0 = e1 = -1
    for i in range(n):
        if deg_m[i] == 1:
            if e0 == -1:
                e0 = i
            else:
                e1 = i
                break
    adj_m[e0].append(e1)
    adj_m[e1].append(e0)
    tmf = [0] * n
    prev = -1
    cur = 0
    cmf = 0
    for idx in range(n - 1):
        a, b = adj_m[cur]
        nxt = b if a == prev else a
        tmf[idx + 1] = nxt
        cmf += d[cur][nxt]
        prev, cur = cur, nxt
    cmf += d[cur][0]
    cmf = _or_opt_2opt(n, d, tmf, cmf)
    if cmf < ub:
        ub = cmf
        if ((best_lb + sm1) >> sh) >= ub:
            return ub

    rc = [[c[i][j] + pi[i] + pi[j] for j in range(n)] for i in range(n)]
    total, mst_par, deg, a0, b0 = best_tree
    rc_limit = ((ub - 1) << sh) + (sum_pi << 1)
    if total > rc_limit:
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
            u, par_u, mx = stk.pop()
            row[u] = mx
            for nxt, w in mst_adj[u]:
                if nxt != par_u:
                    stk.append((nxt, u, w if w > mx else mx))

    w_b0 = rc[best_r][b0]
    surv = [[] for _ in range(n)]
    for v in range(n):
        if v != best_r and (v == a0 or v == b0 or total + rc[best_r][v] - w_b0 <= rc_limit):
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
            if v != best_r and (mst_par[v] == u or pu == v or total + rcu[v] - mpu[v] <= rc_limit):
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
    adj_bnb = [[] for _ in range(n)]
    can_close = [False] * n
    for u in range(n):
        for w, v in surv[u]:
            if v == s0:
                can_close[u] = True
            else:
                adj_bnb[u].append((v, 1 << v, w, r12_v[v], r1_v[v]))
    bit_to_v = {1 << v: v for v in range(n)}
    nodes = 0
    budget = 1800
    best_ub = ub
    cur_lim = rc_limit
    cur_lim2 = rc_limit << 1
    s0_nb_m = nb_mask[s0]
    two_sp = sum_pi << 1

    def dfs(u, unvis, rem_cnt, prc, rd2, first_v):
        nonlocal nodes, best_ub, cur_lim, cur_lim2
        nodes += 1
        if nodes > budget:
            return
        if rem_cnt == 2:
            b1 = unvis & -unvis
            a = bit_to_v[b1]
            b = bit_to_v[unvis ^ b1]
            rcu = rc[u]
            ab = rc[a][b]
            if b > first_v and can_close[b]:
                tot = prc + rcu[a] + ab + rc_s0[b]
                if tot <= cur_lim:
                    rcost = (tot - two_sp) >> sh
                    if rcost < best_ub:
                        best_ub = rcost
                        cur_lim = ((best_ub - 1) << sh) + two_sp
                        cur_lim2 = cur_lim << 1
            if a > first_v and can_close[a]:
                tot = prc + rcu[b] + ab + rc_s0[a]
                if tot <= cur_lim:
                    rcost = (tot - two_sp) >> sh
                    if rcost < best_ub:
                        best_ub = rcost
                        cur_lim = ((best_ub - 1) << sh) + two_sp
                        cur_lim2 = cur_lim << 1
            return
        if not (s0_nb_m & unvis):
            return
        avail = unvis | s0_bit
        forced = None
        for item in adj_bnb[u]:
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
                dfs(v, unvis ^ bit, rem_cnt - 1, np, nr, first_v)
            return
        nc = rem_cnt - 1
        for v, bit, w, rv12, rv1 in adj_bnb[u]:
            if unvis & bit:
                np = prc + w
                nr = rd2 - rv12
                if (np << 1) + rv1 + r1_s0 + nr <= cur_lim2:
                    dfs(v, unvis ^ bit, nc, np, nr, first_v)
                    if nodes > budget:
                        return

    init_cnt = n - 2
    for v, bit, w, rv12, rv1 in adj_bnb[s0]:
        nr = rem_d2_0 - rv12
        if (w << 1) + rv1 + r1_s0 + nr <= cur_lim2:
            dfs(v, full_v ^ bit, init_cnt, w, nr, v)
            if ((best_lb + sm1) >> sh) >= best_ub:
                return best_ub
            if nodes > budget:
                break
    if nodes <= budget:
        return best_ub

    rc_limit = cur_lim
    rc_limit2 = cur_lim2
    others = [u for u in range(n) if u != s0]
    idx_of = [-1] * n
    for idx, u in enumerate(others):
        idx_of[u] = idx
    m = n - 1
    size = 1 << m
    full = size - 1

    r1 = [r1_v[others[j]] for j in range(m)]
    r12 = [r12_v[others[j]] for j in range(m)]
    tot_r12 = sum(r12)
    rem_r12 = [tot_r12] * size
    for j in range(m):
        bj = 1 << j
        sv = r12[j]
        for msk in range(bj):
            rem_r12[msk | bj] = rem_r12[msk] - sv

    s0_m_mask = 0
    for _, v in surv[s0]:
        s0_m_mask |= 1 << idx_of[v]

    nbrs = [[] for _ in range(m)]
    for j, u in enumerate(others):
        nb_j = nbrs[j]
        for w, v in surv[u]:
            if v == s0:
                continue
            if u == best_r or v == best_r:
                keep = u == a0 or u == b0 or v == a0 or v == b0 or total + w - w_b0 <= rc_limit
            else:
                keep = mst_par[u] == v or mst_par[v] == u or total + w - max_path[u][v] <= rc_limit
            if keep:
                k = idx_of[v]
                nb_j.append((w, 1 << k, k, r1[k]))

    k_left = (m + 1) >> 1
    k_right = m + 1 - k_left
    if k_right > k_left:
        k_left, k_right = k_right, k_left

    dp = [[inf] * size for _ in range(m)]
    active = [[] for _ in range(m)]
    for w, v in surv[s0]:
        j = idx_of[v]
        msk = 1 << j
        if (w << 1) + r1[j] + r1_s0 + rem_r12[msk] <= rc_limit2:
            dp[j][msk] = w
            active[j].append(msk)

    layers_act = [None] * (k_left + 1)
    layers_act[1] = active

    same_half = k_left == k_right
    for sz in range(2, k_left + 1):
        is_last_sym = same_half and sz == k_left
        nxt_act = [[] for _ in range(m)]
        for j in range(m):
            aj = active[j]
            if not aj:
                continue
            dp_j = dp[j]
            nb_j = nbrs[j]
            for msk in aj:
                cj = dp_j[msk]
                for w, bk, k, r1k in nb_j:
                    if not (msk & bk):
                        nm = msk | bk
                        if (full ^ nm) & s0_m_mask:
                            nv = cj + w
                            if (nv << 1) + r1k + r1_s0 + rem_r12[nm] <= rc_limit2:
                                dp_k = dp[k]
                                old = dp_k[nm]
                                if nv < old:
                                    if old == inf and (not is_last_sym or (nm & (2 if k == 0 else 1))):
                                        nxt_act[k].append(nm)
                                    dp_k[nm] = nv
        active = nxt_act
        layers_act[sz] = active

    act_L = layers_act[k_left]
    for u in range(m):
        bu = 1 << u
        comp_xor = full ^ bu
        dp_u = dp[u]
        for msk in act_L[u]:
            cs = dp_u[msk]
            ct = dp_u[comp_xor ^ msk]
            if cs + ct <= rc_limit:
                real_cost = (cs + ct - (sum_pi << 1)) >> sh
                if real_cost < best_ub:
                    best_ub = real_cost
                    rc_limit = ((best_ub - 1) << sh) + (sum_pi << 1)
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

    out_bytes = ("\n".join(ans) + "\n").encode("ascii")
    fd_out = _open(
        out_dir + "/" + fname[:-3] + ".out",
        _OWR | _OCR | _OTR | _OB,
        0o644,
    )
    _write(fd_out, out_bytes)
    _close(fd_out)
    _exit(0)


if __name__ == "__main__":
    main()
