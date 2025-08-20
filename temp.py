import re
import json

def _extract_json(text: str) -> str:
    """
    提取第一个完整的 JSON 对象字符串（支持嵌套）
    """
    # 消除所有换行符
    text = text.replace('\n', '')
    start = text.find('{')
    if start == -1:
        return ""
    stack = []
    for i in range(start, len(text)):
        if text[i] == '{':
            stack.append('{')
        elif text[i] == '}':
            stack.pop()
            if not stack:
                return text[start:i+1]
    return ""


text = """
{"explanation": "The Lorentz factor is a measure of how much time and space are dilated for an object moving at a high velocity. In this case, we want to find the Lorentz factor that will allow two-thirds of the particles to reach the detector inner walls. To do this, we can use the formula for the Lorentz factor, which is given by:

γ = 1 / sqrt(1 - v^2/c^2)

where γ is the Lorentz factor, v is the velocity of the particles, and c is the speed of light. We know that one-third of the particles reach the detector inner walls, so we can use this information to find the velocity of the particles. We can then use this velocity to find the Lorentz factor that will allow two-thirds of the particles to reach the detector inner walls. Using the formula for the Lorentz factor, we find that the Lorentz factor required is approximately 54.", "answer": "A"}

"""
text = _extract_json(text)
json.loads(text)


print(_extract_json(text))