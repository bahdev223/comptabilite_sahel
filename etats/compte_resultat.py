"""
Génération du compte de résultat SYSCOHADA
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from ..noyau import MoteurComptable


class CompteResultatGenerator:
    """
    Générateur du compte de résultat selon SYSCOHADA
    
    Structure:
        - PRODUITS (Classe 7)
        - CHARGES (Classe 6)
        - RÉSULTAT (Produits - Charges)
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le générateur de compte de résultat
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def generer(self, date_debut: date, date_fin: date) -> Dict:
        """
        Génère le compte de résultat sur une période
        
        Args:
            date_debut: Date de début de la période
            date_fin: Date de fin de la période
            
        Returns:
            Dictionnaire structuré du compte de résultat
        """
        return {
            "periode": {
                "debut": date_debut.isoformat(),
                "fin": date_fin.isoformat()
            },
            "produits": self._generer_produits(date_debut, date_fin),
            "charges": self._generer_charges(date_debut, date_fin),
            "resultat": self._calculer_resultat(date_debut, date_fin)
        }
    
    def _generer_produits(self, date_debut: date, date_fin: date) -> Dict:
        """Génère la partie PRODUITS du compte de résultat"""
        
        produits = {
            "titre": "PRODUITS D'EXPLOITATION",
            "sections": []
        }
        
        # Récupérer les comptes de classe 7
        comptes_classe7 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "7" and c.est_mouvement
        ]
        
        total_produits = Decimal(0)
        
        for compte in comptes_classe7:
            # Calculer le solde du compte sur la période
            solde = self._calculer_solde_periode(compte.code, date_debut, date_fin)
            
            if solde != 0:
                produits["sections"].append({
                    "code": compte.code,
                    "libelle": compte.libelle,
                    "montant": solde
                })
                total_produits += solde
        
        produits["total"] = total_produits
        return produits
    
    def _generer_charges(self, date_debut: date, date_fin: date) -> Dict:
        """Génère la partie CHARGES du compte de résultat"""
        
        charges = {
            "titre": "CHARGES D'EXPLOITATION",
            "sections": []
        }
        
        # Récupérer les comptes de classe 6
        comptes_classe6 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "6" and c.est_mouvement
        ]
        
        total_charges = Decimal(0)
        
        for compte in comptes_classe6:
            # Calculer le solde du compte sur la période
            solde = self._calculer_solde_periode(compte.code, date_debut, date_fin)
            
            if solde != 0:
                charges["sections"].append({
                    "code": compte.code,
                    "libelle": compte.libelle,
                    "montant": solde
                })
                total_charges += solde
        
        charges["total"] = total_charges
        return charges
    
    def _calculer_solde_periode(self, code_compte: str, date_debut: date, date_fin: date) -> Decimal:
        """
        Calcule le solde d'un compte sur une période
        
        Args:
            code_compte: Code du compte
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            Solde sur la période
        """
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.moteur.ecritures:
            if ecriture.date < date_debut or ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    total_debit += ligne.debit
                    total_credit += ligne.credit
        
        compte = self.moteur.comptes_index.get(code_compte)
        if compte:
            return compte.calculer_solde(total_debit, total_credit)
        
        return total_debit - total_credit
    
    def _calculer_resultat(self, date_debut: date, date_fin: date) -> Dict:
        """
        Calcule le résultat de la période
        
        Returns:
            Dictionnaire avec le résultat
        """
        produits = self._generer_produits(date_debut, date_fin)
        charges = self._generer_charges(date_debut, date_fin)
        
        resultat = produits["total"] - charges["total"]
        
        return {
            "total_produits": produits["total"],
            "total_charges": charges["total"],
            "resultat": resultat,
            "nature": "BÉNÉFICE" if resultat >= 0 else "PERTE"
        }
    
    def afficher(self, date_debut: date, date_fin: date):
        """
        Affiche le compte de résultat de manière formatée
        """
        cr = self.generer(date_debut, date_fin)
        
        print("\n" + "="*60)
        print(f"📊 COMPTE DE RÉSULTAT")
        print(f"Période du {cr['periode']['debut']} au {cr['periode']['fin']}")
        print("="*60)
        
        # PRODUITS
        print(f"\n💰 {cr['produits']['titre']}")
        print("-"*40)
        for produit in cr['produits']['sections']:
            print(f"  {produit['code']} - {produit['libelle']}: {produit['montant']:,.0f} FCFA")
        print(f"\n  TOTAL PRODUITS: {cr['produits']['total']:,.0f} FCFA")
        
        # CHARGES
        print(f"\n📉 {cr['charges']['titre']}")
        print("-"*40)
        for charge in cr['charges']['sections']:
            print(f"  {charge['code']} - {charge['libelle']}: {charge['montant']:,.0f} FCFA")
        print(f"\n  TOTAL CHARGES: {cr['charges']['total']:,.0f} FCFA")
        
        # RÉSULTAT
        print("\n" + "="*60)
        if cr['resultat']['resultat'] >= 0:
            print(f"✅ RÉSULTAT: {cr['resultat']['nature']} de {cr['resultat']['resultat']:,.0f} FCFA")
        else:
            print(f"❌ RÉSULTAT: {cr['resultat']['nature']} de {abs(cr['resultat']['resultat']):,.0f} FCFA")
        print("="*60)
        
        