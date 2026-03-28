"""
Service de saisie des écritures courantes
"""

from datetime import date
from decimal import Decimal
from typing import Optional, List

from ..modeles import Ecriture, LigneEcriture, Tiers, Exercice
from ..noyau import MoteurComptable
from ..syscohada import ValidateurSYSCOHADA


class ServiceSaisie:
    """
    Service de saisie des écritures comptables courantes
    
    Simplifie la saisie des opérations courantes:
        - Ventes
        - Achats
        - Paiements
        - Règlements
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le service de saisie
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
        self.validateur = ValidateurSYSCOHADA(moteur.chargeur)
    
    def saisir_vente(self, date_ecriture: date, client: Tiers,
                     montant: Decimal, compte_vente: str = "701",
                     tva: Decimal = Decimal(0)) -> Ecriture:
        """
        Saisie une vente client
        
        Args:
            date_ecriture: Date de la vente
            client: Client
            montant: Montant HT
            compte_vente: Compte de vente (701 par défaut)
            tva: Montant de TVA
            
        Returns:
            Écriture enregistrée
        """
        lignes = [
            LigneEcriture(compte=client.compte, debit=montant + tva),
            LigneEcriture(compte=compte_vente, credit=montant)
        ]
        
        # Ajouter la TVA si présente
        if tva > 0:
            lignes.append(LigneEcriture(compte="443", credit=tva))
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=f"Vente à {client.nom}",
            journal="VN",
            lignes=lignes
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def saisir_achat(self, date_ecriture: date, fournisseur: Tiers,
                     montant: Decimal, compte_achat: str = "601",
                     tva: Decimal = Decimal(0)) -> Ecriture:
        """
        Saisie un achat fournisseur
        
        Args:
            date_ecriture: Date de l'achat
            fournisseur: Fournisseur
            montant: Montant HT
            compte_achat: Compte d'achat (601 par défaut)
            tva: Montant de TVA récupérable
            
        Returns:
            Écriture enregistrée
        """
        lignes = [
            LigneEcriture(compte=compte_achat, debit=montant),
            LigneEcriture(compte=fournisseur.compte, credit=montant + tva)
        ]
        
        # Ajouter la TVA si présente
        if tva > 0:
            lignes.append(LigneEcriture(compte="445", debit=tva))
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=f"Achat à {fournisseur.nom}",
            journal="AC",
            lignes=lignes
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def saisir_paiement_client(self, date_ecriture: date, client: Tiers,
                                montant: Decimal, mode: str = "BQ") -> Ecriture:
        """
        Saisie un paiement client
        
        Args:
            date_ecriture: Date du paiement
            client: Client
            montant: Montant payé
            mode: Mode de paiement (BQ, CA)
            
        Returns:
            Écriture enregistrée
        """
        compte_tresorerie = "521" if mode == "BQ" else "571"
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=f"Paiement de {client.nom}",
            journal=mode,
            lignes=[
                LigneEcriture(compte=compte_tresorerie, debit=montant),
                LigneEcriture(compte=client.compte, credit=montant)
            ]
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def saisir_paiement_fournisseur(self, date_ecriture: date, fournisseur: Tiers,
                                     montant: Decimal, mode: str = "BQ") -> Ecriture:
        """
        Saisie un paiement fournisseur
        
        Args:
            date_ecriture: Date du paiement
            fournisseur: Fournisseur
            montant: Montant payé
            mode: Mode de paiement (BQ, CA)
            
        Returns:
            Écriture enregistrée
        """
        compte_tresorerie = "521" if mode == "BQ" else "571"
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=f"Paiement à {fournisseur.nom}",
            journal=mode,
            lignes=[
                LigneEcriture(compte=fournisseur.compte, debit=montant),
                LigneEcriture(compte=compte_tresorerie, credit=montant)
            ]
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def saisir_salaire(self, date_ecriture: date, personnel: Tiers,
                       salaire_brut: Decimal, charges: Decimal) -> Ecriture:
        """
        Saisie un salaire
        
        Args:
            date_ecriture: Date du paiement
            personnel: Personnel
            salaire_brut: Salaire brut
            charges: Charges sociales
            
        Returns:
            Écriture enregistrée
        """
        net_a_payer = salaire_brut - charges
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=f"Salaire de {personnel.nom}",
            journal="OD",
            lignes=[
                LigneEcriture(compte="661", debit=salaire_brut),
                LigneEcriture(compte="664", debit=charges),
                LigneEcriture(compte=personnel.compte, credit=net_a_payer),
                LigneEcriture(compte="431", credit=charges)
            ]
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    def saisir_od(self, date_ecriture: date, libelle: str,
                  lignes: List[dict]) -> Ecriture:
        """
        Saisie une opération diverse (OD)
        
        Args:
            date_ecriture: Date de l'opération
            libelle: Libellé
            lignes: Liste des lignes [{"compte": "xxx", "debit": 0, "credit": 0}]
            
        Returns:
            Écriture enregistrée
        """
        lignes_ecriture = []
        for ligne in lignes:
            lignes_ecriture.append(
                LigneEcriture(
                    compte=ligne["compte"],
                    debit=Decimal(ligne.get("debit", 0)),
                    credit=Decimal(ligne.get("credit", 0))
                )
            )
        
        ecriture = Ecriture(
            date=date_ecriture,
            libelle=libelle,
            journal="OD",
            lignes=lignes_ecriture
        )
        
        return self.moteur.enregistrer_ecriture(ecriture)
    
    