"""
----------------------------------------------------
ACTION.PY - Enregistre les mouvements
----------------------------------------------------
"""

class Action:
    """
    Représente une action effectuée pendant une partie.
    """
    def __init__(self, type_action, carte, depart=None, arrivee=None, carte_retournee=None):
        self.type_action = type_action      #type de mouvement effectué
        self.carte = carte      #carte déplacée
        self.depart = depart    #emplacement de départ
        self.arrivee = arrivee      #emplacement d'arrivée
        self.carte_retournee = carte_retournee      #carte révlé après déplacement