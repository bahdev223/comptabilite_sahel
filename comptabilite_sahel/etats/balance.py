"""
Génération de la balance générale
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from ..noyau import MoteurComptable


class BalanceGenerator:
    """
    Générateur de la balance générale
    
    La balance générale liste tous les comptes avec:
        - Solde débiteur
        - Solde créditeur
        - Total des mouvements
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le générateur de balance
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def generer(self, date_debut: Optional[date] = None, 
                date_fin: Optional[date] = None,
                inclure_soldes_nuls: bool = False) -> List[Dict]:
        """
        Génère la balance générale
        
        Args:
            date_debut: Date de début (optionnel)
            date_fin: Date de fin (optionnel)
            inclure_soldes_nuls: Inclure les comptes à solde nul
            
        Returns:
            Liste des lignes de balance
        """
        resultats = []
        
        for code, compte in self.moteur.comptes_index.items():
            if not compte.est_mouvement:
                continue
            
            # Calculer les totaux
            total_debit, total_credit = self._calculer_mouvements(
                code, date_debut, date_fin
            )
            
            solde = compte.calculer_solde(total_debit, total_credit)
            
            # Filtrer les soldes nuls
            if solde == 0 and not inclure_soldes_nuls:
                continue
            
            resultats.append({
                "code": code,
                "libelle": compte.libelle,
                "total_debit": total_debit,
                "total_credit": total_credit,
                "solde_debiteur": solde if solde > 0 else Decimal(0),
                "solde_crediteur": abs(solde) if solde < 0 else Decimal(0),
                "nature": compte.nature,
                "niveau": compte.niveau
            })
        
        # Trier par code
        return sorted(resultats, key=lambda x: x["code"])
    
    def _calculer_mouvements(self, code_compte: str, 
                             date_debut: Optional[date] = None,
                             date_fin: Optional[date] = None) -> tuple:
        """
        Calcule les mouvements d'un compte sur une période
        
        Returns:
            (total_debit, total_credit)
        """
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.moteur.ecritures:
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    total_debit += ligne.debit
                    total_credit += ligne.credit
        
        return total_debit, total_credit
    
    def generer_balance_par_classe(self, date_debut: Optional[date] = None,
                                    date_fin: Optional[date] = None) -> Dict[str, List[Dict]]:
        """
        Génère la balance générale regroupée par classe
        
        Returns:
            Dictionnaire classe -> liste de comptes
        """
        balance = self.generer(date_debut, date_fin)
        resultats = {}
        
        for ligne in balance:
            classe = ligne["code"][0]
            if classe not in resultats:
                resultats[classe] = []
            resultats[classe].append(ligne)
        
        return resultats
    
    def generer_balance_synthetique(self, date_debut: Optional[date] = None,
                                     date_fin: Optional[date] = None) -> List[Dict]:
        """
        Génère une balance synthétique (uniquement les comptes de niveau 3 et plus)
        
        Returns:
            Liste des lignes de balance synthétique
        """
        balance = self.generer(date_debut, date_fin, inclure_soldes_nuls=False)
        
        # Ne garder que les comptes de niveau 3 (comptes) et 4+ (sous-comptes)
        return [b for b in balance if b["niveau"] >= 3]
    
    def afficher(self, date_debut: Optional[date] = None, 
                 date_fin: Optional[date] = None,
                 limit: int = 50):
        """
        Affiche la balance générale de manière formatée
        """
        balance = self.generer(date_debut, date_fin)
        
        print("\n" + "="*80)
        if date_debut or date_fin:
            debut = date_debut.isoformat() if date_debut else "début"
            fin = date_fin.isoformat() if date_fin else "fin"
            print(f"📊 BALANCE GÉNÉRALE du {debut} au {fin}")
        else:
            print("📊 BALANCE GÉNÉRALE")
        print("="*80)
        print(f"{'Code':<10} {'Libellé':<40} {'Débit':>12} {'Crédit':>12} {'Solde':>15}")
        print("-"*80)
        
        total_general_debit = Decimal(0)
        total_general_credit = Decimal(0)
        
        for ligne in balance[:limit]:
            total_general_debit += ligne["total_debit"]
            total_general_credit += ligne["total_credit"]
            
            solde = ligne["solde_debiteur"] if ligne["solde_debiteur"] else -ligne["solde_crediteur"]
            solde_str = f"{solde:,.0f}" if solde >= 0 else f"({abs(solde):,.0f})"
            
            print(f"{ligne['code']:<10} {ligne['libelle'][:38]:<40} "
                  f"{ligne['total_debit']:>12,.0f} {ligne['total_credit']:>12,.0f} "
                  f"{solde_str:>15}")
        
        if len(balance) > limit:
            print(f"\n... et {len(balance) - limit} autres comptes")
        
        print("-"*80)
        print(f"{'TOTAUX':<50} {total_general_debit:>12,.0f} {total_general_credit:>12,.0f}")
        
        if total_general_debit == total_general_credit:
            print("\n✅ BALANCE ÉQUILIBRÉE")
        else:
            print(f"\n❌ BALANCE DÉSÉQUILIBRÉE: "
                  f"Écart = {abs(total_general_debit - total_general_credit):,.0f}")
        print("="*80)