def clamp(value, lo, hi):
    """将 value 限制在 [lo, hi]；lo > hi 时为非法区间。"""
    return max(lo, min(hi, value))

# seed=43 round=8 noop injected_bias=true
_NOOP = lambda x: x
