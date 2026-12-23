def is_palindrome(text):
    """忽略大小写与非字母数字字符判断回文。"""
    chars = [c.lower() for c in text if c.isalnum()]
    return chars == chars[::-1]
