"""
Interfaces des moyens de paiement
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class PaiementResultat:
    """Résultat d'un paiement"""
    success: bool
    montant: Decimal
    mode: str
    reference: Optional[str] = None
    message: Optional[str] = None
    ecriture: Optional[dict] = None  # L'écriture comptable générée


class PaiementInterface(ABC):
    """Interface de base pour tous les moyens de paiement"""
    
    @abstractmethod
    def payer(self, montant: Decimal, reference: str = None, **kwargs) -> PaiementResultat:
        """Effectue le paiement"""
        pass
    
    @abstractmethod
    def rembourser(self, reference: str, montant: Decimal = None) -> PaiementResultat:
        """Rembourse un paiement"""
        pass
    
    @property
    @abstractmethod
    def compte_comptable(self) -> str:
        """Compte comptable associé"""
        pass


class PaiementConfig(ABC):
    """Configuration des moyens de paiement"""
    
    @abstractmethod
    def get_compte_caisse(self) -> str:
        """Retourne le compte de caisse"""
        pass
    
    @abstractmethod
    def get_compte_banque(self) -> str:
        """Retourne le compte de banque"""
        pass
    
    @abstractmethod
    def get_compte_mobile_money(self) -> str:
        """Retourne le compte mobile money"""
        pass
    
    