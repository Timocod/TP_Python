def recherche_dichotomique(tableau,valeur):
    gauche = 0
    droite = len(tableau) - 1
    
    while gauche <= droite:
        milieu = (gauche + droite) // 2
        if tableau[milieu] == valeur:
            return milieu
        elif tableau[milieu] < valeur:
            gauche = milieu + 1
        else:
            droite = milieu - 1
            
    return -1
tableau = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
tableau_trie = sorted(tableau)
print(f"Tableau trié :", tableau_trie)
try:
    valeur = int(input("Entrez la valeur à rechercher : "))
except ValueError:
    print("Il faut entrer un nombre entier.")
    exit()
else:
    position = recherche_dichotomique(tableau_trie, valeur)

    if position == -1:
        print(f"{valeur} n'est pas dans le tableau.")
    else:
        print(f"{valeur} trouvé à l'indice {position} du tableau trié.")