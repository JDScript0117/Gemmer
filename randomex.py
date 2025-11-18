import random

def randomChoice(items: list[tuple[str, float]]) -> str:
    value = random.random()
    for item in items:
        if value < item[1]:
            return item[0]
        value -= item[1]
    return ""