#comptabilite_sahel\comptabilite_sahel\noyau\moteur.py
"""
Moteur comptable principal
Gère l'enregistrement des écritures et les calculs de soldes
"""

from typing import List, Dict, Optional, Set
from decimal import Decimal
from datetime import date
from collections import defaultdict

from ..modeles import Compte, Ecriture, LigneEcriture, Exercice, Tiers
from ..syscohada import ValidateurSYSCOHADA, ChargeurPlanComptable
from .exceptions import (
    ErreurEcritureDeséquilibrée,
    ErreurExerciceCloture,
    ErreurDateHorsExercice,
    ErreurCompteInexistant,
    ErreurCompteNonImputable
)


class MoteurComptable:
    """
    Moteur comptable SYSCOHADA
    
    Fonctionnalités:
        - Enregistrement des écritures avec validation
        - Calcul des soldes (individuels et agrégés)
        - Balance générale
        - Grand livre
        - Journal général
    """
    
    def __init__(self, chargeur: ChargeurPlanComptable, exercice: Exercice):
        """
        Initialise le moteur comptable
        
        Args:
            chargeur: Chargeur du plan comptable SYSCOHADA
            exercice: Exercice comptable en cours
        """
        self.chargeur = chargeur
        self.validateur = ValidateurSYSCOHADA(chargeur)
        self.exercice = exercice
        self.ecritures: List[Ecriture] = []
        self.plan = chargeur.comptes
        
        # Index des comptes par code
        self.comptes_index = {c.code: c for c in chargeur.comptes.values()}
    
    # =========================================================
    # ENREGISTREMENT DES ÉCRITURES
    # =========================================================
    
    def enregistrer_ecriture(self, ecriture: Ecriture) -> Ecriture:
        """
        Enregistre une écriture comptable après validation
        
        Args:
            ecriture: L'écriture à enregistrer
            
        Returns:
            L'écriture enregistrée avec son ID
            
        Raises:
            ErreurEcritureDeséquilibrée: Si l'écriture n'est pas équilibrée
            ErreurExerciceCloture: Si l'exercice est clôturé
            ErreurDateHorsExercice: Si la date est hors exercice
        """
        # Vérifier l'exercice
        self._verifier_exercice_ouvert()
        self._verifier_date(ecriture.date)
        
        # Valider les lignes
        lignes_dict = [
            {"compte": l.compte, "debit": l.debit, "credit": l.credit}
            for l in ecriture.lignes
        ]
        
        try:
            comptes_valides = self.validateur.valider_ecriture_complete(lignes_dict)
        except Exception as e:
            raise ErreurEcritureDeséquilibrée(str(e))
        
        # Enregistrer
        self.ecritures.append(ecriture)
        
        return ecriture
    
    def enregistrer_ecritures(self, ecritures: List[Ecriture]) -> List[Ecriture]:
        """
        Enregistre plusieurs écritures en une seule transaction
        
        Args:
            ecritures: Liste des écritures à enregistrer
            
        Returns:
            Liste des écritures enregistrées
        """
        resultats = []
        for ecriture in ecritures:
            resultats.append(self.enregistrer_ecriture(ecriture))
        return resultats
    
    def _verifier_exercice_ouvert(self):
        """Vérifie que l'exercice est ouvert"""
        if self.exercice.cloture:
            raise ErreurExerciceCloture(
                f"L'exercice {self.exercice.code} est clôturé. "
                "Impossible d'enregistrer de nouvelles écritures."
            )
    
    def _verifier_date(self, date_ecriture: date):
        """Vérifie que la date est dans l'exercice"""
        if not self.exercice.contient_date(date_ecriture):
            raise ErreurDateHorsExercice(
                f"Date {date_ecriture} hors exercice "
                f"[{self.exercice.date_debut} - {self.exercice.date_fin}]"
            )
    
    # =========================================================
    # CALCUL DES SOLDES
    # =========================================================
    
    def calculer_solde_compte(self, code_compte: str, date_fin: Optional[date] = None) -> Decimal:
        """
        Calcule le solde d'un compte
        
        Args:
            code_compte: Code du compte
            date_fin: Date de fin (optionnel)
            
        Returns:
            Solde calculé
        """
        compte = self.comptes_index.get(code_compte)
        if not compte:
            raise ErreurCompteInexistant(f"Compte {code_compte} inexistant")
        
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.ecritures:
            if date_fin and ecriture.date > date_fin:
                continue
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    total_debit += ligne.debit
                    total_credit += ligne.credit
        
        return compte.calculer_solde(total_debit, total_credit)
    
    def calculer_solde_agrege(self, code_compte: str, date_fin: Optional[date] = None) -> Decimal:
        """
        Calcule le solde d'un compte agrégé en incluant tous ses enfants
        
        Args:
            code_compte: Code du compte parent
            date_fin: Date de fin (optionnel)
            
        Returns:
            Solde total des comptes enfants
        """
        compte = self.comptes_index.get(code_compte)
        if not compte:
            raise ErreurCompteInexistant(f"Compte {code_compte} inexistant")
        
        # Récupérer tous les comptes descendants
        codes_descendants = self._get_tous_descendants(code_compte)
        codes_descendants.append(code_compte)
        
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ecriture in self.ecritures:
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte in codes_descendants:
                    total_debit += ligne.debit
                    total_credit += ligne.credit
        
        return compte.calculer_solde(total_debit, total_credit)
    
    def _get_tous_descendants(self, code_parent: str) -> List[str]:
        """
        Récupère tous les codes descendants d'un compte parent
        
        Args:
            code_parent: Code du compte parent
            
        Returns:
            Liste des codes descendants
        """
        descendants = []
        
        for code, compte in self.comptes_index.items():
            if compte.parent == code_parent:
                descendants.append(code)
                # Récupérer les descendants des enfants
                descendants.extend(self._get_tous_descendants(code))
        
        return descendants
    
    # =========================================================
    # ÉTATS COMPTABLES
    # =========================================================
    
    def balance_generale(self, date_fin: Optional[date] = None) -> List[Dict]:
        """
        Génère la balance générale
        
        Args:
            date_fin: Date de fin (si None, prend toutes les dates)
            
        Returns:
            Liste des lignes de balance
        """
        resultats = []
        
        for code, compte in self.comptes_index.items():
            if not compte.est_mouvement:
                continue
            
            solde = self.calculer_solde_compte(code, date_fin)
            
            if solde != 0 or compte.niveau <= 2:
                resultats.append({
                    "code": code,
                    "libelle": compte.libelle,
                    "nature": compte.nature,
                    "niveau": compte.niveau,
                    "type": compte.type,
                    "solde": solde,
                    "sens_solde": "DEBIT" if solde > 0 else "CREDIT" if solde < 0 else "NEUTRE"
                })
        
        return resultats
    
    def balance_par_classe(self, date_fin: Optional[date] = None) -> Dict[str, List[Dict]]:
        """
        Génère la balance par classe
        
        Args:
            date_fin: Date de fin
            
        Returns:
            Dictionnaire classe -> liste de comptes
        """
        balance = self.balance_generale(date_fin)
        resultats = defaultdict(list)
        
        for ligne in balance:
            classe = ligne["code"][0]
            resultats[classe].append(ligne)
        
        return dict(resultats)
    
    def grand_livre(self, code_compte: str, date_debut: Optional[date] = None, 
                    date_fin: Optional[date] = None) -> Dict:
        """
        Génère le grand livre d'un compte
        
        Args:
            code_compte: Code du compte
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            Grand livre du compte
        """
        compte = self.comptes_index.get(code_compte)
        if not compte:
            raise ErreurCompteInexistant(f"Compte {code_compte} inexistant")
        
        mouvements = []
        solde_courant = Decimal(0)
        
        for ecriture in sorted(self.ecritures, key=lambda e: e.date):
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    # Calculer le nouveau solde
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
                "nature": compte.nature
            },
            "mouvements": mouvements,
            "solde_final": solde_courant
        }
    
    def journal_general(self, date_debut: Optional[date] = None, 
                        date_fin: Optional[date] = None) -> List[Dict]:
        """
        Génère le journal général
        
        Args:
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            Liste des écritures du journal
        """
        resultats = []
        
        for ecriture in sorted(self.ecritures, key=lambda e: e.date):
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                resultats.append({
                    "date": ecriture.date,
                    "journal": ecriture.journal,
                    "piece": ecriture.piece,
                    "libelle": ecriture.libelle,
                    "compte": ligne.compte,
                    "debit": ligne.debit,
                    "credit": ligne.credit
                })
        
        return resultats
    
    def solde_client(self, tiers: Tiers, date_fin: Optional[date] = None) -> Decimal:
        """
        Calcule le solde d'un client
        
        Args:
            tiers: Le client
            date_fin: Date de fin
            
        Returns:
            Solde du client
        """
        return self.calculer_solde_compte(tiers.compte, date_fin)
    
    # =========================================================
    # UTILITAIRES
    # =========================================================
    
    def get_ecritures_par_compte(self, code_compte: str) -> List[Dict]:
        """
        Récupère toutes les écritures d'un compte
        
        Args:
            code_compte: Code du compte
            
        Returns:
            Liste des écritures
        """
        resultats = []
        
        for ecriture in self.ecritures:
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    resultats.append({
                        "date": ecriture.date,
                        "libelle": ecriture.libelle,
                        "journal": ecriture.journal,
                        "piece": ecriture.piece,
                        "debit": ligne.debit,
                        "credit": ligne.credit
                    })
        
        return sorted(resultats, key=lambda x: x["date"])
    
    def get_statistiques(self) -> Dict:
        """
        Retourne des statistiques sur le moteur
        
        Returns:
            Dictionnaire des statistiques
        """
        total_debit = sum(e.total_debit for e in self.ecritures)
        total_credit = sum(e.total_credit for e in self.ecritures)
        
        return {
            "total_ecritures": len(self.ecritures),
            "total_lignes": sum(len(e.lignes) for e in self.ecritures),
            "total_debit": total_debit,
            "total_credit": total_credit,
            "exercice": self.exercice.code,
            "exercice_ouvert": not self.exercice.cloture,
            "comptes_utilises": len(set(
                l.compte for e in self.ecritures for l in e.lignes
            ))
        }
        
        
        
        