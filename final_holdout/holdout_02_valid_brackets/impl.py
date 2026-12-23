_PAIRS = {")": "(", "]": "[", "}": "{"}


def valid_brackets(text):
    """判断括号串是否正确闭合。"""
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in _PAIRS:
            if not stack or stack.pop() != _PAIRS[ch]:
                return False
        else:
            return False
    return not stack
