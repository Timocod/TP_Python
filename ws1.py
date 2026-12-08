import random

MIN, MAX = 1, 100
secret = random.randint(MIN, MAX)
essais = 0

print(f"J'ai choisi un nombre entre {MIN} et {MAX}. Devinez lequel !")

while True:
    try:
        proposition = int(input("Entrez votre nombre : "))
    except ValueError:
        print("Il faut entrer un nombre entier.")
        continue

    if proposition < MIN or proposition > MAX:
        print(f"Votre proposition doit être entre {MIN} et {MAX}.")
        continue

    essais += 1
    difference = abs(proposition - secret)

    if difference == 0:
        break
    elif difference < 2:
        print("Tu brûles")
    elif difference < 5:
        print("Tu chauffes")
    elif difference < 10:
        print("Tu es tiède")
    elif difference < 20:
        print("Tu refroidis")
    elif difference < 50:
        print("Tu es froid")
    else:
        print("Tu gèles")

print(f"Bravo ! Vous avez trouvé le nombre secret {secret} en {essais} essais.")



