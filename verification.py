"""
----------------------------------------------------
VERIFICATION.PY - lES VERIFICATIONS DANS JEU
----------------------------------------------------
"""

class Verif:
    def __init__(self, jeu):
        # récupère le jeu pour accéder aux colonnes et fondations
        self.jeu = jeu
        # associe chaque valeur de carte à un nombre
        self.ordre = {
            "As": 1,
            "2": 2,
            "3": 3,
            "4": 4,
            "5": 5,
            "6": 6,
            "7": 7,
            "8": 8,
            "9": 9,
            "10": 10,
            "Valet": 11,
            "Dame": 12,
            "Roi": 13
        }

    def peut_ajouter_fondation(self, carte, indice):
        """
        Vérifie si une carte peut être ajoutée à une fondation
        """
        if indice < 0 or indice >= len(self.jeu.fondations):
            return False
        fondation = self.jeu.fondations[indice]
        if carte.get_couleur() != self.jeu.couleurs[indice]:
            return False
        if not carte.est_visible():
            return False
        if fondation.est_vide():    #fondation vide juste As
            return carte.get_valeur() == "As"
        derniere = fondation.derniere()
        return (
            carte.get_couleur() == derniere.get_couleur()
            and self.ordre[carte.get_valeur()]
            == self.ordre[derniere.get_valeur()] + 1
        )

    def peut_deplacer_vers_colonne(self, carte, indice_colonne):
        """
        Vérifie si une carte peut être déplacée vers une colonne
        """
        if indice_colonne < 0 or indice_colonne >= len(self.jeu.colonnes):
            return False
        if not carte.est_visible():
            return False
        colonne = self.jeu.colonnes[indice_colonne]
        if colonne.visibles.est_vide():     #colonne vide juste roi
            return carte.get_valeur() == "Roi" # c'est un roi ?
        derniere = colonne.derniere_visible()
        couleurs_differentes = (
            carte.est_rouge() != derniere.est_rouge()
        ) # la couleur est différente de la précédente ?
        valeur_correcte = (
            self.ordre[carte.get_valeur()]
            == self.ordre[derniere.get_valeur()] - 1
        ) # la valeur est celle de la valeur précédente - 1 ?
        return couleurs_differentes and valeur_correcte

