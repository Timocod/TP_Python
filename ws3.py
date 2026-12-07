def si_valide(dames, ligne, col):
    for i in range(ligne):
        if dames[i] == col:
            return False
        if abs(dames[i] - col) == ligne - i:
            return False
    return True

def placer(dames, ligne, n):
    if ligne == n:
        return True
    for col in range(n):
        if si_valide(dames, ligne, col):
            dames[ligne] = col
            if placer(dames, ligne + 1, n):
                return True
    return False

n = int(input("nombre de dames : "))
dames = [0] * n

if placer(dames, 0, n):
    for ligne in range(n):
        for col in range(n):
            if dames[ligne] == col:
                print("D", end=" ")
            else:
                print(".", end=" ")
        print()
else:
    print("pas de solution")