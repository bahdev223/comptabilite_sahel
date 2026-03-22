"""
Service de clôture des exercices
"""

from datetime import date
from decimal import Decimal
from typing import Dict

from ..modeles import Exercice, Ecriture, LigneEcriture
from ..noyau import MoteurComptable


class ServiceCloture:
    """
    Service de clôture des exercices comptables
    
    Gère:
        - Clôture des comptes de gestion
        - Report à nouveau
        - Ouverture du nouvel exercice
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le service de clôture
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def preparer_cloture(self) -> Dict:
        """
        Prépare la clôture en calculant les soldes des comptes de gestion
        
        Returns:
            Dictionnaire avec les soldes à clôturer
        """
        # Récupérer les soldes des comptes de gestion (classes 6 et 7)
        resultats = {
            "charges": [],
            "produits": [],
            "total_charges": Decimal(0),
            "total_produits": Decimal(0),
            "resultat": Decimal(0)
        }
        
        for code, compte in self.moteur.comptes_index.items():
            if compte.classe == "6":  # Charges
                solde = self.moteur.calculer_solde_compte(code)
                if solde != 0:
                    resultats["charges"].append({
                        "code": code,
                        "libelle": compte.libelle,
                        "solde": solde
                    })
                    resultats["total_charges"] += solde
            
            elif compte.classe == "7":  # Produits
                solde = self.moteur.calculer_solde_compte(code)
                if solde != 0:
                    resultats["produits"].append({
                        "code": code,
                        "libelle": compte.libelle,
                        "solde": solde
                    })
                    resultats["total_produits"] += solde
        
        resultats["resultat"] = resultats["total_produits"] - resultats["total_charges"]
        
        return resultats
    
    def cloturer_comptes_gestion(self, date_cloture: date) -> Ecriture:
        """
        Clôture les comptes de gestion (classes 6 et 7)
        
        Args:
            date_cloture: Date de clôture
            
        Returns:
            Écriture de clôture
        """
        preparation = self.preparer_cloture()
        
        lignes = []
        
        # Clôture des comptes de charges (on les crédite)
        for charge in preparation["charges"]:
            lignes.append(LigneEcriture(
                compte=charge["code"],
                credit=charge["solde"]
            ))
        
        # Clôture des comptes de produits (on les débite)
        for produit in preparation["produits"]:
            lignes.append(LigneEcriture(
                compte=produit["code"],
                debit=produit["solde"]
            ))
        
        # Résultat
        if preparation["resultat"] >= 0:
            # Bénéfice
            lignes.append(LigneEcriture(
                compte="131",  # Résultat net bénéfice
                credit=preparation["resultat"]
            ))
        else:
            # Perte
            lignes.append(LigneEcriture(
                compte="139",  # Résultat net perte
                debit=abs(preparation["resultat"])
            ))
        
        ecriture = Ecriture(
            date=date_cloture,
            libelle="Clôture des comptes de gestion",
            journal="OD",
            lignes=lignes
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def affecter_resultat(self, date_affectation: date, 
                          reserve_legale: Decimal = None) -> Ecriture:
        """
        Affecte le résultat (après approbation)
        
        Args:
            date_affectation: Date d'affectation
            reserve_legale: Montant à affecter à la réserve légale (None = 5% du bénéfice)
            
        Returns:
            Écriture d'affectation
        """
        # Récupérer le solde du compte 131 ou 139
        solde_benefice = self.moteur.calculer_solde_compte("131")
        solde_perte = self.moteur.calculer_solde_compte("139")
        
        if solde_benefice > 0:
            return self._affecter_benefice(
                date_affectation, solde_benefice, reserve_legale
            )
        elif solde_perte > 0:
            return self._affecter_perte(date_affectation, solde_perte)
        else:
            raise ValueError("Pas de résultat à affecter")
    
    def _affecter_benefice(self, date_affectation: date, 
                           benefice: Decimal, reserve_legale: Decimal = None) -> Ecriture:
        """Affecte un bénéfice"""
        if reserve_legale is None:
            reserve_legale = benefice * Decimal(0.05)
        
        reste = benefice - reserve_legale
        
        lignes = [
            LigneEcriture(compte="131", debit=benefice),
            LigneEcriture(compte="111", credit=reserve_legale),  # Réserve légale
            LigneEcriture(compte="121", credit=reste)  # Report à nouveau créditeur
        ]
        
        ecriture = Ecriture(
            date=date_affectation,
            libelle="Affectation du résultat",
            journal="OD",
            lignes=lignes
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def _affecter_perte(self, date_affectation: date, perte: Decimal) -> Ecriture:
        """Affecte une perte"""
        lignes = [
            LigneEcriture(compte="139", credit=perte),
            LigneEcriture(compte="129", debit=perte)  # Report à nouveau débiteur
        ]
        
        ecriture = Ecriture(
            date=date_affectation,
            libelle="Affectation de la perte",
            journal="OD",
            lignes=lignes
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def fermer_exercice(self, nouvel_exercice: Exercice) -> Exercice:
        """
        Ferme l'exercice courant et ouvre le suivant
        
        Args:
            nouvel_exercice: Le nouvel exercice à ouvrir
            
        Returns:
            Le nouvel exercice
        """
        # Clôturer l'exercice courant
        self.moteur.exercice.cloturer(date.today())
        
        # Remplacer l'exercice dans le moteur
        self.moteur.exercice = nouvel_exercice
        
        return nouvel_exercice
    
    