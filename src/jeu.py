import random
from src import mots

class JeuPendu:
    def __init__(self, difficulte="normal"):
        self.difficulte = difficulte
        self.mot = self.choisir_mot()
        self.lettres_trouvees = set()
        self.lettres_essayees = set()
        self.essais_restants = 7 if difficulte == "normal" else 5
        self.termine = False
        self.gagne = False

    def choisir_mot(self):
        liste = mots.LISTE_MOTS
        if self.difficulte == "facile":
            liste = [m for m in liste if len(m) <= 6]
        elif self.difficulte == "difficile":
            liste = [m for m in liste if len(m) >= 8]
        if not liste:
            return "PYTHON"
        return random.choice(liste).upper()

    def proposer_lettre(self, lettre):
        lettre = lettre.upper()
        if self.termine:
            return "Jeu termine"
        if len(lettre) != 1 or not lettre.isalpha():
            return "Lettre invalide"
        if lettre in self.lettres_essayees:
            return f"Deja essayee : {lettre}"

        self.lettres_essayees.add(lettre)

        if lettre in self.mot:
            self.lettres_trouvees.add(lettre)
            if all(c in self.lettres_trouvees for c in self.mot):
                self.termine = True
                self.gagne = True
                return "Gagne !"
            return "Bonne lettre"
        else:
            self.essais_restants -= 1
            if self.essais_restants == 0:
                self.termine = True
                return f"Perdu ! Le mot etait {self.mot}"
            return "Mauvaise lettre"

    def etat(self):
        affiche = " ".join([c if c in self.lettres_trouvees else "_" for c in self.mot])
        return f"Mot : {affiche} | Essais restants : {self.essais_restants}"