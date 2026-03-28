#modeles\compte.py
"""
Modèle de compte comptable
"""


from dataclasses import dataclass, field
from typing import Optional, List
from decimal import Decimal


@dataclass
class Compte:
    """
    Modèle de compte comptable SYSCOHADA
    
    Attributs:
        code: Numéro du compte (ex: "1011")
        libelle: Intitulé du compte
        nature: ACTIF, PASSIF, CHARGE, PRODUIT, MIXTE, NEUTRE
        sens: Sens normal d'augmentation (DEBIT, CREDIT, MIXTE)
        parent: Code du compte parent (None si compte racine)
        niveau: Niveau hiérarchique (1 à 5)
        type: classe, groupe, compte, sous_compte
        est_mouvement: True si on peut passer des écritures
        categorie: bilan, resultat, hors_bilan
        actif: True si compte actif
    """
    code: str
    libelle: str
    nature: str  # ACTIF, PASSIF, CHARGE, PRODUIT, MIXTE, NEUTRE
    sens: str    # DEBIT, CREDIT, MIXTE
    parent: Optional[str] = None
    niveau: int = 1
    type: str = "compte"  # classe, groupe, compte, sous_compte
    est_mouvement: bool = True
    categorie: str = "bilan"  # bilan, resultat, hors_bilan
    actif: bool = True
    
    def __str__(self) -> str:
        return f"{self.code} - {self.libelle}"
    
    @property
    def classe(self) -> str:
        """Retourne la classe (premier chiffre du code)"""
        return self.code[0] if self.code else ""
    
    @property
    def est_racine(self) -> bool:
        """Vérifie si c'est un compte racine"""
        return self.parent is None
    
    @property
    def est_agrege(self) -> bool:
        """Vérifie si c'est un compte agrégé (a des enfants)"""
        return self.type in ["classe", "groupe"]
    
    @property
    def est_lettrable(self) -> bool:
        """Vérifie si le compte est lettrable (client/fournisseur)"""
        comptes_lettrables = ["40", "41", "42", "43", "44", "45"]
        return any(self.code.startswith(c) for c in comptes_lettrables)
    
    @property
    def est_tva(self) -> bool:
        """Vérifie si c'est un compte de TVA"""
        comptes_tva = ["443", "444", "445"]
        return any(self.code.startswith(c) for c in comptes_tva)
    
    def get_solde_normal(self) -> str:
        """
        Retourne le sens normal du solde selon SYSCOHADA
        ACTIF et CHARGE → solde débiteur normal
        PASSIF et PRODUIT → solde créditeur normal
        """
        if self.nature in ["ACTIF", "CHARGE"]:
            return "DEBIT"
        elif self.nature in ["PASSIF", "PRODUIT"]:
            return "CREDIT"
        return "MIXTE"
    
    # ✅ UNE SEULE DÉFINITION DE calculer_solde
    def calculer_solde(self, total_debit: Decimal, total_credit: Decimal) -> Decimal:
        """
        Calcule le solde du compte selon sa nature
        
        Args:
            total_debit: Total des débits
            total_credit: Total des crédits
            
        Returns:
            Solde calculé
        """
        if self.nature in ["ACTIF", "CHARGE"]:
            return total_debit - total_credit
        else:
            # PASSIF, PRODUIT, MIXTE, NEUTRE
            return total_credit - total_debit
        
        