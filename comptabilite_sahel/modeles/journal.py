"""
Modèle de journal comptable
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import date


@dataclass
class Journal:
    """
    Journal comptable
    
    Attributs:
        code: Code du journal (AC, VN, OD, BQ, CA)
        libelle: Libellé du journal
        type_journal: Type (ACHATS, VENTES, BANQUE, CAISSE, OD)
        actif: True si le journal est actif
    """
    code: str
    libelle: str
    type_journal: str  # ACHATS, VENTES, BANQUE, CAISSE, OD
    actif: bool = True
    
    def __str__(self) -> str:
        return f"{self.code} - {self.libelle}"
    
    @property
    def est_achats(self) -> bool:
        return self.type_journal == "ACHATS"
    
    @property
    def est_ventes(self) -> bool:
        return self.type_journal == "VENTES"
    
    @property
    def est_banque(self) -> bool:
        return self.type_journal == "BANQUE"
    
    @property
    def est_caisse(self) -> bool:
        return self.type_journal == "CAISSE"
    
    @property
    def est_od(self) -> bool:
        return self.type_journal == "OD"


# Journaux standards SYSCOHADA
JOURNAUX_STANDARDS = [
    Journal("AC", "Achats", "ACHATS"),
    Journal("VN", "Ventes", "VENTES"),
    Journal("BQ", "Banque", "BANQUE"),
    Journal("CA", "Caisse", "CAISSE"),
    Journal("OD", "Opérations Diverses", "OD"),
]