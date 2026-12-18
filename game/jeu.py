"""
----------------------------------------------------
JEU.PY - Mise en place + pioche
----------------------------------------------------

Jeu (version 0)
Auteur : Sophie
Date : 13/12/2026
Le fichier Jeu permet de créer et
de gérer le jeu Solitaire
Entrée : 52 cartes avec leurs valeurs et leurs couleurs/fondations
Résultat : paquet de 52 cartes mélangées et à être distribué

----------
Auteur : Viviane 
Date : 23/11/2026
Commentaires :
- J'ai fusionné creer paquet et melanger 
"""

from game.carte import Carte     # importation de la classe Carte
from fonctions.pile import Pile       # importation de la classe Pile
from game.colonne import Colonne # importation de la classe Colonne
import random               # module le mélange de carte
from game.talon import Talon         # importation de la classe Talon
from game.fondation import Fondation # importation de la classe Fondation
from fonctions.file import File     # importation de la classe File
from verification import Verif      # importation de la classe Verif
from game.action import Action      # importation de la classe Action
from exceptions import MouvementInvalideError, CarteCacheeError, AnnulationError

class Jeu:
    def __init__(self):
        self.valeurs = ["As", "2", "3", "4", "5", "6", "7", "8", "9", "10", "Valet", "Dame", "Roi"]
        self.couleurs = ["Coeur", "Carreau", "Trefle", "Pique"]
        self.pioche = Pile()
        self.colonnes = [Colonne() for _ in range(7)]
        self.talon = Talon()
        self.fondations = [Fondation() for _ in range(4)]
        self.verification = Verif(self)
        self.historique = Pile()

    def creer_paquet(self):
        """
        Creer les 52 cartes du jeu et melange le jeu
        """
        paquet = []
        for valeur in self.valeurs:      # choisi une valeur
            for couleur in self.couleurs:      # parcourt les 4 couleurs
                # crée un nouvel objet carte et l'ajoute à paquet
                paquet.append(Carte(str(valeur), str(couleur)))

        random.shuffle(paquet)
        for carte in paquet:
            # crée un nouvel objet carte et l'ajoute à pioche
            self.pioche.empiler(carte)

    def distribuer(self):
        """
        Distribue les cartes dans differents colonnes
        """
        for i in range(7):
            col = self.colonnes[i]
            for _ in range(i): #i : nb de cartes cachees
                col.ajouter_cachee(self.pioche.depiler())
            carte = self.pioche.depiler()
            carte.set_etat(True)
            col.ajouter_visible(carte) #derniere carte visible

    def retourner_talon(self):
        """
        Remet les cartes du talon dans la pioche
        """
        # pile temporaire pour inversé ordre carte
        p = Pile()
        while not self.talon.est_vide():    #enlever du talon et go pile temp
            p.empiler(self.talon.retirer_premiere())
        while not p.est_vide():     #replace les cartes dans la pioche
            carte = p.depiler()
            carte.set_etat(False)   #retourne les cartes face cachée
            self.pioche.empiler(carte)      #ajoute la carte dans la pioche
        
    def piocher(self):
        """
        Pioche jusqu'à trois cartes et les ajoute au talon
        """
        # si pioche vide alors talon dans la pioche
        if self.pioche.est_vide():
            # vérifie que le talon contient des cartes
            if not self.talon.est_vide():
                self.retourner_talon()
                self.enregistrer_action("retourner_talon", None)
            return
        nb = 0
        for _ in range(3):      #3 cartes max
            # arrête si pioche vide
            if self.pioche.est_vide():
                break
            carte = self.pioche.depiler()   #retire une carte de la pioche
            carte.set_etat(True)    #retourne la carte face visible
            self.talon.ajouter(carte)   #ajoute la carte au talon
            nb += 1
        self.enregistrer_action("pioche", None, None, nb)

    def deplacer_vers_fondation(self, indice_colonne, indice_fondation):
        """
        Déplace la dernière carte visible d'une colonne vers une fondation
        """
        colonne = self.colonnes[indice_colonne]     #récupère la colonne choisie
        fondation = self.fondations[indice_fondation]       #récupère la fondation choisie
        # vérifie que la colonne contient au moins une carte visible
        if colonne.visibles.est_vide():
            return MouvementInvalideError("Cette colonne n'a aucune carte visible")
        carte = colonne.derniere_visible()
        #vérifie si le déplacement vers la fondation est autorisé
        if not self.verification.peut_ajouter_fondation(carte, indice_fondation):
            raise MouvementInvalideError("Cette carte ne peut pas aller sur cette fondation")
        suite = colonne.retirer_suite(carte)    #retire la carte de la colonne
        fondation.ajouter(suite.defiler())      #ajoute la carte à la fondation
        carte_retournee = colonne.retourner_si_besoin()   #retourne une carte cachée si la colonne est vide
        self.enregistrer_action(
            "colonne_fondation",
            carte,
            indice_colonne,
            indice_fondation,
            carte_retournee
        )

    def deplacer_talon_vers_fondation(self, indice_fondation):
        """
        Déplace la dernière carte du talon vers une fondation
        """
        if self.talon.est_vide():   #vérifie que le talon contient une carte
            raise MouvementInvalideError("Le talon est vide")
        fondation = self.fondations[indice_fondation]   #récupère la fondation choisie
        carte = self.talon.derniere()   #récupère la dernière carte du talon sans la retirer
        # vérifie si la carte peut rejoindre cette fondation
        if not self.verification.peut_ajouter_fondation(carte, indice_fondation):
            raise MouvementInvalideError("Cette carte ne peut pas aller sur cette fondation")
        carte = self.talon.retirer_derniere()   #retire la carte du talon
        fondation.ajouter(carte)    #ajoute la carte à la fondation
        self.enregistrer_action(
            "talon_fondation",
            carte,
            "talon",
            indice_fondation
        )

    def deplacer_vers_colonne(self, indice_depart, carte, indice_arrivee):
        """
        Déplace une carte ou une suite de cartes entre deux colonnes
        """
        if not carte.est_visible():
            raise CarteCacheeError("Cette carte est face cachée")
        if indice_depart == indice_arrivee:
            raise MouvementInvalideError("Choisis une autre colonne")
        depart = self.colonnes[indice_depart]
        arrivee = self.colonnes[indice_arrivee]
        if not self.verification.peut_deplacer_vers_colonne(carte, indice_arrivee):
            raise MouvementInvalideError("Il faut une valeur juste en dessous et une couleur opposée")
        # retire la carte choisie et toutes les cartes situées après elle
        suite = depart.retirer_suite(carte)
        while not suite.est_vide():     #carte un à un vers colonne d'arriver
            carte_deplacee = suite.defiler()
            arrivee.ajouter_visible(carte_deplacee)
        #retourne une carte caché si nécessaire
        carte_retournee = depart.retourner_si_besoin()
        self.enregistrer_action(
            "colonne_colonne",
            carte,
            indice_depart,
            indice_arrivee,
            carte_retournee
        )

    def deplacer_talon_vers_colonne(self, indice_colonne):
        """
        Déplace la dernière carte du talon vers une colonne
        """
        if self.talon.est_vide():
            raise MouvementInvalideError("Le talon est vide")
        colonne = self.colonnes[indice_colonne]
        carte = self.talon.derniere()
        if not self.verification.peut_deplacer_vers_colonne(carte, indice_colonne):      #vérifie si le déplacement est autorisé
            raise MouvementInvalideError("Il faut une valeur juste en dessous et une couleur opposée")
        carte = self.talon.retirer_derniere()
        colonne.ajouter_visible(carte)
        #enregistrer le mouvement dans l'historique
        self.enregistrer_action(
            "talon_colonne",
            carte,
            "talon",
            indice_colonne
        )

    def enregistrer_action(self, type_action, carte, depart=None, arrivee=None, carte_retournee=None):
        """
        Enregistre un déplacement dans l'historique.
        """
        action = Action(type_action, carte, depart, arrivee, carte_retournee)
        self.historique.empiler(action)

    def est_gagne(self):
        """
        Vérifie si les quatre fondations contiennent
        chacune treize cartes.
        """
        for fondation in self.fondations:
            if fondation.taille() != 13:
                return False
        return True

    def annuler(self):
        """
        Annule le dernier coup 
        """
        if self.historique.est_vide():
            raise AnnulationError("Aucun coup à annuler ):")

        action:Action = self.historique.depiler()
        carte = action.carte

        if action.type_action == "colonne_colonne":
            depart = self.colonnes[action.depart]
            arrivee = self.colonnes[action.arrivee]
            suite = arrivee.retirer_suite(carte) 
            if action.carte_retournee is not None:
                depart.recacher_derniere()      
            while not suite.est_vide():
                depart.ajouter_visible(suite.defiler())

        elif action.type_action == "colonne_fondation":
            depart = self.colonnes[action.depart]
            fondation = self.fondations[action.arrivee]
            carte = fondation.retirer_derniere()
            if action.carte_retournee is not None:
                depart.recacher_derniere()
            depart.ajouter_visible(carte)

        elif action.type_action == "talon_colonne":
            arrivee = self.colonnes[action.arrivee]
            arrivee.retirer_suite(carte)                
            self.talon.ajouter(carte)

        elif action.type_action == "talon_fondation":
            fondation = self.fondations[action.arrivee]
            carte = fondation.retirer_derniere()
            self.talon.ajouter(carte)

        elif action.type_action == "pioche":
            for _ in range(action.arrivee):
                carte = self.talon.retirer_derniere()
                carte.set_etat(False)
                self.pioche.empiler(carte)

        elif action.type_action == "retourner_talon":
            while not self.pioche.est_vide():
                carte = self.pioche.depiler()
                carte.set_etat(True)
                self.talon.ajouter(carte)