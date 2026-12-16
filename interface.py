"""
----------------------------------------------------
INTERFACE.PY - Interface graphique du Solitaire
----------------------------------------------------
"""

import tkinter as tk
from tkinter import messagebox
from game.jeu import Jeu

class SolitaireInterface:
    def __init__(self):
        #création de la fenêtre principale
        self.root = tk.Tk()
        self.root.title("Solitaire")
        self.root.geometry("1250x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg="#176B45")
        self.jeu = None     #création du jeu
    
        self.images = {}    #images conservées
        self.fond_carte = self.charger_image("cartes/fond_carte.gif")
        self.selection = None   #carte actuellement sélectionnée

        # Couleurs de l'interface
        self.vert = "#176B45"
        self.blanc = "#FFFFFF"
        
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
            font=("Arial", 26, "bold"),
            bg=self.vert,
            fg=self.blanc
        )
        titre.pack(pady=12)
        barre_boutons = tk.Frame(       #barre des boutons
            self.root,
            bg=self.vert
        )
        barre_boutons.pack(pady=8)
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
        tk.Button(      #bouton pour désélectionner une carte
            barre_boutons,
            text="Désélectionner",
            width=15,
            command=self.deselectionner
        ).pack(side="left", padx=5)
        self.label_message = tk.Label(      #message d'information
            self.root,
            text="Sélectionne une carte pour commencer.",
            font=("Arial", 11),
            bg=self.vert,
            fg=self.blanc
        )
        self.label_message.pack(pady=5)
        zone_haute = tk.Frame(      #en haut: pioche, talon et fondations
            self.root,
            bg=self.vert
        )
        zone_haute.pack(pady=15)
        self.frame_pioche = tk.Frame(       #pioche
            zone_haute,
            bg=self.vert
        )
        self.frame_pioche.pack(side="left", padx=8)
        self.label_pioche = tk.Label(
            self.frame_pioche,
            image=self.fond_carte,
            text="PIOCHE",
            compound="center",
            bg=self.vert,
            fg=self.blanc,
            borderwidth=0
        )
        self.label_pioche.pack()
        self.label_pioche.bind(
            "<Button-1>",
            lambda event: self.piocher()
        )
        self.frame_talon = tk.Frame(        #talon
            zone_haute,
            bg=self.vert
        )
        self.frame_talon.pack(side="left", padx=8)
        self.label_talon = tk.Label(
            self.frame_talon,
            image=self.fond_carte,
            text="TALON",
            compound="center",
            bg=self.vert,
            fg="black",
            borderwidth=0
        )
        self.label_talon.pack()
        self.label_talon.bind(
            "<Button-1>",
            lambda event: self.selectionner_talon()
        )
        tk.Label(                           #espacement
            zone_haute,
            text="",
            width=5,
            bg=self.vert
        ).pack(side="left")
        self.frames_fondations = []         #fondations
        for i in range(4):
            frame = tk.Frame(
                zone_haute,
                bg=self.vert
            )
            frame.pack(side="left", padx=7)
            self.frames_fondations.append(frame)

        self.zone_colonnes = tk.Frame(      #le reste: colonnes
            self.root,
            bg=self.vert
        )
        self.zone_colonnes.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=15
        )
        self.frames_colonnes = []
        self.fonds_colonnes = []
        for i in range(7):
            frame = tk.Frame(
                self.zone_colonnes,
                bg=self.vert,
                width=140,
                height=480
            )
            frame.pack(
                side="left",
                padx=3,
                anchor="n"
            )
            frame.pack_propagate(False)
            fond = tk.Label(
                frame,
                image=self.fond_carte,
                bg=self.vert,
                borderwidth=0
            )
            fond.place(x=5, y=0)
            fond.bind(
                "<Button-1>",
                lambda event, indice=i:
                self.deplacer_vers_colonne(indice)
            )
            self.fonds_colonnes.append(fond)
            frame.bind(                         #clic sur une colonne vide
                "<Button-1>",
                lambda event, indice=i:
                self.deplacer_vers_colonne(indice)
            )
            self.frames_colonnes.append(frame)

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

    def afficher_carte(self, parent, carte, x, y, commande=None):
        """
        Affiche une carte à une position donnée.
        """
        if not carte.est_visible():                 #carte cachée
            image = self.charger_image("cartes/dos_de_carte.gif")
            label = tk.Label(
                parent,
                image=image,
                bg=self.vert,
                borderwidth=0
            )
        else:
            chemin = carte.get_nom_img()            #récupération du chemin de l'image
            image = self.charger_image(chemin)      #chargement de l'image
            label = tk.Label(
                parent,
                image=image,
                bg=self.vert,
                borderwidth=0
            )
        label.place(x=x, y=y)           #position de la carte
        if commande is not None:        #associer une action au clic
            label.bind(
                "<Button-1>",
                commande
            )
        return label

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
        self.label_message.config(
            text="Nouvelle partie ! Bonne chance."
        )
        self.actualiser_interface()

    # ------------------------------------------------
    # PIOCHE
    # ------------------------------------------------
    def piocher(self):
        """
        Pioche jusqu'à trois cartes.
        """
        try:
            self.jeu.piocher()
            self.selection = None
            self.label_message.config(
                text="Tu as pioché des cartes."
            )
            self.actualiser_interface()
        except Exception as erreur:
            messagebox.showerror(
                "Erreur",
                str(erreur)
            )

    # ------------------------------------------------
    # SELECTION DES CARTES
    # ------------------------------------------------
    def selectionner_carte_colonne(self, indice, carte):
        """
        Sélectionne une carte dans une colonne.
        """
        if self.selection is not None:
            self.deplacer_vers_colonne(indice)
            return
        if not carte.est_visible():     #vérifie que la carte est visible
            self.label_message.config(
                text="Cette carte est cachée."
            )
            return
        self.selection = (
            "colonne",
            indice,
            carte
        )
        self.label_message.config(
            text=f"Carte sélectionnée : {carte}"
        )
        self.actualiser_interface()

    def selectionner_talon(self):
        """
        Sélectionne la dernière carte du talon.
        """
        if self.jeu.talon.est_vide():
            self.label_message.config(
                text="Le talon est vide."
            )
            return
        carte = self.jeu.talon.derniere()
        self.selection = (
            "talon",
            None,
            carte
        )
        self.label_message.config(
            text=f"Carte sélectionnée : {carte}"
        )
        self.actualiser_interface()

    def deselectionner(self):
        """
        Annule la sélection actuelle.
        """
        self.selection = None
        self.label_message.config(
            text="Sélection annulée."
        )
        self.actualiser_interface()

    # ------------------------------------------------
    # DEPLACEMENT VERS UNE COLONNE
    # ------------------------------------------------
    def deplacer_vers_colonne(self, indice_arrivee):
        """
        Déplace la carte sélectionnée vers une colonne.
        """
        if self.selection is None:
            return
        type_depart, indice_depart, carte = self.selection
        try:
            if type_depart == "talon":
                self.jeu.deplacer_talon_vers_colonne(
                    indice_arrivee
                )
            elif type_depart == "colonne":
                self.jeu.deplacer_vers_colonne(
                    indice_depart,
                    carte,
                    indice_arrivee
                )
            self.selection = None
            self.label_message.config(
                text="Déplacement effectué."
            )
            self.actualiser_interface()
            self.verifier_victoire()
        except Exception as erreur:
            self.label_message.config(
                text=str(erreur)
            )

    # ------------------------------------------------
    # DEPLACEMENT VERS UNE FONDATION
    # ------------------------------------------------
    def deplacer_vers_fondation(self, indice_fondation):
        """
        Déplace la carte sélectionnée vers une fondation.
        """
        if self.selection is None:
            return
        type_depart, indice_depart, carte = self.selection
        try:
            if type_depart == "talon":
                self.jeu.deplacer_talon_vers_fondation(
                    indice_fondation
                )
            elif type_depart == "colonne":
                if carte is not self.jeu.colonnes[      #une seule carte peut rejoindre une fondation
                    indice_depart
                ].derniere_visible():
                    raise ValueError(
                        "Seule la dernière carte visible "
                        "peut rejoindre une fondation."
                    )
                self.jeu.deplacer_vers_fondation(
                    indice_depart,
                    indice_fondation
                )
            self.selection = None
            self.label_message.config(
                text="Carte déplacée vers la fondation."
            )
            self.actualiser_interface()
            self.verifier_victoire()
        except Exception as erreur:
            self.label_message.config(
                text=str(erreur)
            )

    # ------------------------------------------------
    # AFFICHAGE DE LA PIOCHE ET DU TALON
    # ------------------------------------------------
    def actualiser_pioche_talon(self):
        """
        Actualise l'affichage de la pioche et du talon.
        """
        for widget in self.frame_pioche.winfo_children():   #affichage de la pioche
            widget.destroy()
        if self.jeu.pioche.est_vide():
            self.label_pioche = tk.Label(
                self.frame_pioche,
                image=self.fond_carte,
                text="PIOCHE\nVide",
                compound="center",
                bg=self.vert,
                borderwidth=0
            )
        else:
            self.label_pioche = tk.Label(
                self.frame_pioche,
                image=self.charger_image("cartes/dos_de_carte.gif"),
                bg=self.vert,
                borderwidth=0
            )
        self.label_pioche.pack()
        self.label_pioche.bind(
            "<Button-1>",
            lambda event: self.piocher()
        )
        for widget in self.frame_talon.winfo_children():    #affichage du talon
            widget.destroy()
        if self.jeu.talon.est_vide():
            self.label_talon = tk.Label(
                self.frame_talon,
                image=self.fond_carte,
                text="TALON",
                compound="center",
                bg=self.vert,
                borderwidth=0
            )
        else:
            carte = self.jeu.talon.derniere()
            chemin = carte.get_nom_img()
            image = self.charger_image(chemin)
            self.label_talon = tk.Label(
                self.frame_talon,
                image=image,
                bg=self.vert
            )
        self.label_talon.pack()
        self.label_talon.bind(
            "<Button-1>",
            lambda event: self.selectionner_talon()
        )

    # ------------------------------------------------
    # AFFICHAGE DES FONDATIONS
    # ------------------------------------------------
    def actualiser_fondations(self):
        """
        Actualise l'affichage des quatre fondations.
        """
        for i in range(4):
            frame = self.frames_fondations[i]
            for widget in frame.winfo_children():
                widget.destroy()
            fondation = self.jeu.fondations[i]
            if fondation.est_vide():
                label = tk.Label(
                    frame,
                    image=self.fond_carte,
                    text="FONDATION",
                    compound="center",
                    bg=self.vert,
                    fg="black",
                    borderwidth=0
                )
            else:
                carte = fondation.derniere()
                image = self.charger_image(
                    carte.get_nom_img()
                )
                label = tk.Label(
                    frame,
                    image=image,
                    bg=self.vert
                )
            label.pack()
            label.bind(
                "<Button-1>",
                lambda event, indice=i:
                self.deplacer_vers_fondation(indice)
            )

    # ------------------------------------------------
    # AFFICHAGE DES COLONNES
    # ------------------------------------------------
    def actualiser_colonnes(self):
        """
        Actualise les sept colonnes.
        """
        for i in range(7):
            frame = self.frames_colonnes[i]
            for widget in frame.winfo_children():       #suppression de l'ancien affichage
                if widget is not self.fonds_colonnes[i]:
                    widget.destroy()
            colonne = self.jeu.colonnes[i]
            cartes_cachees = colonne.cachees.elements()
            cartes_visibles = colonne.visibles.elements()
            position_y = 0
            for carte in cartes_cachees:       #affichage des cartes cachées
                self.afficher_carte(
                    frame,
                    carte,
                    5,
                    position_y
                )
                position_y += 22
            for carte in cartes_visibles:       #affichage des cartes visibles
                self.afficher_carte(
                    frame,
                    carte,
                    5,
                    position_y,
                    lambda event, indice=i, c=carte:
                    self.selectionner_carte_colonne(
                        indice,
                        c
                    )
                )
                position_y += 28
            frame.bind(     #clic sur la zone vide de la colonne
                "<Button-1>",
                lambda event, indice=i:
                self.deplacer_vers_colonne(indice)
            )

    # ------------------------------------------------
    # ACTUALISATION GENERALE
    # ------------------------------------------------
    def actualiser_interface(self):
        """
        Actualise toutes les zones de l'interface.
        """
        self.actualiser_pioche_talon()
        self.actualiser_fondations()
        self.actualiser_colonnes()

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