"""
Génération du bilan SYSCOHADA
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from ..noyau import MoteurComptable


class BilanGenerator:
    """
    Générateur du bilan comptable selon SYSCOHADA
    
    Structure du bilan:
        - ACTIF (Classe 2, 3, 5)
            - Actif immobilisé (Classe 2)
            - Actif circulant (Classe 3, 5)
        - PASSIF (Classe 1, 4)
            - Capitaux propres (Classe 1)
            - Dettes (Classe 4)
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le générateur de bilan
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
        self.date_bilan = date.today()
    
    def generer(self, date_bilan: Optional[date] = None) -> Dict:
        """
        Génère le bilan à une date donnée
        
        Args:
            date_bilan: Date du bilan (défaut: aujourd'hui)
            
        Returns:
            Dictionnaire structuré du bilan
        """
        if date_bilan:
            self.date_bilan = date_bilan
        
        return {
            "date": self.date_bilan.isoformat(),
            "actif": self._generer_actif(),
            "passif": self._generer_passif(),
            "totaux": self._calculer_totaux()
        }
    
    def _generer_actif(self) -> Dict:
        """Génère la partie ACTIF du bilan"""
        
        # Actif immobilisé (Classe 2)
        actif_immobilise = {
            "titre": "ACTIF IMMOBILISÉ",
            "sections": []
        }
        
        # Récupérer les comptes de classe 2 avec leurs soldes
        comptes_classe2 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "2" and c.est_mouvement
        ]
        
        actif_immobilise["sections"].extend(
            self._regrouper_par_section(comptes_classe2, "Immobilisations")
        )
        
        # Actif circulant (Classe 3 et 5)
        actif_circulant = {
            "titre": "ACTIF CIRCULANT",
            "sections": []
        }
        
        # Stocks (Classe 3)
        comptes_classe3 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "3" and c.est_mouvement
        ]
        actif_circulant["sections"].extend(
            self._regrouper_par_section(comptes_classe3, "Stocks")
        )
        
        # Trésorerie (Classe 5)
        comptes_classe5 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "5" and c.est_mouvement
        ]
        actif_circulant["sections"].extend(
            self._regrouper_par_section(comptes_classe5, "Trésorerie")
        )
        
        return {
            "actif_immobilise": actif_immobilise,
            "actif_circulant": actif_circulant
        }
    
    def _generer_passif(self) -> Dict:
        """Génère la partie PASSIF du bilan"""
        
        # Capitaux propres (Classe 1)
        capitaux_propres = {
            "titre": "CAPITAUX PROPRES",
            "sections": []
        }
        
        comptes_classe1 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "1" and c.est_mouvement and c.code not in ["109", "129"]
        ]
        capitaux_propres["sections"].extend(
            self._regrouper_par_section(comptes_classe1, "Capitaux")
        )
        
        # Dettes (Classe 4)
        dettes = {
            "titre": "DETTES",
            "sections": []
        }
        
        comptes_classe4 = [
            c for c in self.moteur.comptes_index.values() 
            if c.classe == "4" and c.est_mouvement
        ]
        dettes["sections"].extend(
            self._regrouper_par_section(comptes_classe4, "Dettes")
        )
        
        return {
            "capitaux_propres": capitaux_propres,
            "dettes": dettes
        }
    
    def _regrouper_par_section(self, comptes: List, titre_section: str) -> List[Dict]:
        """
        Regroupe les comptes par sections pour l'affichage
        
        Args:
            comptes: Liste des comptes
            titre_section: Titre de la section
            
        Returns:
            Liste des sections
        """
        sections = []
        
        for compte in comptes:
            solde = self.moteur.calculer_solde_compte(compte.code, self.date_bilan)
            
            # Ne pas afficher les comptes à solde nul (sauf s'ils ont des enfants)
            if solde == 0 and not self._a_des_enfants_avec_solde(compte.code):
                continue
            
            sections.append({
                "code": compte.code,
                "libelle": compte.libelle,
                "solde": solde,
                "type": compte.type,
                "niveau": compte.niveau
            })
        
        return sections
    
    def _a_des_enfants_avec_solde(self, code_parent: str) -> bool:
        """
        Vérifie si un compte parent a des enfants avec solde
        """
        enfants = self.moteur.chargeur.get_enfants(code_parent)
        for enfant in enfants:
            solde = self.moteur.calculer_solde_compte(enfant.code, self.date_bilan)
            if solde != 0:
                return True
            if self._a_des_enfants_avec_solde(enfant.code):
                return True
        return False
    
    def _calculer_totaux(self) -> Dict:
        """Calcule les totaux du bilan"""
        
        total_actif = Decimal(0)
        total_passif = Decimal(0)
        
        # Calcul total actif (classe 2, 3, 5)
        for classe in ["2", "3", "5"]:
            comptes = [
                c for c in self.moteur.comptes_index.values() 
                if c.classe == classe and c.est_mouvement
            ]
            for compte in comptes:
                solde = self.moteur.calculer_solde_compte(compte.code, self.date_bilan)
                if solde > 0:
                    total_actif += solde
        
        # Calcul total passif (classe 1, 4)
        for classe in ["1", "4"]:
            comptes = [
                c for c in self.moteur.comptes_index.values() 
                if c.classe == classe and c.est_mouvement
            ]
            for compte in comptes:
                solde = self.moteur.calculer_solde_compte(compte.code, self.date_bilan)
                if solde > 0:
                    total_passif += solde
        
        return {
            "total_actif": total_actif,
            "total_passif": total_passif,
            "difference": total_actif - total_passif
        }
    
    def afficher(self, date_bilan: Optional[date] = None):
        """
        Affiche le bilan de manière formatée
        """
        bilan = self.generer(date_bilan)
        
        print("\n" + "="*60)
        print(f"📊 BILAN AU {bilan['date']}")
        print("="*60)
        
        # ACTIF
        print("\n📁 ACTIF")
        print("-"*40)
        
        print(f"\n  {bilan['actif']['actif_immobilise']['titre']}:")
        for section in bilan['actif']['actif_immobilise']['sections']:
            print(f"    {section['code']} - {section['libelle']}: {section['solde']:,.0f} FCFA")
        
        print(f"\n  {bilan['actif']['actif_circulant']['titre']}:")
        for section in bilan['actif']['actif_circulant']['sections']:
            print(f"    {section['code']} - {section['libelle']}: {section['solde']:,.0f} FCFA")
        
        print(f"\n  TOTAL ACTIF: {bilan['totaux']['total_actif']:,.0f} FCFA")
        
        # PASSIF
        print("\n📁 PASSIF")
        print("-"*40)
        
        print(f"\n  {bilan['passif']['capitaux_propres']['titre']}:")
        for section in bilan['passif']['capitaux_propres']['sections']:
            print(f"    {section['code']} - {section['libelle']}: {section['solde']:,.0f} FCFA")
        
        print(f"\n  {bilan['passif']['dettes']['titre']}:")
        for section in bilan['passif']['dettes']['sections']:
            print(f"    {section['code']} - {section['libelle']}: {section['solde']:,.0f} FCFA")
        
        print(f"\n  TOTAL PASSIF: {bilan['totaux']['total_passif']:,.0f} FCFA")
        print("="*60)
        
        