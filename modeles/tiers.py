"""
Modèles de tiers (clients, fournisseurs, etc.)
"""

from dataclasses import dataclass, field
from typing import Optional
from decimal import Decimal


@dataclass
class Tiers:
    """
    Tiers comptable (client, fournisseur, etc.)
    
    Attributs:
        code: Code unique du tiers
        nom: Nom ou raison sociale
        type: Type de tiers (CLIENT, FOURNISSEUR, PERSONNEL, ETAT)
        compte: Compte comptable associé (ex: "411" pour client)
        adresse: Adresse postale
        telephone: Numéro de téléphone
        email: Adresse email
        identifiant_fiscal: RCCM, CC, etc.
        actif: True si le tiers est actif
    """
    code: str
    nom: str
    type: str  # CLIENT, FOURNISSEUR, PERSONNEL, ETAT
    compte: str
    adresse: Optional[str] = None
    telephone: Optional[str] = None
    email: Optional[str] = None
    identifiant_fiscal: Optional[str] = None
    actif: bool = True
    
    def __str__(self) -> str:
        return f"{self.code} - {self.nom} ({self.type})"
    
    @property
    def est_client(self) -> bool:
        return self.type == "CLIENT"
    
    @property
    def est_fournisseur(self) -> bool:
        return self.type == "FOURNISSEUR"
    
    @property
    def est_personnel(self) -> bool:
        return self.type == "PERSONNEL"
    
    @property
    def est_etat(self) -> bool:
        return self.type == "ETAT"
    
    @property
    def compte_principal(self) -> str:
        """Retourne le compte principal (ex: "41" pour "411")"""
        return self.compte[:2] if len(self.compte) >= 2 else self.compte


@dataclass
class CompteTiers:
    """
    Compte de tiers avec suivi des soldes
    """
    tiers: Tiers
    solde: Decimal = Decimal(0)
    ecart_lettrage: Decimal = Decimal(0)  # Différence non lettrée
    
    def __str__(self) -> str:
        return f"{self.tiers.code} - {self.tiers.nom}: {self.solde}"