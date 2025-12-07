import random

def generer_labyrinthe(largeur, hauteur, probabilite_suppression): #fonction qui genere un labyrinth sous forme de lsite de liste ou 1 = mur et 0 + 2 à 15 pour un chemins
    # Crée une grille remplie de murs (1 représente un mur)
    labyrinthe = [[1] * (largeur * 2 + 1) for _ in range(hauteur * 2 + 1)]

    # Position de l'entrée et de la sortie
    entree = (1, hauteur)
    sortie = (largeur * 2, hauteur)

    # La case d'entrée est un chemin (0 représente un chemin)
    labyrinthe[entree[1]][entree[0]] = 0
    # La case de sortie est un chemin
    labyrinthe[sortie[1]][sortie[0]] = 0

    stack = [(entree[0], entree[1], entree[0], entree[1])]  # Utilisé pour l'algorithme de génération de labyrinthe

    while stack:
        x, y, _, _ = stack[-1]
        # Liste des voisins potentiels
        voisins = [(x + dx, y + dy) for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]]
        # Sélectionne les voisins non visités
        voisins_non_visites = [(nx, ny) for nx, ny in voisins if
                               0 <= nx < largeur * 2 + 1 and 0 <= ny < hauteur * 2 + 1 and labyrinthe[ny][nx] == 1]

        if voisins_non_visites:
            # Choix aléatoire d'un voisin
            nx, ny = random.choice(voisins_non_visites)
            # Marque le chemin
            labyrinthe[ny][nx] = 0
            # Casse le mur entre les deux cases
            labyrinthe[(y + ny) // 2][(x + nx) // 2] = 0
            stack.append((nx, ny, x, y))
        else:
            stack.pop()

    # Suppression de certains murs avec une probabilité (sauf les angles)
    for y in range(1, len(labyrinthe) - 1):
        for x in range(1, len(labyrinthe[0]) - 1):
            if (
                labyrinthe[y][x] == 1
                and 0 < x < len(labyrinthe[0]) - 1
                and 0 < y < len(labyrinthe) - 1
                and (
                    (labyrinthe[y][x-1] + labyrinthe[y][x+1] + labyrinthe[y-1][x] + labyrinthe[y+1][x]) == 2
                    and ((labyrinthe[y][x-1] and labyrinthe[y][x+1]) or (labyrinthe[y-1][x] and labyrinthe[y+1][x]))
                )
            ):
                if random.random() < probabilite_suppression:
                    labyrinthe[y][x] = 0
        for z in range(largeur//hauteur):
            labyrinthe[hauteur//2][z*hauteur+hauteur//2] = 0

    transformer_chemins(labyrinthe)

    return labyrinthe


def transformer_chemins(labyrinthe): #fonction qui detecte la forme des chemin  et leur attribu un numéro qui correspond a leur forme ( ce numero seras utilisé pour les afficher)
    for y in range(1, len(labyrinthe) - 1):
        for x in range(1, len(labyrinthe[0]) - 1):
            if labyrinthe[y][x] == 0:
                if (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 2
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 3
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 4
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 5
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 6
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 7
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 8
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 9
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 10
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 11
                elif (labyrinthe[y][x-1] != 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 12
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] != 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 13
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] == 1 and labyrinthe[y+1][x] != 1):
                    labyrinthe[y][x] = 14
                elif (labyrinthe[y][x-1] == 1 and labyrinthe[y][x+1] == 1 and labyrinthe[y-1][x] != 1 and labyrinthe[y+1][x] == 1):
                    labyrinthe[y][x] = 15



