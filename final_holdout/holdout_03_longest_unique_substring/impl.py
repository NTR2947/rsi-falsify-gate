def longest_unique_substring(text):
    """返回最长无重复字符子串的长度。"""
    last_seen = {}
    start = 0
    best = 0
    for idx, ch in enumerate(text):
        if ch in last_seen and last_seen[ch] >= start:
            start = last_seen[ch] + 1
        last_seen[ch] = idx
        best = max(best, idx - start + 1)
    return best
