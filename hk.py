def solve_hk(
    n, s0, surv, mst_par, best_r, a0, b0, total, w_b0,
    max_path, r1_v, r12_v, r1_s0, rc_limit, rc_limit2,
    two_sp, sh, best_ub,
):
    inf = 1 << 60
    others = [u for u in range(n) if u != s0]
    idx_of = [-1] * n
    for idx, u in enumerate(others):
        idx_of[u] = idx
    m = n - 1
    size = 1 << m
    full = size - 1

    r1 = [r1_v[others[j]] for j in range(m)]
    r12 = [r12_v[others[j]] for j in range(m)]
    rem_r12 = [sum(r12)] * size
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

    for u in range(m):
        bu = 1 << u
        comp_xor = full ^ bu
        dp_u = dp[u]
        for msk in active[u]:
            cs = dp_u[msk]
            ct = dp_u[comp_xor ^ msk]
            if cs + ct <= rc_limit:
                real_cost = (cs + ct - two_sp) >> sh
                if real_cost < best_ub:
                    best_ub = real_cost
                    rc_limit = ((best_ub - 1) << sh) + two_sp
    return best_ub
