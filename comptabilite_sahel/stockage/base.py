"""
Interface abstraite de stockage
Définit le contrat que tous les stockages doivent respecter
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from datetime import date
from decimal import Decimal

from ..modeles import Compte, Ecriture, LigneEcriture, Exercice, Tiers, Journal


class StockageInterface(ABC):
    """
    Interface abstraite pour le stockage des données comptables
    
    Toutes les implémentations de stockage doivent hériter de cette classe
    et implémenter toutes les méthodes abstraites.
    """
    
    # =========================================================
    # COMPTES
    # =========================================================
    
    @abstractmethod
    def sauvegarder_compte(self, compte: Compte) -> Compte:
        """Sauvegarde un compte"""
        pass
    
    @abstractmethod
    def obtenir_compte(self, code: str) -> Optional[Compte]:
        """Récupère un compte par son code"""
        pass
    
    @abstractmethod
    def obtenir_tous_comptes(self) -> List[Compte]:
        """Récupère tous les comptes"""
        pass
    
    @abstractmethod
    def obtenir_comptes_par_classe(self, classe: str) -> List[Compte]:
        """Récupère les comptes d'une classe donnée"""
        pass
    
    @abstractmethod
    def obtenir_comptes_mouvement(self) -> List[Compte]:
        """Récupère les comptes imputables"""
        pass
    
    @abstractmethod
    def supprimer_compte(self, code: str) -> bool:
        """Supprime un compte"""
        pass
    
    # =========================================================
    # ÉCRITURES
    # =========================================================
    
    @abstractmethod
    def sauvegarder_ecriture(self, ecriture: Ecriture) -> Ecriture:
        """Sauvegarde une écriture"""
        pass
    
    @abstractmethod
    def sauvegarder_ecritures(self, ecritures: List[Ecriture]) -> List[Ecriture]:
        """Sauvegarde plusieurs écritures"""
        pass
    
    @abstractmethod
    def obtenir_ecriture(self, id_ecriture: str) -> Optional[Ecriture]:
        """Récupère une écriture par son ID"""
        pass
    
    @abstractmethod
    def obtenir_toutes_ecritures(self) -> List[Ecriture]:
        """Récupère toutes les écritures"""
        pass
    
    @abstractmethod
    def obtenir_ecritures_par_periode(self, date_debut: date, date_fin: date) -> List[Ecriture]:
        """Récupère les écritures sur une période"""
        pass
    
    @abstractmethod
    def obtenir_ecritures_par_compte(self, code_compte: str) -> List[Ecriture]:
        """Récupère les écritures d'un compte"""
        pass
    
    @abstractmethod
    def obtenir_ecritures_par_journal(self, code_journal: str) -> List[Ecriture]:
        """Récupère les écritures d'un journal"""
        pass
    
    @abstractmethod
    def supprimer_ecriture(self, id_ecriture: str) -> bool:
        """Supprime une écriture"""
        pass
    
    # =========================================================
    # EXERCICES
    # =========================================================
    
    @abstractmethod
    def sauvegarder_exercice(self, exercice: Exercice) -> Exercice:
        """Sauvegarde un exercice"""
        pass
    
    @abstractmethod
    def obtenir_exercice(self, code: str) -> Optional[Exercice]:
        """Récupère un exercice par son code"""
        pass
    
    @abstractmethod
    def obtenir_exercice_courant(self) -> Optional[Exercice]:
        """Récupère l'exercice courant (non clôturé)"""
        pass
    
    @abstractmethod
    def obtenir_tous_exercices(self) -> List[Exercice]:
        """Récupère tous les exercices"""
        pass
    
    @abstractmethod
    def cloturer_exercice(self, code: str) -> Exercice:
        """Clôture un exercice"""
        pass
    
    # =========================================================
    # TIERS
    # =========================================================
    
    @abstractmethod
    def sauvegarder_tiers(self, tiers: Tiers) -> Tiers:
        """Sauvegarde un tiers"""
        pass
    
    @abstractmethod
    def obtenir_tiers(self, code: str) -> Optional[Tiers]:
        """Récupère un tiers par son code"""
        pass
    
    @abstractmethod
    def obtenir_tiers_par_type(self, type_tiers: str) -> List[Tiers]:
        """Récupère les tiers par type (CLIENT, FOURNISSEUR, etc.)"""
        pass
    
    @abstractmethod
    def obtenir_tous_tiers(self) -> List[Tiers]:
        """Récupère tous les tiers"""
        pass
    
    @abstractmethod
    def supprimer_tiers(self, code: str) -> bool:
        """Supprime un tiers"""
        pass
    
    # =========================================================
    # JOURNAUX
    # =========================================================
    
    @abstractmethod
    def sauvegarder_journal(self, journal: Journal) -> Journal:
        """Sauvegarde un journal"""
        pass
    
    @abstractmethod
    def obtenir_journal(self, code: str) -> Optional[Journal]:
        """Récupère un journal par son code"""
        pass
    
    @abstractmethod
    def obtenir_tous_journaux(self) -> List[Journal]:
        """Récupère tous les journaux"""
        pass
    
    # =========================================================
    # UTILITAIRES
    # =========================================================
    
    @abstractmethod
    def initialiser(self) -> bool:
        """Initialise le stockage (création des tables, etc.)"""
        pass
    
    @abstractmethod
    def vider(self) -> bool:
        """Vide toutes les données"""
        pass
    
    @abstractmethod
    def sauvegarder(self, fichier: str) -> bool:
        """Exporte les données vers un fichier"""
        pass
    
    @abstractmethod
    def charger(self, fichier: str) -> bool:
        """Importe les données depuis un fichier"""
        pass
    
    @abstractmethod
    def get_statistiques(self) -> Dict:
        """Retourne des statistiques sur le stockage"""
        pass
    
def init_compta(db_path):
        # ton init ici
        pass
