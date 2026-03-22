"""
Service de lettrage des comptes de tiers
"""

from datetime import date
from decimal import Decimal
from typing import List, Dict, Optional
from collections import defaultdict

from ..modeles import Tiers, Ecriture, LigneEcriture
from ..noyau import MoteurComptable


class ServiceLettrage:
    """
    Service de lettrage des comptes de tiers (clients, fournisseurs)
    
    Le lettrage consiste à rapprocher les paiements avec les factures
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le service de lettrage
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def get_mouvements_non_lettres(self, compte_tiers: str) -> List[Dict]:
        """
        Récupère les mouvements non lettrés d'un compte tiers
        
        Args:
            compte_tiers: Code du compte tiers
            
        Returns:
            Liste des mouvements non lettrés
        """
        mouvements = []
        
        for ecriture in self.moteur.ecritures:
            for ligne in ecriture.lignes:
                if ligne.compte == compte_tiers and not getattr(ligne, 'lettre', None):
                    mouvements.append({
                        "date": ecriture.date,
                        "piece": ecriture.piece,
                        "libelle": ecriture.libelle,
                        "debit": ligne.debit,
                        "credit": ligne.credit,
                        "solde": ligne.debit - ligne.credit
                    })
        
        return sorted(mouvements, key=lambda x: x["date"])
    
    def lettrer(self, compte_tiers: str, references: List[str]) -> bool:
        """
        Lettre des mouvements par référence
        
        Args:
            compte_tiers: Code du compte tiers
            references: Liste des références à lettrer
            
        Returns:
            True si lettrage réussi
        """
        # TODO: Implémenter le lettrage
        # Stocker les lettres dans une base de données
        pass
    
    def calculer_ecart_lettrage(self, compte_tiers: str) -> Decimal:
        """
        Calcule l'écart de lettrage (différence entre débit et crédit non lettrés)
        
        Args:
            compte_tiers: Code du compte tiers
            
        Returns:
            Écart de lettrage
        """
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.moteur.ecritures:
            for ligne in ecriture.lignes:
                if ligne.compte == compte_tiers:
                    if ligne.debit:
                        total_debit += ligne.debit
                    else:
                        total_credit += ligne.credit
        
        return total_debit - total_credit
    