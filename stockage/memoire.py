"""
Stockage en mémoire (pour les tests et le développement)
"""

from typing import List, Optional, Dict
from datetime import date
from decimal import Decimal
import json

from .base import StockageInterface
from ..modeles import Compte, Ecriture, LigneEcriture, Exercice, Tiers, Journal
from ..modeles.journal import JOURNAUX_STANDARDS


class StockageMemoire(StockageInterface):
    """
    Stockage en mémoire vive
    
    Utile pour:
        - Les tests unitaires
        - Le développement rapide
        - Les petits volumes de données
    """
    
    def __init__(self):
        """Initialise le stockage en mémoire"""
        self.comptes: Dict[str, Compte] = {}
        self.ecritures: Dict[str, Ecriture] = {}
        self.exercices: Dict[str, Exercice] = {}
        self.tiers: Dict[str, Tiers] = {}
        self.journaux: Dict[str, Journal] = {}
        
        # Initialiser avec les journaux standards
        for journal in JOURNAUX_STANDARDS:
            self.journaux[journal.code] = journal
    
    # =========================================================
    # COMPTES
    # =========================================================
    
    def sauvegarder_compte(self, compte: Compte) -> Compte:
        """Sauvegarde un compte"""
        self.comptes[compte.code] = compte
        return compte
    
    def obtenir_compte(self, code: str) -> Optional[Compte]:
        """Récupère un compte par son code"""
        return self.comptes.get(code)
    
    def obtenir_tous_comptes(self) -> List[Compte]:
        """Récupère tous les comptes"""
        return list(self.comptes.values())
    
    def obtenir_comptes_par_classe(self, classe: str) -> List[Compte]:
        """Récupère les comptes d'une classe donnée"""
        return [c for c in self.comptes.values() if c.classe == classe]
    
    def obtenir_comptes_mouvement(self) -> List[Compte]:
        """Récupère les comptes imputables"""
        return [c for c in self.comptes.values() if c.est_mouvement]
    
    def supprimer_compte(self, code: str) -> bool:
        """Supprime un compte"""
        if code in self.comptes:
            del self.comptes[code]
            return True
        return False
    
    # =========================================================
    # ÉCRITURES
    # =========================================================
    
    def sauvegarder_ecriture(self, ecriture: Ecriture) -> Ecriture:
        """Sauvegarde une écriture"""
        self.ecritures[ecriture.id] = ecriture
        return ecriture
    
    def sauvegarder_ecritures(self, ecritures: List[Ecriture]) -> List[Ecriture]:
        """Sauvegarde plusieurs écritures"""
        for ecriture in ecritures:
            self.sauvegarder_ecriture(ecriture)
        return ecritures
    
    def obtenir_ecriture(self, id_ecriture: str) -> Optional[Ecriture]:
        """Récupère une écriture par son ID"""
        return self.ecritures.get(id_ecriture)
    
    def obtenir_toutes_ecritures(self) -> List[Ecriture]:
        """Récupère toutes les écritures"""
        return list(self.ecritures.values())
    
    def obtenir_ecritures_par_periode(self, date_debut: date, date_fin: date) -> List[Ecriture]:
        """Récupère les écritures sur une période"""
        resultats = []
        for ecriture in self.ecritures.values():
            if date_debut <= ecriture.date <= date_fin:
                resultats.append(ecriture)
        return sorted(resultats, key=lambda e: e.date)
    
    def obtenir_ecritures_par_compte(self, code_compte: str) -> List[Ecriture]:
        """Récupère les écritures d'un compte"""
        resultats = []
        for ecriture in self.ecritures.values():
            for ligne in ecriture.lignes:
                if ligne.compte == code_compte:
                    resultats.append(ecriture)
                    break
        return sorted(resultats, key=lambda e: e.date)
    
    def obtenir_ecritures_par_journal(self, code_journal: str) -> List[Ecriture]:
        """Récupère les écritures d'un journal"""
        resultats = []
        for ecriture in self.ecritures.values():
            if ecriture.journal == code_journal:
                resultats.append(ecriture)
        return sorted(resultats, key=lambda e: e.date)
    
    def supprimer_ecriture(self, id_ecriture: str) -> bool:
        """Supprime une écriture"""
        if id_ecriture in self.ecritures:
            del self.ecritures[id_ecriture]
            return True
        return False
    
    # =========================================================
    # EXERCICES
    # =========================================================
    
    def sauvegarder_exercice(self, exercice: Exercice) -> Exercice:
        """Sauvegarde un exercice"""
        self.exercices[exercice.code] = exercice
        return exercice
    
    def obtenir_exercice(self, code: str) -> Optional[Exercice]:
        """Récupère un exercice par son code"""
        return self.exercices.get(code)
    
    def obtenir_exercice_courant(self) -> Optional[Exercice]:
        """Récupère l'exercice courant (non clôturé)"""
        for exercice in self.exercices.values():
            if not exercice.cloture:
                return exercice
        return None
    
    def obtenir_tous_exercices(self) -> List[Exercice]:
        """Récupère tous les exercices"""
        return list(self.exercices.values())
    
    def cloturer_exercice(self, code: str) -> Exercice:
        """Clôture un exercice"""
        exercice = self.exercices.get(code)
        if exercice:
            exercice.cloturer()
        return exercice
    
    # =========================================================
    # TIERS
    # =========================================================
    
    def sauvegarder_tiers(self, tiers: Tiers) -> Tiers:
        """Sauvegarde un tiers"""
        self.tiers[tiers.code] = tiers
        return tiers
    
    def obtenir_tiers(self, code: str) -> Optional[Tiers]:
        """Récupère un tiers par son code"""
        return self.tiers.get(code)
    
    def obtenir_tiers_par_type(self, type_tiers: str) -> List[Tiers]:
        """Récupère les tiers par type"""
        return [t for t in self.tiers.values() if t.type == type_tiers]
    
    def obtenir_tous_tiers(self) -> List[Tiers]:
        """Récupère tous les tiers"""
        return list(self.tiers.values())
    
    def supprimer_tiers(self, code: str) -> bool:
        """Supprime un tiers"""
        if code in self.tiers:
            del self.tiers[code]
            return True
        return False
    
    # =========================================================
    # JOURNAUX
    # =========================================================
    
    def sauvegarder_journal(self, journal: Journal) -> Journal:
        """Sauvegarde un journal"""
        self.journaux[journal.code] = journal
        return journal
    
    def obtenir_journal(self, code: str) -> Optional[Journal]:
        """Récupère un journal par son code"""
        return self.journaux.get(code)
    
    def obtenir_tous_journaux(self) -> List[Journal]:
        """Récupère tous les journaux"""
        return list(self.journaux.values())
    
    # =========================================================
    # UTILITAIRES
    # =========================================================
    
    def initialiser(self) -> bool:
        """Initialise le stockage"""
        # Déjà initialisé dans __init__
        return True
    
    def vider(self) -> bool:
        """Vide toutes les données"""
        self.comptes.clear()
        self.ecritures.clear()
        self.exercices.clear()
        self.tiers.clear()
        # Reinitialiser les journaux
        self.journaux.clear()
        for journal in JOURNAUX_STANDARDS:
            self.journaux[journal.code] = journal
        return True
    
    def sauvegarder(self, fichier: str) -> bool:
        """Exporte les données vers un fichier JSON"""
        try:
            data = {
                "comptes": [
                    {
                        "code": c.code,
                        "libelle": c.libelle,
                        "nature": c.nature,
                        "sens": c.sens,
                        "parent": c.parent,
                        "niveau": c.niveau,
                        "type": c.type,
                        "est_mouvement": c.est_mouvement,
                        "categorie": c.categorie,
                        "actif": c.actif
                    }
                    for c in self.comptes.values()
                ],
                "ecritures": [
                    {
                        "id": e.id,
                        "date": e.date.isoformat(),
                        "libelle": e.libelle,
                        "journal": e.journal,
                        "piece": e.piece,
                        "lignes": [
                            {
                                "compte": l.compte,
                                "debit": str(l.debit),
                                "credit": str(l.credit),
                                "libelle": l.libelle
                            }
                            for l in e.lignes
                        ],
                        "date_creation": e.date_creation.isoformat()
                    }
                    for e in self.ecritures.values()
                ],
                "exercices": [
                    {
                        "code": e.code,
                        "date_debut": e.date_debut.isoformat(),
                        "date_fin": e.date_fin.isoformat(),
                        "cloture": e.cloture,
                        "date_cloture": e.date_cloture.isoformat() if e.date_cloture else None
                    }
                    for e in self.exercices.values()
                ],
                "tiers": [
                    {
                        "code": t.code,
                        "nom": t.nom,
                        "type": t.type,
                        "compte": t.compte,
                        "adresse": t.adresse,
                        "telephone": t.telephone,
                        "email": t.email,
                        "identifiant_fiscal": t.identifiant_fiscal,
                        "actif": t.actif
                    }
                    for t in self.tiers.values()
                ]
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            return False
    
    def charger(self, fichier: str) -> bool:
        """Importe les données depuis un fichier JSON"""
        try:
            with open(fichier, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Vider les données actuelles
            self.vider()
            
            # Charger les comptes
            for c in data.get("comptes", []):
                compte = Compte(
                    code=c["code"],
                    libelle=c["libelle"],
                    nature=c["nature"],
                    sens=c["sens"],
                    parent=c.get("parent"),
                    niveau=c.get("niveau", 1),
                    type=c.get("type", "compte"),
                    est_mouvement=c.get("est_mouvement", True),
                    categorie=c.get("categorie", "bilan"),
                    actif=c.get("actif", True)
                )
                self.sauvegarder_compte(compte)
            
            # Charger les exercices
            for e in data.get("exercices", []):
                exercice = Exercice(
                    code=e["code"],
                    date_debut=date.fromisoformat(e["date_debut"]),
                    date_fin=date.fromisoformat(e["date_fin"]),
                    cloture=e.get("cloture", False),
                    date_cloture=date.fromisoformat(e["date_cloture"]) if e.get("date_cloture") else None
                )
                self.sauvegarder_exercice(exercice)
            
            # Charger les tiers
            for t in data.get("tiers", []):
                tiers = Tiers(
                    code=t["code"],
                    nom=t["nom"],
                    type=t["type"],
                    compte=t["compte"],
                    adresse=t.get("adresse"),
                    telephone=t.get("telephone"),
                    email=t.get("email"),
                    identifiant_fiscal=t.get("identifiant_fiscal"),
                    actif=t.get("actif", True)
                )
                self.sauvegarder_tiers(tiers)
            
            # Charger les écritures
            for e in data.get("ecritures", []):
                lignes = []
                for l in e["lignes"]:
                    lignes.append(LigneEcriture(
                        compte=l["compte"],
                        debit=Decimal(l["debit"]),
                        credit=Decimal(l["credit"]),
                        libelle=l.get("libelle")
                    ))
                
                ecriture = Ecriture(
                    id=e["id"],
                    date=date.fromisoformat(e["date"]),
                    libelle=e["libelle"],
                    lignes=lignes,
                    journal=e.get("journal", "OD"),
                    piece=e.get("piece"),
                    date_creation=date.fromisoformat(e["date_creation"])
                )
                self.sauvegarder_ecriture(ecriture)
            
            return True
        except Exception as e:
            print(f"Erreur lors du chargement: {e}")
            return False
    
    def get_statistiques(self) -> Dict:
        """Retourne des statistiques sur le stockage"""
        return {
            "type": "memoire",
            "nombre_comptes": len(self.comptes),
            "nombre_ecritures": len(self.ecritures),
            "nombre_exercices": len(self.exercices),
            "nombre_tiers": len(self.tiers),
            "nombre_journaux": len(self.journaux)
        }
        
        
        