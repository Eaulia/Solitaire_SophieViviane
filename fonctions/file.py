"""
File (version 0)
Auteur : Le cours pptx/M.Rossier
Date : 13/12/2026
Le fichier File du cours
Entrée : élément à enfiler avec la fonction enfiler()
Résultat : file contenant les éléments ajoutés, consultés ou retirés
"""

from exceptions import FileVideError    # exception pour défiler une pile vide
from fonctions.pile import Pile

class File:
    def __init__(self) -> None:
        self.entree = Pile()
        self.sorties = Pile()
    
    def est_vide(self):
        return self.entree.est_vide() and self.sorties.est_vide()

    def enfiler(self, val):
        self.entree.empiler(val)

    def taille(self):
        return self.entree.taille() + self.sorties.taille()

    def defiler(self):
        if self.est_vide():
            raise FileVideError("La file est vide")
        if self.sorties.est_vide():
            while not self.entree.est_vide():
                self.sorties.empiler(self.entree.depiler())
        return self.sorties.depiler()

    def tete(self):
        if self.est_vide():
            raise FileVideError("La file est vide")
        if self.sorties.est_vide():
            while not self.entree.est_vide():
                self.sorties.empiler(self.entree.depiler())
        return self.sorties.sommet()

    def elements(self):
        """
        Retourne les éléments de la file dans leur ordre normal,
        sans les retirer.
        """
        elements_sorties = tuple(reversed(self.sorties.elements()))     #sorties sont dans l'ordre inverse
        elements_entree = self.entree.elements()        #entree sont dans l'ordre d'ajout
        return elements_sorties + elements_entree