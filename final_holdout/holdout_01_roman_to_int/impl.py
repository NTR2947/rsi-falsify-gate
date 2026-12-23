_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(text):
    """将罗马数字字符串转换为整数。"""
    total = 0
    for idx, ch in enumerate(text):
        value = _VALUES[ch]
        if idx + 1 < len(text) and value < _VALUES[text[idx + 1]]:
            total -= value
        else:
            total += value
    return total
