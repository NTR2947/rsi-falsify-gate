def parse_kv(text):
    """解析 'k=v,k2=v2' 格式为字典，忽略空段并去除首尾空白。"""
    result = {}
    for part in text.split(","):
        if not part.strip():
            continue
        key, value = part.split("=", 1)
        result[key.strip()] = value.strip()
    return result
