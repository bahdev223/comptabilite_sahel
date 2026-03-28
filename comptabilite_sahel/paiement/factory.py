"""
Factory pour créer les instances de paiement
"""

from .caisse import PaiementCaisse
from .banque import PaiementBanque
from .mobile_money import PaiementMobileMoney


class PaiementFactory:
    """
    Factory pour créer les moyens de paiement
    
    Utilisation:
        paiement = PaiementFactory.creer("especes", moteur)
        resultat = paiement.payer(1000)
    """
    
    _PAIEMENTS = {
        "especes": PaiementCaisse,
        "caisse": PaiementCaisse,
        "cash": PaiementCaisse,
        "carte": PaiementBanque,
        "virement": PaiementBanque,
        "banque": PaiementBanque,
        "orange_money": lambda m, **kw: PaiementMobileMoney(m, operateur="orange_money", **kw),
        "wave": lambda m, **kw: PaiementMobileMoney(m, operateur="wave", **kw),
        "moov_money": lambda m, **kw: PaiementMobileMoney(m, operateur="moov_money", **kw),
        "mobile_money": PaiementMobileMoney,
    }
    
    @classmethod
    def creer(cls, mode: str, moteur_comptable=None, **kwargs):
        """
        Crée une instance de paiement
        
        Args:
            mode: especes, carte, orange_money, wave, etc.
            moteur_comptable: Instance du moteur comptable
            **kwargs: Paramètres spécifiques (compte, operateur, etc.)
        
        Returns:
            Instance de PaiementInterface
        """
        mode = mode.lower()
        
        if mode not in cls._PAIEMENTS:
            raise ValueError(f"Mode de paiement inconnu: {mode}")
        
        paiement_class = cls._PAIEMENTS[mode]
        
        if callable(paiement_class) and not isinstance(paiement_class, type):
            return paiement_class(moteur_comptable, **kwargs)
        
        return paiement_class(moteur_comptable, **kwargs)
    
    @classmethod
    def get_modes_disponibles(cls) -> list:
        """Retourne la liste des modes de paiement disponibles"""
        return list(cls._PAIEMENTS.keys())
    