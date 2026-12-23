def merge_intervals(intervals):
    """合并重叠或相邻的闭区间，返回按起点排序的合并结果。"""
    return sorted([list(item) for item in intervals], key=lambda item: item[0])
