"""
----------------------------------------------------
INTERFACE.PY - Interface graphique du Solitaire
----------------------------------------------------
"""

import tkinter as tk
from tkinter import messagebox
from game.jeu import Jeu
from game.carte import Carte
from exceptions import MouvementInvalideError, CarteCacheeError, AnnulationError

class SolitaireInterface:
    def __init__(self):
        # ------------------------------------------------
        # DIMENSIONS : seule chose à modifier = la taille d'une carte
        # ------------------------------------------------
        self.largeur = 130
        self.hauteur = 181

        self.marge = int(self.largeur * 0.15)                   # espace entre les cartes et les bords
        self.espacement = self.largeur + self.marge             # distance entre deux colonnes
        self.decalage_cachee = int(self.hauteur * 0.11)         # décalage des cartes face cachée
        self.decalage_visible = int(self.hauteur * 0.25)        # décalage des cartes face visible

        self.y_haut = self.marge                                # ligne du haut (pioche, talon, fondations)
        self.y_colonnes = self.y_haut + self.hauteur + self.marge   # ligne des colonnes

        self.width = self.marge + 7 * self.espacement           # 7 colonnes
        self.height = self.y_colonnes + self.hauteur * 3        # place pour de longues colonnes

        #création de la fenêtre principale
        self.root = tk.Tk()
        self.root.title("Solitaire Sophie et Viviane")
        self.root.configure(bg="#176B45")
        self.jeu = None     #création du jeu

        self.images = {}    #images conservées

        # Couleurs de l'interface
        self.vert = "#176B45"
        self.blanc = "#FFFFFF"
        self.jaune = "#FFE066"      #messages d'erreur

        self.dos_de_carte = self.charger_dos()      #None si l'image n'existe pas

        self.zones = [] # zones cliquables
        self.selection = None # en cours de glissement
        self.drag_items = [] # image temporaire qui suit la souris
        self.dernier = (0, 0)

        self.creer_interface()      #création de l'interface
        self.nouvelle_partie()      #lancement d'une nouvelle partie

    # ------------------------------------------------
    # CREATION DE L'INTERFACE
    # ------------------------------------------------
    def creer_interface(self):
        """
        Crée les différentes zones de l'interface.
        """
        titre = tk.Label(       #titre
            self.root,
            text="SOLITAIRE",
            font=("Arial", 20, "bold"),
            bg=self.vert,
            fg=self.blanc
        )
        titre.pack(pady=6)
        barre_boutons = tk.Frame(       #barre des boutons
            self.root,
            bg=self.vert
        )
        barre_boutons.pack(pady=4)
        tk.Button(      #bouton pour piocher
            barre_boutons,
            text="Piocher",
            width=15,
            command=self.piocher
        ).pack(side="left", padx=5)
        tk.Button(      #bouton pour recommencer
            barre_boutons,
            text="Nouvelle partie",
            width=15,
            command=self.nouvelle_partie
        ).pack(side="left", padx=5)
        tk.Button(      #bouton pour annuler le dernier coup
            barre_boutons,
            text="Annuler",
            width=15,
            command=self.annuler
        ).pack(side="left", padx=5)
        self.label_message = tk.Label(      #message d'information
            self.root,
            text="Glisse une carte pour commencer.",
            font=("Arial", 11),
            bg=self.vert,
            fg=self.blanc
        )
        self.label_message.pack(pady=4)

        self.canvas = tk.Canvas(        #le plateau centré
            self.root,
            width=self.width,
            height=self.height,
            bg=self.vert,
            highlightthickness=0
        )
        self.canvas.pack(pady=6)

        self.canvas.bind("<ButtonPress-1>", self.appui)
        self.canvas.bind("<B1-Motion>", self.glisser)
        self.canvas.bind("<ButtonRelease-1>", self.relacher)

    # ------------------------------------------------
    # MESSAGES
    # ------------------------------------------------
    def afficher_message(self, texte):
        self.label_message.config(text=texte, fg=self.blanc)

    def afficher_erreur(self, texte):
        self.label_message.config(text=texte, fg=self.jaune)

    # ------------------------------------------------
    # CHARGEMENT DES IMAGES
    # ------------------------------------------------
    def charger_image(self, chemin):
        """
        Charge une image et la conserve en mémoire.
        """
        if chemin not in self.images:
            self.images[chemin] = tk.PhotoImage(
                file=chemin
            )
        return self.images[chemin]

    def charger_dos(self):
        """
        Charge le dos des cartes (None si l'image est introuvable).
        """
        try:
            return self.charger_image("cartes/dos_de_carte.gif")
        except tk.TclError:
            return None

    def image(self, carte:Carte):
        """stocke img"""
        return self.charger_image(carte.get_nom_img())

    def afficher_dos(self, x, y):
        """
        Dessine le dos d'une carte (rectangle bleu si pas d'image).
        """
        if self.dos_de_carte is not None:
            self.canvas.create_image(x, y, image=self.dos_de_carte, anchor="nw")
        else:
            self.canvas.create_rectangle(x, y, x + self.largeur, y + self.hauteur, fill="navy", outline="white")

    # ------------------------------------------------
    # NOUVELLE PARTIE
    # ------------------------------------------------
    def nouvelle_partie(self):
        """
        Crée une nouvelle partie et distribue les cartes.
        """
        self.jeu = Jeu()
        self.jeu.creer_paquet()
        self.jeu.distribuer()
        self.selection = None
        self.drag_items = []
        self.afficher_message("Nouvelle partie ! Bonne chance.")
        self.dessiner()

    # ------------------------------------------------
    # PIOCHE
    # ------------------------------------------------
    def piocher(self):
        """
        Pioche jusqu'à trois cartes.
        """
        try:
            self.jeu.piocher()
            self.afficher_message("Tu as pioché des cartes.")
        except (MouvementInvalideError, CarteCacheeError) as e:
            self.afficher_erreur(str(e))
        self.dessiner()

    # ------------------------------------------------
    # ANNULER
    # ------------------------------------------------
    def annuler(self):
        """annuler un coup"""
        try:
            self.jeu.annuler()
            self.afficher_message("Coup annulé.")
        except AnnulationError as e:
            self.afficher_erreur(str(e))
        self.dessiner()

    # ------------------------------------------------
    # AFFICHAGE
    # ------------------------------------------------
    def dessiner(self):
        """affichage"""
        self.canvas.delete("all")
        self.zones = []
        # ------------- COLONNES -------------
        for i, colonne in enumerate(self.jeu.colonnes):
            x = self.marge + i * self.espacement
            y = self.y_colonnes
            for _ in range(colonne.cachees.taille()):
                self.afficher_dos(x, y)
                y += self.decalage_cachee
            for carte in colonne.cartes_visibles():
                self.canvas.create_image(x, y, image=self.image(carte), anchor="nw")
                self.zones.append((x, y, x + self.largeur, y + self.hauteur, i, carte))
                y += self.decalage_visible

        # ------------- TALON -------------
        x = self.marge + self.espacement
        y = self.y_haut
        self.canvas.create_rectangle(x, y, x + self.largeur, y + self.hauteur, outline="yellow")
        carte = self.jeu.talon.derniere()
        if carte is not None:
            self.canvas.create_image(x, y, image=self.image(carte), anchor="nw")

        # ------------- FONDATIONS -------------
        symboles = {"Coeur": "♥", "Carreau": "♦", "Trefle": "♣", "Pique": "♠"}
        for i, fondation in enumerate(self.jeu.fondations):
            x = self.marge + (6 - i) * self.espacement
            y = self.y_haut
            self.canvas.create_rectangle(x, y, x + self.largeur, y + self.hauteur, outline="white")
            carte = fondation.derniere()
            if carte is not None:
                self.canvas.create_image(x, y, image=self.image(carte), anchor="nw")
            else:       #fondation vide : on rappelle sa couleur
                self.canvas.create_text(x + self.largeur // 2, y + self.hauteur // 2,
                                        text=symboles[self.jeu.couleurs[i]],
                                        fill="white", font=("Arial", 48))

        # ------------- PIOCHE -------------
        x = self.marge
        y = self.y_haut

        if self.jeu.pioche.est_vide():
            self.canvas.create_rectangle(x, y, x + self.largeur, y + self.hauteur, outline="yellow")
        else:
            self.afficher_dos(x, y)
            self.canvas.create_text(x + self.largeur // 2, y + self.hauteur // 2, text=str(self.jeu.pioche.taille()),
                                    fill="white", font=("Arial", 20, "bold"))

    # ------------------------------------------------
    # GLISSER-DEPOSER
    # ------------------------------------------------
    def bien_place(self, event, x, y) -> bool:
        """True si le clic est dans un emplacement de carte"""
        return x <= event.x <= x + self.largeur and y <= event.y <= y + self.hauteur

    def appui(self, event):
        # --- clic sur la pioche ---
        if self.bien_place(event, self.marge, self.y_haut):
            self.piocher()
            return

        # --- clic sur le talon ---
        carte = self.jeu.talon.derniere()
        if carte is not None and self.bien_place(event, self.marge + self.espacement, self.y_haut):
            self.selection = ("talon", None, carte)
            self.dernier = (event.x, event.y)
            self.drag_items.append(self.canvas.create_image(self.marge + self.espacement, self.y_haut, image=self.image(carte), anchor="nw"))
            return

        # --- clic sur une colonne ---
        for x1, y1, x2, y2, i, carte in reversed(self.zones):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.selection = ("colonne", i, carte)
                self.dernier = (event.x, event.y)
                # prendre les cartes en dessous de celle selectionnée
                cartes = self.jeu.colonnes[i].cartes_visibles()
                suite = cartes[cartes.index(carte):]
                for k, c in enumerate(suite):
                    image = self.canvas.create_image(x1, y1 + k * self.decalage_visible, image=self.image(c), anchor="nw")
                    self.drag_items.append(image)
                return

    def glisser(self, event):
        dx = event.x - self.dernier[0]
        dy = event.y - self.dernier[1]
        for item in self.drag_items:
            self.canvas.move(item, dx, dy)
        self.dernier = (event.x, event.y)

    def relacher(self, event):
        if self.selection is None:
            return
        source, depart, carte = self.selection
        for item in self.drag_items:
            self.canvas.delete(item)
        self.drag_items = []
        self.selection = None

        pos = (event.x - self.marge) // self.espacement
        try:
            if event.y < self.y_colonnes:
                # --- dépôt dans les fondations ---
                if 0 <= 6 - pos <= 3:
                    indice = self.jeu.couleurs.index(carte.get_couleur())      #fondation de sa couleur
                    if source == "colonne":
                        derniere = self.jeu.colonnes[depart].derniere_visible()
                        if carte is not derniere:
                            raise MouvementInvalideError(
                                "Une seule carte à la fois sur une fondation")
                        self.jeu.deplacer_vers_fondation(depart, indice)
                    else:
                        self.jeu.deplacer_talon_vers_fondation(indice)
                    self.afficher_message("Carte déplacée vers la fondation.")
            else:
                # --- dépôt dans les colonnes ---
                arrivee = pos
                if 0 <= arrivee <= 6 and not (source == "colonne" and arrivee == depart):
                    if source == "colonne":
                        self.jeu.deplacer_vers_colonne(depart, carte, arrivee)
                    else:
                        self.jeu.deplacer_talon_vers_colonne(arrivee)
                    self.afficher_message("Déplacement effectué.")
        except (MouvementInvalideError, CarteCacheeError) as e:
            self.afficher_erreur(str(e))
        self.dessiner()
        self.verifier_victoire()

    # ------------------------------------------------
    # VICTOIRE
    # ------------------------------------------------
    def verifier_victoire(self):
        """
        Vérifie si la partie est gagnée.
        """
        if self.jeu.est_gagne():
            messagebox.showinfo(
                "Victoire !",
                "Félicitations ! Tu as gagné la partie !"
            )

    # ------------------------------------------------
    # LANCEMENT
    # ------------------------------------------------
    def lancer(self):
        """
        Lance la boucle principale de Tkinter.
        """
        self.root.mainloop()