try:
    from posix import environ as _e, listdir as _l, open as _o, read as _r, write as _w, close as _c, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T
    _B = 0
except ImportError:
    from nt import environ as _e, listdir as _l, open as _o, read as _r, write as _w, close as _c, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T, O_BINARY as _B
_g = _e.get
_i = _g("MAKEFUN_INPUT_DIR") or _g(b"MAKEFUN_INPUT_DIR") or "/input"
_u = _g("MAKEFUN_OUTPUT_DIR") or _g(b"MAKEFUN_OUTPUT_DIR") or "/output"
if isinstance(_i, bytes):
    _i, _u = _i.decode(), _u.decode()
_f = next(x for x in _l(_i) if x.endswith(".in"))
_d = _o(_i + "/" + _f, _R | _B)
_m = list(map(int, _r(_d, 131072).split()))
_c(_d)
_k, _a, _s = 1, [], None
for _ in range(_m[0]):
    _n = _m[_k]
    _k += 1
    _q = _k + _n * _n
    if _n < 5:
        _x = _m[_k:_q]
        _a.append(str(_x[1] + _x[5] + _x[2] if _n == 3 else min(_x[1] + _x[6] + _x[11] + _x[3], _x[1] + _x[7] + _x[14] + _x[2], _x[2] + _x[6] + _x[7] + _x[3])))
    else:
        if _s is None:
            _p = __file__[:-7] or "./"
            _fd = _o(_p + "sol.py", _R | _B)
            _ns = {"_open": _o, "_read": _r, "_close": _c, "_ORD": _R, "_OB": _B, "__file_dir": _p}
            exec(_r(_fd, 32768), _ns)
            _c(_fd)
            _s = _ns["s"]
        _a.append(str(_s(_n, _m[_k:_q])))
    _k = _q
_q = _o(_u + "/" + _f[:-3] + ".out", _W | _C | _T | _B, 420)
_w(_q, ("\n".join(_a) + "\n").encode())
_c(_q)
_exit(0)
