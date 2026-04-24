"""
Génération de la balance générale - VERSION CORRIGÉE SYSCOHADA
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from ..noyau import MoteurComptable


class BalanceGenerator:
    """
    Générateur de la balance générale
    
    La balance générale liste tous les comptes avec:
        - Solde débiteur (pour les comptes d'actif)
        - Solde créditeur (pour les comptes de passif/capitaux/produits)
    """
    
    def __init__(self, moteur: MoteurComptable):
        self.moteur = moteur
    
    def generer(self, date_fin: Optional[date] = None,
                inclure_soldes_nuls: bool = False) -> List[Dict]:
        """
        Génère la balance générale avec affichage correct SYSCOHADA
        
        Règles SYSCOHADA:
        - Comptes d'actif (Classe 2,3,4,5) → Solde débiteur
        - Comptes de passif/capitaux (Classe 1) → Solde créditeur
        - Comptes de charges (Classe 6) → Solde débiteur
        - Comptes de produits (Classe 7) → Solde créditeur
        """
        resultats = []
        
        for code, compte in self.moteur.comptes_index.items():
            if not compte.est_mouvement:
                continue
            
            # Calculer les totaux des mouvements
            total_debit, total_credit = self._calculer_mouvements(code, date_fin)
            
            # Calculer le solde selon la nature du compte
            solde = compte.calculer_solde(total_debit, total_credit)
            
            # 🔥 CORRECTION : Afficher selon la nature du compte
            classe = code[0] if code else "0"
            
            # Déterminer où afficher le solde
            if classe in ["1", "7"]:  # Comptes de capitaux (1) et produits (7)
                # Ces comptes ont normalement un solde créditeur
                if solde > 0:
                    # Solde créditeur positif
                    solde_debiteur = Decimal(0)
                    solde_crediteur = solde
                else:
                    # Solde débiteur anormal (perte exceptionnelle)
                    solde_debiteur = abs(solde)
                    solde_crediteur = Decimal(0)
            elif classe in ["2", "3", "4", "5", "6"]:  # Actif, stocks, tiers, trésorerie, charges
                # Ces comptes ont normalement un solde débiteur
                if solde > 0:
                    # Solde débiteur normal
                    solde_debiteur = solde
                    solde_crediteur = Decimal(0)
                else:
                    # Solde créditeur anormal
                    solde_debiteur = Decimal(0)
                    solde_crediteur = abs(solde)
            else:
                # Pour les autres classes, affichage standard
                if solde > 0:
                    solde_debiteur = solde
                    solde_crediteur = Decimal(0)
                else:
                    solde_debiteur = Decimal(0)
                    solde_crediteur = abs(solde)
            
            # Filtrer les soldes nuls
            if solde == 0 and not inclure_soldes_nuls:
                continue
            
            resultats.append({
                "code": code,
                "libelle": compte.libelle,
                "total_debit": total_debit,
                "total_credit": total_credit,
                "solde": solde,
                "solde_debiteur": solde_debiteur,
                "solde_crediteur": solde_crediteur,
                "nature": compte.nature,
                "niveau": compte.niveau,
                "classe": classe
            })
        
        # Trier par code
        return sorted(resultats, key=lambda x: x["code"])
    
    def _calculer_mouvements(self, code_compte: str, 
                             date_fin: Optional[date] = None) -> tuple:
        """
        Calcule les mouvements d'un compte sur une période
        """
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.moteur.ecritures:
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    total_debit += ligne.debit
                    total_credit += ligne.credit
        
        return total_debit, total_credit
    
    def generer_balance_par_classe(self, date_fin: Optional[date] = None) -> Dict[str, List[Dict]]:
        """Génère la balance générale regroupée par classe"""
        balance = self.generer(date_fin)
        resultats = {}
        
        for ligne in balance:
            classe = ligne["code"][0]
            if classe not in resultats:
                resultats[classe] = []
            resultats[classe].append(ligne)
        
        return resultats
    
    def generer_balance_synthetique(self, date_fin: Optional[date] = None) -> List[Dict]:
        """Génère une balance synthétique (uniquement les comptes de niveau 3 et plus)"""
        balance = self.generer(date_fin, inclure_soldes_nuls=False)
        return [b for b in balance if b["niveau"] >= 3]
    
    def afficher(self, date_fin: Optional[date] = None, limit: int = 50):
        """Affiche la balance générale de manière formatée"""
        balance = self.generer(date_fin)
            
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ligne in balance[:limit]:
            total_debit += ligne["solde_debiteur"]
            total_credit += ligne["solde_crediteur"]
            
            print(f"{ligne['code']:<10} {ligne['libelle'][:38]:<40} "
                  f"{ligne['solde_debiteur']:>12,.0f} {ligne['solde_crediteur']:>12,.0f}")
        
        if len(balance) > limit:
            print(f"\n... et {len(balance) - limit} autres comptes")
        
        print("-"*80)
        print(f"{'TOTAUX':<50} {total_debit:>12,.0f} {total_credit:>12,.0f}")
        
        if total_debit == total_credit:
            print("\n✅ BALANCE ÉQUILIBRÉE")
        else:
            print(f"\n❌ BALANCE DÉSÉQUILIBRÉE: "
                  f"Écart = {abs(total_debit - total_credit):,.0f}")
        print("="*80)
        