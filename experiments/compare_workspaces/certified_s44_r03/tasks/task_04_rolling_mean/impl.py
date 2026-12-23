def rolling_mean(values, window):
    """返回长度为 len(values)-window+1 的滑动窗口均值序列。"""
    if window <= 0 or window > len(values):
        raise ValueError("invalid window")
    return [sum(values[i:i + window]) / window for i in range(len(values) - window + 1)]
