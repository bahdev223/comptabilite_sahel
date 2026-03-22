"""
Modèle d'exercice comptable
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Exercice:
    """
    Exercice comptable
    
    Attributs:
        code: Code de l'exercice (ex: "2026")
        date_debut: Date de début
        date_fin: Date de fin
        cloture: True si l'exercice est clôturé
        date_cloture: Date de clôture
    """
    code: str
    date_debut: date
    date_fin: date
    cloture: bool = False
    date_cloture: Optional[date] = None
    
    def __str__(self) -> str:
        return f"Exercice {self.code} ({self.date_debut} - {self.date_fin})"
    
    @property
    def est_ouvert(self) -> bool:
        """Vérifie si l'exercice est ouvert"""
        return not self.cloture
    
    def contient_date(self, date_a_verifier: date) -> bool:
        """Vérifie si une date est dans l'exercice"""
        return self.date_debut <= date_a_verifier <= self.date_fin
    
    def cloturer(self, date_cloture: Optional[date] = None):
        """Clôture l'exercice"""
        self.cloture = True
        self.date_cloture = date_cloture or date.today()
    
    def rouvrir(self):
        """Rouvre l'exercice"""
        self.cloture = False
        self.date_cloture = None
        
        