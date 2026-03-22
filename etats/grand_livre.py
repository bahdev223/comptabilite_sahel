"""
Génération du grand livre
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from ..noyau import MoteurComptable


class GrandLivreGenerator:
    """
    Générateur du grand livre
    
    Le grand livre présente tous les mouvements d'un compte avec le solde cumulé
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le générateur de grand livre
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def generer(self, code_compte: str,
                date_debut: Optional[date] = None,
                date_fin: Optional[date] = None) -> Dict:
        """
        Génère le grand livre d'un compte
        
        Args:
            code_compte: Code du compte
            date_debut: Date de début (optionnel)
            date_fin: Date de fin (optionnel)
            
        Returns:
            Grand livre du compte
        """
        compte = self.moteur.comptes_index.get(code_compte)
        if not compte:
            raise ValueError(f"Compte {code_compte} inexistant")
        
        mouvements = []
        solde_courant = Decimal(0)
        
        for ecriture in sorted(self.moteur.ecritures, key=lambda e: e.date):
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    # Mettre à jour le solde
                    if ligne.debit:
                        solde_courant += ligne.debit
                    else:
                        solde_courant -= ligne.credit
                    
                    mouvements.append({
                        "date": ecriture.date,
                        "journal": ecriture.journal,
                        "piece": ecriture.piece,
                        "libelle": ecriture.libelle,
                        "debit": ligne.debit,
                        "credit": ligne.credit,
                        "solde": solde_courant
                    })
        
        return {
            "compte": {
                "code": compte.code,
                "libelle": compte.libelle,
                "nature": compte.nature,
                "sens_normal": compte.get_solde_normal()
            },
            "mouvements": mouvements,
            "solde_final": solde_courant
        }
    
    def afficher(self, code_compte: str,
                 date_debut: Optional[date] = None,
                 date_fin: Optional[date] = None):
        """
        Affiche le grand livre d'un compte de manière formatée
        """
        grand_livre = self.generer(code_compte, date_debut, date_fin)
        
        print("\n" + "="*90)
        print(f"📖 GRAND LIVRE DU COMPTE {grand_livre['compte']['code']}")
        print(f"   {grand_livre['compte']['libelle']}")
        print(f"   Nature: {grand_livre['compte']['nature']} | "
              f"Sens normal: {grand_livre['compte']['sens_normal']}")
        print("="*90)
        print(f"{'Date':<12} {'Journal':<6} {'Pièce':<10} {'Libellé':<35} {'Débit':>12} {'Crédit':>12} {'Solde':>15}")
        print("-"*90)
        
        for mouvement in grand_livre["mouvements"]:
            solde_str = f"{mouvement['solde']:,.0f}"
            print(f"{mouvement['date']:<12} {mouvement['journal']:<6} "
                  f"{mouvement['piece'] or '':<10} "
                  f"{mouvement['libelle'][:33]:<35} "
                  f"{mouvement['debit']:>12,.0f} {mouvement['credit']:>12,.0f} "
                  f"{solde_str:>15}")
        
        print("-"*90)
        print(f"{'SOLDE FINAL':<78} {grand_livre['solde_final']:>12,.0f}")
        print("="*90)
        
        