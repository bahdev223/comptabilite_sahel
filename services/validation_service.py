"""
Service de validation des règles comptables
"""

from decimal import Decimal
from typing import List, Dict, Optional
from datetime import date

from ..modeles import Ecriture, LigneEcriture, Tiers, Exercice
from ..noyau import MoteurComptable
from ..syscohada import ValidateurSYSCOHADA, ErreurCompteNonImputable, ErreurCompteInexistant


class ServiceValidation:
    """
    Service de validation des règles comptables
    
    Vérifie:
        - Règles spécifiques SYSCOHADA
        - Cohérence des opérations
        - Plafonds et limites
        - TVA
        - Lettrage
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le service de validation
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
        self.validateur = ValidateurSYSCOHADA(moteur.chargeur)
    
    # =========================================================
    # VALIDATION DES COMPTES
    # =========================================================
    
    def valider_compte_tiers(self, tiers: Tiers) -> bool:
        """
        Valide qu'un tiers a un compte valide
        
        Args:
            tiers: Le tiers à valider
            
        Returns:
            True si valide
        """
        try:
            self.validateur.valider_imputabilite(tiers.compte)
            return True
        except ErreurCompteNonImputable:
            return False
    
    def valider_compte_existe(self, code_compte: str) -> bool:
        """
        Vérifie qu'un compte existe
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            True si le compte existe
        """
        try:
            self.validateur.valider_existence_compte(code_compte)
            return True
        except ErreurCompteInexistant:
            return False
    
    def valider_compte_mouvement(self, code_compte: str) -> bool:
        """
        Vérifie qu'un compte est imputable (peut recevoir des écritures)
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            True si le compte est imputable
        """
        try:
            self.validateur.valider_imputabilite(code_compte)
            return True
        except (ErreurCompteNonImputable, ErreurCompteInexistant):
            return False
    
    # =========================================================
    # VALIDATION DES ÉCRITURES
    # =========================================================
    
    def valider_ecriture(self, ecriture: Ecriture) -> List[str]:
        """
        Valide une écriture avant enregistrement
        
        Args:
            ecriture: L'écriture à valider
            
        Returns:
            Liste des erreurs trouvées (vide si tout est bon)
        """
        erreurs = []
        
        # 1. Vérifier qu'il y a au moins 2 lignes
        if len(ecriture.lignes) < 2:
            erreurs.append("Une écriture doit avoir au moins 2 lignes")
        
        # 2. Vérifier l'équilibre
        if not ecriture.est_equilibree:
            erreurs.append(
                f"Écriture déséquilibrée: Débit={ecriture.total_debit}, "
                f"Crédit={ecriture.total_credit}"
            )
        
        # 3. Vérifier chaque ligne
        for ligne in ecriture.lignes:
            erreurs.extend(self._valider_ligne_ecriture(ligne))
        
        return erreurs
    
    def _valider_ligne_ecriture(self, ligne: LigneEcriture) -> List[str]:
        """
        Valide une ligne d'écriture
        
        Args:
            ligne: La ligne à valider
            
        Returns:
            Liste des erreurs
        """
        erreurs = []
        
        # Vérifier que le compte existe
        if not self.valider_compte_existe(ligne.compte):
            erreurs.append(f"Le compte {ligne.compte} n'existe pas")
            return erreurs
        
        # Vérifier que le compte est imputable
        if not self.valider_compte_mouvement(ligne.compte):
            compte = self.moteur.comptes_index.get(ligne.compte)
            erreurs.append(
                f"Le compte {ligne.compte} ({compte.libelle if compte else ''}) "
                f"n'est pas imputable (niveau {compte.niveau if compte else '?'})"
            )
        
        # Vérifier que la ligne n'a pas à la fois débit et crédit
        if ligne.debit > 0 and ligne.credit > 0:
            erreurs.append(
                f"La ligne du compte {ligne.compte} ne peut pas avoir "
                f"à la fois débit et crédit"
            )
        
        # Vérifier que les montants sont positifs
        if ligne.debit < 0 or ligne.credit < 0:
            erreurs.append(f"Les montants doivent être positifs pour le compte {ligne.compte}")
        
        return erreurs
    
    # =========================================================
    # VALIDATION DES EXERCICES
    # =========================================================
    
    def valider_exercice_ouvert(self, exercice: Exercice) -> bool:
        """
        Vérifie qu'un exercice est ouvert
        
        Args:
            exercice: L'exercice à vérifier
            
        Returns:
            True si ouvert
        """
        return not exercice.cloture
    
    def valider_date_exercice(self, date_ecriture: date, exercice: Exercice) -> bool:
        """
        Vérifie qu'une date est dans l'exercice
        
        Args:
            date_ecriture: Date à vérifier
            exercice: Exercice
            
        Returns:
            True si la date est dans l'exercice
        """
        return exercice.contient_date(date_ecriture)
    
    def valider_sequence_exercices(self, exercices: List[Exercice]) -> List[str]:
        """
        Valide la continuité des exercices
        
        Args:
            exercices: Liste des exercices
            
        Returns:
            Liste des anomalies
        """
        anomalies = []
        exercices_tries = sorted(exercices, key=lambda e: e.date_debut)
        
        for i in range(len(exercices_tries) - 1):
            actuel = exercices_tries[i]
            suivant = exercices_tries[i + 1]
            
            # Vérifier que l'exercice suivant commence après le précédent
            if suivant.date_debut <= actuel.date_fin:
                anomalies.append(
                    f"Les exercices {actuel.code} et {suivant.code} se chevauchent"
                )
            
            # Vérifier qu'il n'y a pas de trou
            if (suivant.date_debut - actuel.date_fin).days > 1:
                anomalies.append(
                    f"Trou entre les exercices {actuel.code} (fin {actuel.date_fin}) "
                    f"et {suivant.code} (début {suivant.date_debut})"
                )
        
        return anomalies
    
    # =========================================================
    # VALIDATION DES COMPTES DE GESTION
    # =========================================================
    
    def valider_balance_avant_cloture(self) -> List[str]:
        """
        Valide la balance avant clôture
        
        Returns:
            Liste des anomalies trouvées
        """
        anomalies = []
        
        # Vérifier l'équilibre général
        total_debit = sum(e.total_debit for e in self.moteur.ecritures)
        total_credit = sum(e.total_credit for e in self.moteur.ecritures)
        
        if total_debit != total_credit:
            anomalies.append(
                f"Balance générale déséquilibrée: Débit={total_debit}, Crédit={total_credit}"
            )
        
        # Vérifier chaque exercice
        # TODO: Vérifier par exercice
        
        return anomalies
    
    def verifier_caisses(self, date_fin: Optional[date] = None) -> List[str]:
        """
        Vérifie la cohérence des caisses
        
        Args:
            date_fin: Date de fin (défaut: aujourd'hui)
            
        Returns:
            Liste des anomalies
        """
        anomalies = []
        
        if date_fin is None:
            date_fin = date.today()
        
        # Récupérer les soldes des comptes de caisse (57)
        solde_caisse = self.moteur.calculer_solde_compte("57", date_fin)
        
        # Récupérer les soldes des comptes de banque (52)
        solde_banque = self.moteur.calculer_solde_compte("52", date_fin)
        
        # Vérifier que les soldes ne sont pas négatifs
        if solde_caisse < 0:
            anomalies.append(f"Solde caisse négatif: {solde_caisse:,.0f} FCFA")
        
        if solde_banque < 0:
            anomalies.append(f"Solde banque négatif: {solde_banque:,.0f} FCFA")
        
        return anomalies
    
    def verifier_tva(self, date_debut: date, date_fin: date) -> List[str]:
        """Vérifie la cohérence de la TVA"""
        anomalies = []
        
        try:
            # TVA collectée (compte 443)
            tva_collectee = self._calculer_mouvement_compte("443", date_debut, date_fin, sens="credit")
        except ErreurCompteInexistant:
            tva_collectee = Decimal(0)
        
        try:
            # TVA déductible (compte 445)
            tva_deductible = self._calculer_mouvement_compte("445", date_debut, date_fin, sens="debit")
        except ErreurCompteInexistant:
            tva_deductible = Decimal(0)
        
        try:
            # TVA due (compte 4441)
            tva_due = self._calculer_solde_compte("4441", date_fin)
        except ErreurCompteInexistant:
            tva_due = Decimal(0)
        
        # Vérification: TVA due = TVA collectée - TVA déductible
        tva_calculee = tva_collectee - tva_deductible
        
        if abs(tva_due - tva_calculee) > 1 and (tva_due != 0 or tva_calculee != 0):
            anomalies.append(
                f"TVA incohérente: Due={tva_due:,.0f}, "
                f"Calculée={tva_calculee:,.0f} (Collectée={tva_collectee:,.0f}, "
                f"Déductible={tva_deductible:,.0f})"
            )
        
        return anomalies
    
    def _calculer_mouvement_compte(self, code_compte: str, 
                                    date_debut: date, date_fin: date,
                                    sens: str = "debit") -> Decimal:
        """
        Calcule le mouvement d'un compte sur une période
        
        Args:
            code_compte: Code du compte
            date_debut: Date de début
            date_fin: Date de fin
            sens: "debit" ou "credit"
            
        Returns:
            Total des mouvements
        """
        total = Decimal(0)
        
        for ecriture in self.moteur.ecritures:
            if ecriture.date < date_debut or ecriture.date > date_fin:
                continue
            
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    if sens == "debit":
                        total += ligne.debit
                    else:
                        total += ligne.credit
        
        return total
    
    def _calculer_solde_compte(self, code_compte: str, date_fin: date) -> Decimal:
        """Calcule le solde d'un compte à une date donnée"""
        return self.moteur.calculer_solde_compte(code_compte, date_fin)
    
    # =========================================================
    # VALIDATION DES ÉCRITURES SPÉCIFIQUES
    # =========================================================
    
    def verifier_ecriture_tiers(self, ecriture: Ecriture) -> List[str]:
        """
        Vérifie qu'une écriture concernant un tiers a bien les comptes correspondants
        
        Args:
            ecriture: L'écriture à vérifier
            
        Returns:
            Liste des anomalies
        """
        anomalies = []
        
        for ligne in ecriture.lignes:
            compte = self.moteur.comptes_index.get(ligne.compte)
            if compte and compte.est_lettrable:
                # Vérifier qu'il y a un tiers associé
                # TODO: Implémenter la vérification des tiers
                pass
        
        return anomalies
    
    def verifier_ecriture_tva(self, ecriture: Ecriture) -> List[str]:
        """
        Vérifie qu'une écriture avec TVA a bien tous les comptes nécessaires
        
        Args:
            ecriture: L'écriture à vérifier
            
        Returns:
            Liste des anomalies
        """
        anomalies = []
        
        comptes_tva = []
        comptes_hors_tva = []
        
        for ligne in ecriture.lignes:
            compte = self.moteur.comptes_index.get(ligne.compte)
            if compte and compte.est_tva:
                comptes_tva.append(ligne)
            else:
                comptes_hors_tva.append(ligne)
        
        # Si TVA présente, vérifier qu'il y a un compte de TVA
        if comptes_tva and len(comptes_tva) != 1:
            anomalies.append(
                f"Écriture avec {len(comptes_tva)} comptes de TVA. "
                f"Une écriture ne doit avoir qu'un seul compte de TVA."
            )
        
        return anomalies
    
    # =========================================================
    # RAPPORTS DE VALIDATION
    # =========================================================
    
    def generer_rapport_validation(self) -> Dict:
        """
        Génère un rapport complet de validation
        
        Returns:
            Dictionnaire avec tous les résultats de validation
        """
        rapport = {
            "date_generation": date.today().isoformat(),
            "exercice_courant": self.moteur.exercice.code if self.moteur.exercice else None,
            "total_ecritures": len(self.moteur.ecritures),
            "total_lignes": sum(len(e.lignes) for e in self.moteur.ecritures),
            "anomalies": {
                "balance": self.valider_balance_avant_cloture(),
                "caisses": self.verifier_caisses(),
                "comptes_inexistants": self._verifier_comptes_inexistants(),
                "comptes_non_imputables": self._verifier_comptes_non_imputables()
            }
        }
        
        return rapport
    
    def _verifier_comptes_inexistants(self) -> List[str]:
        """
        Vérifie qu'il n'y a pas d'écritures sur des comptes inexistants
        
        Returns:
            Liste des comptes inexistants utilisés
        """
        comptes_utilises = set()
        
        for ecriture in self.moteur.ecritures:
            for ligne in ecriture.lignes:
                comptes_utilises.add(ligne.compte)
        
        comptes_inexistants = []
        for code in comptes_utilises:
            if code not in self.moteur.comptes_index:
                comptes_inexistants.append(code)
        
        return comptes_inexistants
    
    def _verifier_comptes_non_imputables(self) -> List[str]:
        """
        Vérifie qu'il n'y a pas d'écritures sur des comptes non imputables
        
        Returns:
            Liste des comptes non imputables utilisés
        """
        comptes_non_imputables = []
        
        for ecriture in self.moteur.ecritures:
            for ligne in ecriture.lignes:
                compte = self.moteur.comptes_index.get(ligne.compte)
                if compte and not compte.est_mouvement:
                    comptes_non_imputables.append(ligne.compte)
        
        return list(set(comptes_non_imputables))
    
    def afficher_rapport(self):
        """
        Affiche le rapport de validation
        """
        rapport = self.generer_rapport_validation()
        
        print("\n" + "="*60)
        print("📋 RAPPORT DE VALIDATION")
        print(f"Date: {rapport['date_generation']}")
        print("="*60)
        
        print(f"\n📊 STATISTIQUES:")
        print(f"  Exercice courant: {rapport['exercice_courant']}")
        print(f"  Total écritures: {rapport['total_ecritures']}")
        print(f"  Total lignes: {rapport['total_lignes']}")
        
        print(f"\n⚠️ ANOMALIES:")
        
        anomalies = rapport['anomalies']
        
        if anomalies['balance']:
            print(f"\n  ❌ BALANCE:")
            for a in anomalies['balance']:
                print(f"     - {a}")
        else:
            print(f"\n  ✅ BALANCE: OK")
        
        if anomalies['caisses']:
            print(f"\n  ❌ CAISSES:")
            for a in anomalies['caisses']:
                print(f"     - {a}")
        else:
            print(f"\n  ✅ CAISSES: OK")
        
        if anomalies['comptes_inexistants']:
            print(f"\n  ❌ COMPTES INEXISTANTS:")
            for c in anomalies['comptes_inexistants']:
                print(f"     - {c}")
        else:
            print(f"\n  ✅ COMPTES: Tous existent")
        
        if anomalies['comptes_non_imputables']:
            print(f"\n  ❌ COMPTES NON IMPUTABLES:")
            for c in anomalies['comptes_non_imputables']:
                print(f"     - {c}")
        else:
            print(f"\n  ✅ IMPUTABILITÉ: OK")
        
        print("\n" + "="*60)
        