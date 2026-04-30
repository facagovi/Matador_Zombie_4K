import random

# Onde os zumbis vão aparecer aleatoriamente
def spawn():
    lado = random.choice(["cima", "baixo", "esq", "dir"])

    if lado == "cima":
        x = random.randint(0, 800)
        y = -50
    elif lado == "baixo":
        x = random.randint(0, 800)
        y = 750
    elif lado == "esq":
        x = -50
        y = random.randint(0, 600)
    else:
        x = 950
        y = random.randint(0, 600)

    return x,y

# runners quebram o jogo e não vou ter tempo de consertar :(
def qual_zumbi():
    tipo = random.choice(["buxa","buxa","buxa","buxa","buxa", "zumbi","zumbi",])
    return tipo