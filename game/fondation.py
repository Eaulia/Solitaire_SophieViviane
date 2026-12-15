"""
FONDATION.PY - Fondations
"""

from fonctions.file import File
from exceptions import FileVideError

class Fondation:
    def __init__(self):
        self.cartes = File()

    def est_vide(self):
        return self.cartes.est_vide()

    def taille(self):
        return self.cartes.taille()

    def ajouter(self, carte):
        self.cartes.enfiler(carte)

    def derniere(self):
        """Retourne le dernier élément de la file sans le retirer"""
        derniere = None
        for _ in range(self.cartes.taille()):
            derniere = self.cartes.defiler()
            self.cartes.enfiler(derniere)
        return derniere

    def retirer_derniere(self):
        """Retire la dernière carte"""
        if self.est_vide():
            raise FileVideError("La fondation est vide")
        for _ in range(self.cartes.taille() - 1):
            self.cartes.enfiler(self.cartes.defiler())
        return self.cartes.defiler()