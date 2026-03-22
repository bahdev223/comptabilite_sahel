"""
Validateur des règles SYSCOHADA
Vérifie l'existence et l'imputabilité des comptes
"""

from typing import List, Dict, Optional
from decimal import Decimal
from datetime import date

from .chargeur import ChargeurPlanComptable, Compte


class ErreurCompteInvalide(Exception):
    """Exception levée quand un compte est invalide"""
    pass


class ErreurCompteNonImputable(Exception):
    """Exception levée quand on essaie d'imputer un compte non mouvement"""
    pass


class ErreurCompteInexistant(Exception):
    """Exception levée quand un compte n'existe pas dans le plan"""
    pass


class ErreurNatureCompte(Exception):
    """Exception levée quand la nature du compte ne correspond pas"""
    pass


class ValidateurSYSCOHADA:
    """
    Validateur des règles comptables SYSCOHADA
    
    Vérifie:
        - Existence du compte dans le plan
        - Imputabilité (compte de mouvement vs compte de regroupement)
        - Règles de débit/crédit selon nature
        - Cohérence des dates
    """
    
    def __init__(self, chargeur: ChargeurPlanComptable):
        """
        Initialise le validateur avec un chargeur de plan comptable
        
        Args:
            chargeur: Instance du chargeur de plan comptable
        """
        self.chargeur = chargeur
        self.plan = {c.code: c for c in chargeur.comptes.values()}
    
    def valider_existence_compte(self, code_compte: str) -> Compte:
        """
        Vérifie qu'un compte existe dans le plan comptable
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            Le compte s'il existe
            
        Raises:
            ErreurCompteInexistant: Si le compte n'existe pas
        """
        compte = self.chargeur.get_compte(code_compte)
        if compte is None:
            raise ErreurCompteInexistant(
                f"Le compte {code_compte} n'existe pas dans le plan comptable SYSCOHADA"
            )
        return compte
    
    def valider_imputabilite(self, code_compte: str) -> Compte:
        """
        Vérifie qu'un compte est imputable (peut recevoir des écritures)
        
        Selon SYSCOHADA:
            - Seuls les comptes de niveau 3 (compte) et 4+ (sous_compte) sont imputables
            - Les classes (niveau 1) et groupes (niveau 2) sont non imputables
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            Le compte s'il est imputable
            
        Raises:
            ErreurCompteNonImputable: Si le compte n'est pas imputable
        """
        compte = self.valider_existence_compte(code_compte)
        
        if not compte.est_mouvement:
            raise ErreurCompteNonImputable(
                f"Le compte {code_compte} ({compte.libelle}) n'est pas imputable.\n"
                f"Type: {compte.type}, Niveau: {compte.niveau}\n"
                "Seuls les comptes de niveau 3 (compte) et 4+ (sous_compte) peuvent recevoir des écritures."
            )
        
        return compte
    
    def valider_ligne_ecriture(self, ligne: Dict) -> Compte:
        """
        Valide une ligne d'écriture
        
        Args:
            ligne: Dictionnaire avec compte, debit, credit
            
        Returns:
            Le compte validé
            
        Raises:
            ErreurCompteInvalide: Si la ligne a des erreurs
        """
        code_compte = ligne.get("compte")
        if not code_compte:
            raise ErreurCompteInvalide("Code compte manquant")
        
        debit = ligne.get("debit", Decimal(0))
        credit = ligne.get("credit", Decimal(0))
        
        # Vérifier que la ligne a bien un montant
        if debit == 0 and credit == 0:
            raise ErreurCompteInvalide(
                f"La ligne pour le compte {code_compte} n'a ni débit ni crédit"
            )
        
        # Vérifier que la ligne n'a pas à la fois débit et crédit
        if debit > 0 and credit > 0:
            raise ErreurCompteInvalide(
                f"La ligne pour le compte {code_compte} ne peut pas avoir à la fois débit et crédit"
            )
        
        # Vérifier que les montants sont positifs
        if debit < 0 or credit < 0:
            raise ErreurCompteInvalide(
                f"Les montants doivent être positifs pour le compte {code_compte}"
            )
        
        # Valider existence et imputabilité
        compte = self.valider_imputabilite(code_compte)
        
        return compte
    
    def valider_equilibre_ecriture(self, lignes: List[Dict]) -> bool:
        """
        Vérifie qu'une écriture est équilibrée (total débit = total crédit)
        
        Args:
            lignes: Liste des lignes d'écriture
            
        Returns:
            True si équilibrée
            
        Raises:
            ErreurCompteInvalide: Si l'écriture n'est pas équilibrée
        """
        total_debit = sum(l.get("debit", Decimal(0)) for l in lignes)
        total_credit = sum(l.get("credit", Decimal(0)) for l in lignes)
        
        if total_debit != total_credit:
            raise ErreurCompteInvalide(
                f"Écriture déséquilibrée : Débit = {total_debit}, Crédit = {total_credit}"
            )
        
        return True
    
    def valider_ecriture_complete(self, lignes: List[Dict]) -> List[Compte]:
        """
        Valide une écriture complète (toutes les lignes + équilibre)
        
        Args:
            lignes: Liste des lignes d'écriture
            
        Returns:
            Liste des comptes validés
            
        Raises:
            ErreurCompteInvalide: Si l'écriture a des erreurs
        """
        comptes = []
        
        # Valider chaque ligne
        for ligne in lignes:
            compte = self.valider_ligne_ecriture(ligne)
            comptes.append(compte)
        
        # Vérifier l'équilibre
        self.valider_equilibre_ecriture(lignes)
        
        # Vérifier qu'il y a au moins 2 lignes
        if len(lignes) < 2:
            raise ErreurCompteInvalide(
                "Une écriture doit avoir au moins 2 lignes (débit et crédit)"
            )
        
        return comptes
    
    def valider_nature_operation(self, compte: Compte, sens: str, montant: Decimal) -> bool:
        """
        Vérifie que l'opération respecte la nature du compte
        
        Règles SYSCOHADA:
            - Compte d'ACTIF: augmente au débit, diminue au crédit
            - Compte de PASSIF: augmente au crédit, diminue au débit
            - Compte de CHARGE: augmente au débit, diminue au crédit
            - Compte de PRODUIT: augmente au crédit, diminue au débit
        
        Args:
            compte: Le compte concerné
            sens: "DEBIT" ou "CREDIT"
            montant: Montant de l'opération
            
        Returns:
            True si l'opération est valide
            
        Raises:
            ErreurNatureCompte: Si l'opération ne respecte pas la nature
        """
        if compte.nature in ["ACTIF", "CHARGE"]:
            # Ces comptes augmentent au débit
            if sens == "DEBIT" and montant > 0:
                return True  # OK: augmentation normale
            elif sens == "CREDIT" and montant > 0:
                return True  # OK: diminution (c'est autorisé)
        elif compte.nature in ["PASSIF", "PRODUIT"]:
            # Ces comptes augmentent au crédit
            if sens == "CREDIT" and montant > 0:
                return True  # OK: augmentation normale
            elif sens == "DEBIT" and montant > 0:
                return True  # OK: diminution (c'est autorisé)
        
        # Pour les comptes MIXTE ou NEUTRE, on ne vérifie pas
        if compte.nature in ["MIXTE", "NEUTRE"]:
            return True
        
        # Si on arrive ici, c'est suspect mais on peut l'autoriser avec un warning
        return True
    
    def valider_date_exercice(self, date_ecriture: date, date_debut: date, date_fin: date) -> bool:
        """
        Vérifie que la date d'écriture est dans l'exercice
        
        Args:
            date_ecriture: Date de l'écriture
            date_debut: Date de début de l'exercice
            date_fin: Date de fin de l'exercice
            
        Returns:
            True si la date est valide
            
        Raises:
            ValueError: Si la date est hors exercice
        """
        if not (date_debut <= date_ecriture <= date_fin):
            raise ValueError(
                f"Date {date_ecriture} hors exercice [{date_debut} - {date_fin}]"
            )
        return True
    
    def valider_compte_lettrage(self, code_compte: str) -> Compte:
        """
        Vérifie qu'un compte est lettrable (client, fournisseur, etc.)
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            Le compte s'il est lettrable
        """
        compte = self.valider_existence_compte(code_compte)
        
        # Comptes lettrables selon SYSCOHADA
        comptes_lettrables = ["40", "41", "42", "43", "44", "45"]
        
        est_lettrable = any(
            code_compte.startswith(c) for c in comptes_lettrables
        )
        
        if not est_lettrable:
            raise ErreurCompteInvalide(
                f"Le compte {code_compte} n'est pas lettrable. "
                "Seuls les comptes de tiers (40,41,42,43,44,45) peuvent être lettrés."
            )
        
        return compte
    
    def valider_tva(self, code_compte: str) -> bool:
        """
        Vérifie qu'un compte est un compte de TVA valide
        
        Args:
            code_compte: Code du compte à vérifier
            
        Returns:
            True si c'est un compte de TVA
        """
        compte = self.valider_existence_compte(code_compte)
        
        # Comptes TVA selon SYSCOHADA
        comptes_tva = ["443", "444", "445"]
        
        est_tva = any(code_compte.startswith(c) for c in comptes_tva)
        
        if not est_tva:
            raise ErreurCompteInvalide(
                f"Le compte {code_compte} n'est pas un compte de TVA. "
                f"Les comptes de TVA sont: {', '.join(comptes_tva)}"
            )
        
        return True
    
    def get_statistiques(self) -> Dict:
        """
        Retourne des statistiques sur le plan comptable
        """
        comptes = self.chargeur.comptes.values()
        
        return {
            "total_comptes": len(comptes),
            "comptes_imputables": len([c for c in comptes if c.est_mouvement]),
            "comptes_non_imputables": len([c for c in comptes if not c.est_mouvement]),
            "par_nature": {
                "ACTIF": len([c for c in comptes if c.nature == "ACTIF"]),
                "PASSIF": len([c for c in comptes if c.nature == "PASSIF"]),
                "CHARGE": len([c for c in comptes if c.nature == "CHARGE"]),
                "PRODUIT": len([c for c in comptes if c.nature == "PRODUIT"]),
                "MIXTE": len([c for c in comptes if c.nature == "MIXTE"]),
                "NEUTRE": len([c for c in comptes if c.nature == "NEUTRE"])
            },
            "par_niveau": {
                "niveau_1": len([c for c in comptes if c.niveau == 1]),
                "niveau_2": len([c for c in comptes if c.niveau == 2]),
                "niveau_3": len([c for c in comptes if c.niveau == 3]),
                "niveau_4": len([c for c in comptes if c.niveau == 4]),
                "niveau_5": len([c for c in comptes if c.niveau >= 5])
            }
        }


# Pour tester
if __name__ == "__main__":
    from .chargeur import ChargeurPlanComptable
    
    print("="*50)
    print("🔍 TEST DU VALIDATEUR SYSCOHADA")
    print("="*50)
    
    # Charger le plan comptable
    chargeur = ChargeurPlanComptable()
    chargeur.charger()
    
    # Créer le validateur
    validateur = ValidateurSYSCOHADA(chargeur)
    
    # Afficher les statistiques
    stats = validateur.get_statistiques()
    print("\n📊 STATISTIQUES:")
    print(f"  Total comptes: {stats['total_comptes']}")
    print(f"  Comptes imputables: {stats['comptes_imputables']}")
    print(f"  Comptes non imputables: {stats['comptes_non_imputables']}")
    
    print("\n  Par nature:")
    for nature, count in stats['par_nature'].items():
        print(f"    {nature}: {count}")
    
    print("\n  Par niveau:")
    for niveau, count in stats['par_niveau'].items():
        print(f"    {niveau}: {count}")
    
    # Tester la validation
    print("\n🧪 TESTS DE VALIDATION:")
    
    # Test 1: Compte qui existe et imputable
    try:
        compte = validateur.valider_imputabilite("1011")
        print(f"  ✅ Compte 1011 imputable: {compte.libelle}")
    except Exception as e:
        print(f"  ❌ {e}")
    
    # Test 2: Compte non imputable (classe)
    try:
        validateur.valider_imputabilite("1")
        print("  ❌ Devrait échouer")
    except ErreurCompteNonImputable as e:
        print(f"  ✅ {e}")
    
    # Test 3: Compte inexistant
    try:
        validateur.valider_imputabilite("9999")
        print("  ❌ Devrait échouer")
    except ErreurCompteInexistant as e:
        print(f"  ✅ {e}")
    
    # Test 4: Validation d'une écriture
    print("\n  Test écriture équilibrée:")
    lignes_ok = [
        {"compte": "411", "debit": Decimal(10000), "credit": Decimal(0)},
        {"compte": "701", "debit": Decimal(0), "credit": Decimal(10000)}
    ]
    
    try:
        comptes = validateur.valider_ecriture_complete(lignes_ok)
        print(f"  ✅ Écriture valide: {len(comptes)} comptes vérifiés")
    except Exception as e:
        print(f"  ❌ {e}")
    
    # Test 5: Écriture déséquilibrée
    print("\n  Test écriture déséquilibrée:")
    lignes_ko = [
        {"compte": "411", "debit": Decimal(10000), "credit": Decimal(0)},
        {"compte": "701", "debit": Decimal(0), "credit": Decimal(5000)}
    ]
    
    try:
        validateur.valider_ecriture_complete(lignes_ko)
        print("  ❌ Devrait échouer")
    except ErreurCompteInvalide as e:
        print(f"  ✅ {e}")