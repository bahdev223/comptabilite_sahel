# Comptabilite Sahel Project  C:\Users\hp\comptabilite_sahel\comptabilite_sahel\__init__.py
"""
Comptabilite Sahel - Moteur comptable SYSCOHADA
"""

__version__ = "1.0.0"


# =========================================================
# NOYAU
# =========================================================
from .noyau.moteur import MoteurComptable
from .noyau.exceptions import (
    ErreurMoteur,
    ErreurEcritureDeséquilibrée,
    ErreurExerciceCloture,
    ErreurDateHorsExercice,
    ErreurCompteInexistant,
    ErreurCompteNonImputable
)

# =========================================================
# MODÈLES
# =========================================================
from .modeles.compte import Compte
from .modeles.ecriture import Ecriture, LigneEcriture
from .modeles.exercice import Exercice
from .modeles.tiers import Tiers
from .modeles.journal import Journal


# =========================================================
# SYSCOHADA
# =========================================================
from .syscohada.chargeur import ChargeurPlanComptable
from .syscohada.validateur import (
    ValidateurSYSCOHADA,
    ErreurCompteInvalide,
    ErreurCompteNonImputable as ErrCompteNonImputable,
    ErreurCompteInexistant as ErrCompteInexistant,
    ErreurNatureCompte
)
    
# =========================================================
# SERVICES
# =========================================================
from .services.saisie_service import ServiceSaisie
from .services.validation_service import ServiceValidation
from .services.cloture_service import ServiceCloture
from .services.lettrage_service import ServiceLettrage

# =========================================================
# ÉTATS FINANCIERS
# =========================================================
from .etats.bilan import BilanGenerator
from .etats.compte_resultat import CompteResultatGenerator
from .etats.balance import BalanceGenerator
from .etats.grand_livre import GrandLivreGenerator
from .etats.journal_general import JournalGeneralGenerator

# =========================================================
# EXPORT
# =========================================================
from .export.banana import ExportBanana
from .export.excel import ExportExcel
from .export.pdf import ExportPDF
from .export.json_export import ExportJSON
from .export.sql import ExportSQL

# =========================================================
# STOCKAGE
# =========================================================
from .stockage.base import StockageInterface
from .stockage.memoire import StockageMemoire
from .stockage.sqlalchemy import StockageSQLAlchemy

# =========================================================
# PAIEMENT (si présent)
# =========================================================
try:
    from .paiement import (
        PaiementCaisse,
        PaiementBanque,
        PaiementMobileMoney,
        VirementInterne,
        PaiementFactory
    )
except ImportError:
    pass

# =========================================================
# EXPORTS PRINCIPAUX
# =========================================================
__all__ = [
    # Noyau
    "MoteurComptable",
    "ErreurMoteur",
    "ErreurEcritureDeséquilibrée",
    "ErreurExerciceCloture",
    "ErreurDateHorsExercice",
    "ErreurCompteInexistant",
    "ErreurCompteNonImputable",
    
    # Modèles
    "Compte",
    "Ecriture",
    "LigneEcriture",
    "Exercice",
    "Tiers",
    "Journal",
    "Vente",
    "LigneVente",
    
    # SYSCOHADA
    "ChargeurPlanComptable",
    "ValidateurSYSCOHADA",
    "ErreurCompteInvalide",
    "ErreurNatureCompte",
    
    # Services
    "ServiceSaisie",
    "ServiceValidation",
    "ServiceCloture",
    "ServiceLettrage",
    
    # États financiers
    "BilanGenerator",
    "CompteResultatGenerator",
    "BalanceGenerator",
    "GrandLivreGenerator",
    "JournalGeneralGenerator",
    
    # Export
    "ExportBanana",
    "ExportExcel",
    "ExportPDF",
    "ExportJSON",
    "ExportSQL",
    
    # Stockage
    
    "StockageInterface",
    "StockageMemoire",
    "StockageSQLAlchemy",
]

