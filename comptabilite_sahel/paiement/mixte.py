"""
Paiement mixte (plusieurs modes combinés)
"""

from decimal import Decimal
from typing import List, Dict, Optional
from dataclasses import dataclass

from .interfaces import PaiementResultat
from .factory import PaiementFactory


@dataclass
class PaiementMixte:
    """
    Paiement mixte combinant plusieurs moyens
    
    Exemple:
        - 5000 en espèces
        - 3000 par Orange Money
        - 2000 par carte
    """
    
    def __init__(self, moteur_comptable=None):
        self.moteur = moteur_comptable
        self.paiements: List[Dict] = []
    
    def ajouter_paiement(self, mode: str, montant: Decimal, **kwargs):
        """Ajoute un mode de paiement"""
        self.paiements.append({
            "mode": mode,
            "montant": montant,
            "kwargs": kwargs
        })
    
    def payer(self, montant_total: Decimal, reference: str = None, **kwargs) -> List[PaiementResultat]:
        """
        Effectue le paiement mixte
        
        Args:
            montant_total: Montant total à payer (vérifie la somme)
            reference: Référence globale
            **kwargs: Client, vente, etc.
        """
        somme_paiements = sum(p["montant"] for p in self.paiements)
        
        if somme_paiements != montant_total:
            raise ValueError(
                f"Somme des paiements ({somme_paiements}) "
                f"différente du total ({montant_total})"
            )
        
        resultats = []
        
        for p in self.paiements:
            paiement = PaiementFactory.creer(
                p["mode"],
                self.moteur,
                **p.get("kwargs", {})
            )
            
            resultat = paiement.payer(
                p["montant"],
                reference=f"{reference}_{p['mode']}" if reference else p["mode"],
                **kwargs
            )
            resultats.append(resultat)
        
        return resultats
    
    