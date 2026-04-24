#comptabilite_sahel\comptabilite_sahel\modeles\ecriture.py
"""
Modèles d'écriture comptable
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import List, Optional
import uuid


@dataclass
class LigneEcriture:
    """
    Ligne d'écriture comptable
    
    Attributs:
        compte: Code du compte comptable
        debit: Montant au débit
        credit: Montant au crédit
        libelle: Libellé spécifique à la ligne (optionnel)
    """
    compte: str
    debit: Decimal = Decimal(0)
    credit: Decimal = Decimal(0)
    libelle: Optional[str] = None
    
    def __post_init__(self):
        """Validation après initialisation"""
        if self.debit and self.credit:
            raise ValueError("Une ligne ne peut pas avoir à la fois débit et crédit")
        
        if self.debit < 0 or self.credit < 0:
            raise ValueError("Les montants doivent être positifs")
    
    @property
    def montant(self) -> Decimal:
        """Retourne le montant de la ligne (débit ou crédit)"""
        return self.debit if self.debit else self.credit
    
    @property
    def sens(self) -> str:
        """Retourne le sens de la ligne (DEBIT ou CREDIT)"""
        return "DEBIT" if self.debit else "CREDIT"


@dataclass
class Ecriture:
    """
    Écriture comptable
    
    Attributs:
        date: Date de l'écriture
        libelle: Libellé de l'écriture
        lignes: Liste des lignes d'écriture
        journal: Code du journal (OD, AC, VN, BQ, CA)
        piece: Numéro de pièce (optionnel)
        id: Identifiant unique
        date_creation: Date de création
    """
    date: date
    libelle: str
    lignes: List[LigneEcriture]
    journal: str = "OD"
    piece: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    date_creation: date = field(default_factory=date.today)
    
    def __post_init__(self):
        """Validation après initialisation"""
        if len(self.lignes) < 2:
            raise ValueError("Une écriture doit avoir au moins 2 lignes")
    
    @property
    def total_debit(self) -> Decimal:
        """Total des débits"""
        return sum(l.debit for l in self.lignes)
    
    @property
    def total_credit(self) -> Decimal:
        """Total des crédits"""
        return sum(l.credit for l in self.lignes)
    
    @property
    def est_equilibree(self) -> bool:
        """Vérifie si l'écriture est équilibrée"""
        return self.total_debit == self.total_credit
    
    @property
    def comptes(self) -> List[str]:
        """Liste des comptes utilisés dans l'écriture"""
        return list(set(l.compte for l in self.lignes))
    
    