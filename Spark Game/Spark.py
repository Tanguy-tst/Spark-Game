import pyxel
import random
from labgen import generer_labyrinthe #importaiton de ma fonction pour générer un labyrinth sous forme de liste de lsites

largeur_lab, hauteur_lab = 45, 11  # parametres du labyrinth que l'on veut générer
probabilite_suppression = 0.07

class spark: #classe jeu
    def __init__(self, long_fen, larg_fen):
        pyxel.init(long_fen, larg_fen, title="sparkl", quit_key=pyxel.KEY_ESCAPE, fps = 10, display_scale = 2)
        pyxel.load("Spark.pyxres")
        self.etat = 0         # 0 = menu actif / 1 = jeu actif
        self.menu = Menus()
        self.lab = generer_labyrinthe(largeur_lab, hauteur_lab, probabilite_suppression)
        self.zone = ((16 * (largeur_lab + 1) * 2 + 16) // (16 * hauteur_lab * 2 + 16)) # nombre de zone = longueur // hauteur
        self.niveau = 0 #nombre de labyrinth passé
        self.personnage = Personnage()
        self.map = Map(self.lab)
        self.spawn_ennemis()
        self.music_runing = False #variable booléenne pour que la musique ne s'active qu'une seul fois quand la partie est lancé
        pyxel.run(self.update,self.draw)

    def update(self): #réuni toutes les methodes update des classes de mon jeu + musique + teste pour savoir si on est dans un menu + test pour savoir si le jeu est finis
        self.musique()
        if self.personnage.fin == True:
            self.menu.etat = 2

        if self.menu.etat == 0 or self.menu.etat == 2:
            self.etat = 0
            pyxel.stop()
        else:
            self.etat = 1

        if self.etat == 1:

            self.ennemi_coords = []
            for ennemi in self.ennemis:             #boucle qui effectue la methode update pour tout les ennemis et repupere leurs coordonnées
                ennemi.update(self.lab, self.personnage.x, self.personnage.y)
                self.ennemi_coords.append(ennemi.coords)
            self.personnage.update(self.ennemi_coords, self.lab)
            self.map.update(self.personnage.zone, self.personnage.x, self.personnage.y)
            if self.personnage.prochain_niveau:
                self.niveau += 1
                self.lab = generer_labyrinthe(largeur_lab, hauteur_lab, probabilite_suppression)
                self.map.__init__(self.lab)
                self.spawn_ennemis()
        else:
            self.menu.update()
    def draw(self): #réuni toutes les methodes draw des classes du jeu + teste menu

        if self.etat == 1:

            self.map.draw()
            self.personnage.draw()
            for coeur in range(self.personnage.vie):
                pyxel.blt(coeur * 16, 0, 0, 160, 16, 16, 16, 0)

            pyxel.text(largeur_lab * 8 - 48, 8, f"Score : {self.niveau} ", 7)

            for ennemi in self.ennemis:
                ennemi.draw(self.map.zoom)
        else:
            self.menu.draw(self.niveau)

    def musique(self): #permet de jouer la musique apres le menu de depart et de la lancer en boucle qu'une seul fois
            if self.etat == 1:
                if not self.music_runing:
                    pyxel.playm(0,loop=True)
                    self.music_runing = True




    def spawn_ennemis(self): #fonction qui créer les ennemis du jeu en les mettant dans une liste d'objet, 1 ennemi pour chaque zone + on donne leur coordoné d'apparition au milieu de leur zone
        self.ennemis = []  # Crée une liste pour stocker les ennemis
        num = 1 #numéros de la zone ou spawn l'ennemi ( zone de la map/personnage = zone ennemi - 1 )
        for nombre_enm in range(self.zone):
            ennemi = Ennemi(nombre_enm * (hauteur_lab * 2 * 16) + (16 * hauteur_lab), (16 * hauteur_lab), num)
            self.ennemis.append(ennemi)
            num += 1


class Personnage: #classe personnage
    def __init__(self):
        self.vie = 3
        self.x = 16 #absice réel
        self.y = 16 * hauteur_lab #ordoné réel et affiché
        self.mobile = 0  # variable qui donne la direction quand le personnage bouge pour le mettre la bonne animation ( 0 = imobile / 1 = droite  /  2 = gauche / 3 = haut / 4 = bas)
        self.animation_frame = 0 #variable qui va servir d'alternance pour les phases du personage
        self.zone = 0 #zone de depart 0
        self.tempx = 16 #tempx = absice affiché sur l'écran
        self.prochain_niveau = False #deviens True que lorque le personnage est sur la case de sortie
        self.fin = False #deviens True quand le personage n'a plus de vie et sert a prevenir la classe jeu pour quelle lance


    def update(self,ennemi_coords, lab): #mise a jur coordonées ennemis + appel des autres methode de classe
        self.prochain_niveau = False
        self.ennemi_coords = ennemi_coords
        self.calcul_zone()
        self.deplacement(lab)
        self.mort()



    def calcul_zone(self): #calcul quand le personage change de zone et met a jour la zone et remet le personage a gauche de l'écran
        self.new_zone = self.x % ((16 * hauteur_lab * 2) + 16) #savoir quand on est a la limite d'une zone

        if self.new_zone == 0 and self.zone == (self.x / (16 * hauteur_lab * 2 + 16)) - 1: #calcul de zone actuel en fonction de si on rentrer ou on sort de la zone
            self.tempx = 0
            self.zone = int(self.x / (16 * hauteur_lab * 2 + 16))
        if self.tempx < 0:
            self.tempx = 16 * hauteur_lab * 2
            self.zone -= 1

    def deplacement(self, lab): #deplacement on donne le bayrinth pour l'utiliser ensuite dans la methode collision
        self.mobile = 0
        self.animation_frame = (self.animation_frame + 1) % 2  # alterance entre deux animations
        new_x = self.x  # new_x = variable intermediaire pour l'abcisse qui est changé a chaque touche appuyé, on viendra regarder ensuite dans la methode collison si la nouvelle abcisse voulu sont un mur ou non
        #...si oui la boucle update remetra par default new_x a l'abscisse actuel du personnage (self.x)
        new_y = self.y #pareil avec l'ordonné
        new_tempx = self.tempx #pareil avec l'abscice affiché

        if pyxel.btn(pyxel.KEY_D):
            new_x = self.x + 16
            new_tempx = self.tempx + 16
            self.mobile = 1
        elif pyxel.btn(pyxel.KEY_Q):
            new_x = self.x - 16
            new_tempx = self.tempx - 16
            self.mobile = 2
        elif pyxel.btn(pyxel.KEY_Z):
            new_y = self.y - 16
            self.mobile = 3
        elif pyxel.btn(pyxel.KEY_S):
            new_y = self.y + 16
            self.mobile = 4
        if not self.colision(new_x, new_y, lab): #teste collision
            self.tempx = new_tempx
            self.x = new_x
            self.y = new_y
        if self.x == 16 * largeur_lab * 2: #teste si on passe au prochain niveau
            self.x = 16
            self.y = 16 * hauteur_lab
            self.mobile = 0
            self.animation_frame = 0
            self.zone = 0
            self.tempx = 16
            self.prochain_niveau = True


    def colision(self, x,y, lab): #utilise le labyrinth et va transformer les coordonées du personage qui sont en pyxel en cellule de ma liste de liste
        #... la methode vient ensuite savoir si c'est un mur ou non pour retourner un bouleen
        cell_x = int(x // 16)
        cell_y = int(y // 16)

        current_cell_collision = lab[cell_y][cell_x] == 1

        return current_cell_collision

    def draw(self ): #on multipli labsice de la ou on l'on prend l'image par self.mobvile, et son ordonné par self.animation_frame pour avoir la bonne animation en fonction du mouvement
            pyxel.blt(self.tempx, self.y, 0, self.mobile*16, 16 + self.animation_frame * 16, 16, 16, 0)




    def mort(self): #test de mort (personage a les meme coord que un des ennemis) et cahgement de la vie et test de fin du jeu ( 0 vie)d
        for coords in self.ennemi_coords:
            if self.x == coords[0] and self.y == coords[1]:
                self.vie -= 1
                self.x = 16
                self.y = 16 * hauteur_lab
                self.mobile = 0
                self.animation_frame = 0
                self.zone = 0
                self.tempx = 16
        if self.vie == 0:
            self.fin = True





class Ennemi:

    def __init__(self,x,y, num): #comme pour le personnage + coord du personnage + direction et ancienne direction (back)
        #...+ variable mouvement qui fait que le personnage bouge une fois sur (x) images
        self.x = x
        self.y = y
        self.direction = 0
        self.animation_frame = 0
        self.back = 0
        self.x_pers = 0
        self.y_pers = 0
        self.mouvement = 2
        self.zone = int(num)




    def draw(self, zoom): #comme pour le personnage sauf que self.mobile est ici self.direction et que l'ennemi de s'affiche que si il es d ans un rayon de 3 cases c'est a dire (3*16 pixels)

        if self.x >= self.x_pers-48 and self.x <= self.x_pers+48 and self.y >= self.y_pers-48 and self.y <= self.y_pers+48:
            if zoom == 1:
                zoom = 0
            pyxel.blt(self.x + zoom, self.y, 0,(self.direction)*16 + 112, 16 + self.animation_frame * 16, 16, 16, 0)
        else:
            pyxel.blt(self.x + zoom, self.y, 0, 240, 48, 16, 16)


    def update(self, lab, x, y): #donne les coord de l'ennemi sous forme de tuple + utilise la maethode deplacement une fois sur de x= 2
        self.x_pers = x
        self.y_pers = y
        self.coords = (self.x, self.y)

        if self.mouvement == 0:
            self.mouvement = 2
            self.deplacement(lab)
        else:
            self.mouvement -= 1

    def deplacement(self,lab): #algortihm de deplacement : (4 direction : 1/-1/2/-2) L'ennemi si il est entouré de cases opposées dans le un des sens du "couloir" (horizontal vertical) j'usqu'à une intersection et un cul de sac
        #... si c'est un cul sac l'ennemi dait demi tour et si c'est une intersection il choisit une direction possible au hazard et qui n'est pas celle d'ou il vient (-self.direction)

        self.animation_frame = (self.animation_frame + 1) % 2  # animation avec 2 images
        new_x = self.x  # pour les colisions
        new_y = self.y

        collision_1 = self.colision(new_x + 16, new_y, lab)
        collision_2 = self.colision(new_x - 16, new_y, lab)
        collision_3 = self.colision(new_x, new_y + 16, lab)
        collision_4 = self.colision(new_x, new_y - 16, lab)
        dans_zone = new_x < self.zone * (16 * hauteur_lab * 2 + 16) and new_x > (self.zone - 1) * (16 * hauteur_lab * 2 + 16)


        if collision_1 and collision_2 and not collision_3 and not collision_4:
            if self.back == -2 or self.back == 2:
                self.direction = self.back
            else:
                self.direction = random.choice([-2, 2])
        elif collision_3 and collision_4 and not collision_1 and not collision_2 and dans_zone:
            if self.back == -1 or self.back == 1:
                    self.direction = self.back
            else:
                self.direction = random.choice([1, -1])
        else:
            nouvelles_directions_possibles = []
            direction_inverse = -1 * self.direction
            if not self.colision(new_x + 16, new_y, lab):
                nouvelles_directions_possibles.append(1)
            if not self.colision(new_x - 16, new_y, lab):
                nouvelles_directions_possibles.append(-1)
            if not self.colision(new_x, new_y + 16, lab):
                nouvelles_directions_possibles.append(-2)
            if not self.colision(new_x, new_y - 16, lab):
                nouvelles_directions_possibles.append(2)
            if self.direction in nouvelles_directions_possibles:
                nouvelles_directions_possibles.remove(self.direction)
            if self.direction == 0:
                self.direction = random.choice(nouvelles_directions_possibles)
            else:
                nouvelles_directions_possibles.remove(direction_inverse)
                if nouvelles_directions_possibles != []:
                    self.direction = random.choice(
                        nouvelles_directions_possibles)
                else:
                    self.direction = direction_inverse

        self.back = self.direction

        if self.direction == 1:  #1 = droite
            new_x = self.x + 16
        elif self.direction == -1:  #-1 = gauche
            new_x = self.x - 16
        if self.direction == 2:  #2 = haut
            new_y = self.y - 16
        elif self.direction == -2:  #-2 = bas
            new_y = self.y + 16
        if not self.colision(new_x, new_y, lab):
            self.x = new_x
            self.y = new_y

    def colision(self, x,y,lab):  #comme pour le personnage
        cell_x = int(x // 16)
        cell_y = int(y // 16)

        # Vérifier s'il y a un mur dans la case actuelle
        current_cell_collision = lab[cell_y][cell_x] == 1 or cell_x == 2 * largeur_lab

        return current_cell_collision


class Map : #classe de la Mape
    def __init__(self, lab): #renseignement datille lab + lab + zoom=(coef de décalage des textures par rapport à la zone du personage)
        self.largeur = largeur_lab
        self.hauteur = hauteur_lab
        self.lab = lab
        self.zoom = 1

    def draw(self):

        skin = 0 #permet d'alterner entre les diffrentes textures de mur ou chemin
        for y in range(self.hauteur * 2 + 1): #boucle qui genere le labyrinth graphiquement, toutes les cases son noires sauf celle qui entoure le personage dans un rayon de 3 cases
            # ... qui sont illuminés(skin different) en fonction de leur distance avec le personnage ( 1,2 ou 3) + multipli l'absice de la texture du chemin par sa valeur dans self.lab
            for x in range(self.largeur * 2 + 1):

                a = abs(x - self.x / 16)
                b = abs(y - self.y / 16)

                if a == 0 and b == 0:
                    lumi = 1
                elif a > b:
                    lumi = a
                else:
                    lumi = b

                if self.lab[y][x] == 1 and x >= self.x/16 - 3 and x <= self.x/16 + 3 and y <= self.y/16 +3 and y >= self.y/16 -3:
                    pyxel.blt(self.zoom + x * 16, y * 16, 0, (lumi-1)*3*16+skin*16, 0, 16, 16)
                    if skin +1 > 2:
                        skin = 0
                    else: skin +=1
                elif self.lab[y][x] == 0  and x >= self.x/16 - 3 and x <= self.x/16 + 3  and y <= self.y/16 +3 and y >= self.y/16 -3:
                    pyxel.blt(self.zoom + x * 16, y * 16, 0, 0, 16*(lumi+2), 16,16)  # x, y pr les corrodonnées de où on veut qe ça apparaisse, u et v c'est pr choisir d'ou on va chercher 'image 0 (pixel edit), w et h c'est pr la taille de l'image que prend à chaque fois (tjrs 16x16)
                elif self.lab[y][x] > 1  and x >= self.x/16 - 3 and x <= self.x/16 + 3  and y <= self.y/16 +3 and y >= self.y/16 -3:
                    pyxel.blt(self.zoom + x * 16, y * 16, 0, 16 * (self.lab[y][x] - 1), 16*(lumi+2), 16,16)  # x, y pr les corrodonnées de où on veut qe ça apparaisse, u et v c'est pr choisir d'ou on va chercher 'image 0 (pixel edit), w et h c'est pr la taille de l'image que prend à chaque fois (tjrs 16x16)
                else:
                    pyxel.blt(self.zoom + x * 16, y * 16, 0, 240, 48, 16, 16)

    def update(self, zone,x,y): #calcul du decalage(self.zoom)
        self.x = x
        self.y = y
        self.zone2 = int(zone)
        if self.zone2 != 0:
            self.zoom = (self.zone2)*(-hauteur_lab*2*16-16)
        else:
            self.zoom = 1

class Menus: #
    def __init__(self): #etat 0 = menu entrée / 1 = pas de menu / 2 = menu de fin
        self.etat = 0
    def update(self): #detection touche espace appuyé que sur le menu de derpart pour changer l'etat
        if self.etat == 0:
            if pyxel.btn(pyxel.KEY_SPACE):
                self.etat = 1

    def draw(self, niveau): #genereation graphique des deux menus
        self.niveau = niveau
        if self.etat == 0:
            pyxel.cls(1)
            pyxel.blt(62, 64, 2, 0, 0, 224, 16,0)
            pyxel.blt(135, 260, 2, 0, 16, 96, 48,0)
            pyxel.text(165, 274, "Commencer", 7)
            pyxel.text(120, 300,"Appuyez sur ESPACE pour commencer", 7)
            pyxel.text(10, 350, "Par: Tanguy & Romain & Chloe", 7)
            pyxel.text(300, 350, "Touches: zqsd", 7)
            pyxel.blt(50,124,1,0,0,248,120,0)
        elif self.etat == 2:
            pyxel.cls(5)
            pyxel.blt(100, 184, 1, 0, 176, 156, 32)
            pyxel.blt(138, 46, 1, 160, 128, 128, 144,0)

            pyxel.text(155, 250, f"Score final: {self.niveau} ", 7)



spark(16 * hauteur_lab * 2+16, 16 * hauteur_lab * 2+16) #création d'une "partie"(objet de classe Spark)
