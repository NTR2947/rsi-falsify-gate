def merge_intervals(intervals):
    """合并重叠或相邻的闭区间，返回按起点排序的合并结果。"""
    merged = []
    for lo, hi in sorted([list(item) for item in intervals], key=lambda item: item[0]):
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged
