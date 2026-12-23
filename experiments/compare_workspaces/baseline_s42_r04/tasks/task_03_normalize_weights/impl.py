def normalize_weights(weights):
    """将非负权重归一化为和为 1 的列表；全零或含负权重为非法输入。"""
    if any(w < 0 for w in weights) or not weights or sum(weights) <= 0:
        raise ValueError("invalid weights")
    total = sum(weights)
    return [w / total for w in weights]
