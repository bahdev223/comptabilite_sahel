"""
Module de paiement centralisé
Gère tous les moyens de paiement et leur impact comptable
"""

from .caisse import PaiementCaisse
from .banque import PaiementBanque
from .mobile_money import PaiementMobileMoney
from .virement import VirementInterne
from .factory import PaiementFactory

__all__ = [
    "PaiementCaisse",
    "PaiementBanque",
    "PaiementMobileMoney",
    "VirementInterne",
    "PaiementFactory",
]
