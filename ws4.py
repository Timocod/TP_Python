texte = """ Être ou ne pas être : telle est la question.
Y a-t-il plus de noblesse d’âme à subir
Les flèches et les coups d’une fortune outrageuse,
Ou à prendre les armes contre une mer de troubles
Et, par une révolte, les apaiser ? Mourir, dormir ;
Rien de plus ; et dire que par ce sommeil nous mettons fin
Aux maux du cœur et aux mille chocs naturels
Qui sont l’héritage de la chair : c’est un dénouement
Qu’on doit souhaiter avec ferveur."""

laregeur_max = 40
barre = " ■ " * laregeur_max

frequences = {}
for caractere in texte.lower():
    if caractere.isalpha():
        frequences[caractere] = frequences.get(caractere, 0) + 1

choix = input("Tri par (f)réquence ou (a)lphabétique ? ")

if choix == "a":
    lettres = sorted(frequences)
else:
    lettres = sorted(frequences, key=frequences.get, reverse=True)

maximum = max(frequences.values())

for lettre in lettres:
    longueur = max(1, round(frequences[lettre] / maximum * laregeur_max))
    print(f"{lettre} {barre[:longueur]} {frequences[lettre]}")