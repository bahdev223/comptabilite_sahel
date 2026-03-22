#syscohada\chargeur.py
"""
Chargeur du plan comptable SYSCOHADA
Lit le fichier JSON et crée les objets Compte
"""

import json
import os
from typing import List, Optional, Dict
from pathlib import Path
from ..modeles.compte import Compte


class ChargeurPlanComptable:
    """Chargeur du plan comptable SYSCOHADA"""
    
    def __init__(self, chemin_json: Optional[str] = None):
        """
        Initialise le chargeur
        
        Args:
            chemin_json: Chemin vers le fichier JSON du plan comptable
                         Si None, utilise le fichier par défaut dans le package
        """
        if chemin_json is None:
            # Chemin par défaut : dans le même dossier que ce fichier
            chemin_json = Path(__file__).parent / "plan_comptable.json"
        
        self.chemin_json = Path(chemin_json)
        self.comptes: Dict[str, Compte] = {}
        self.metadata: Dict = {}
    
    def charger(self) -> List[Compte]:
        """
        Charge le plan comptable depuis le fichier JSON
        
        Returns:
            Liste des comptes chargés
        """
        if not self.chemin_json.exists():
            raise FileNotFoundError(
                f"Fichier plan comptable introuvable : {self.chemin_json}"
            )
        
        with open(self.chemin_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Récupérer les métadonnées
        self.metadata = data.get("metadata", {})
        
        # Créer les comptes
        comptes_data = data.get("comptes", [])
        for compte_data in comptes_data:
            compte = self._creer_compte(compte_data)
            self.comptes[compte.code] = compte
        
        print(f"✅ {len(self.comptes)} comptes chargés depuis {self.chemin_json.name}")
        return list(self.comptes.values())
    
    def _creer_compte(self, data: Dict) -> Compte:
        """Crée un objet Compte à partir des données JSON"""
        return Compte(
            code=data.get("code", ""),
            libelle=data.get("libelle", ""),
            nature=data.get("nature", "MIXTE"),
            sens=data.get("sens", "MIXTE"),
            parent=data.get("parent"),
            niveau=data.get("niveau", 1),
            type=data.get("type", "compte"),
            est_mouvement=data.get("est_mouvement", True),
            categorie=data.get("categorie", "bilan"),
            actif=data.get("actif", True)
        )
    
    def get_compte(self, code: str) -> Optional[Compte]:
        """Retourne un compte par son code"""
        return self.comptes.get(code)
    
    def get_comptes_by_classe(self, classe: str) -> List[Compte]:
        """Retourne tous les comptes d'une classe donnée"""
        return [c for c in self.comptes.values() if c.classe == classe]
    
    def get_comptes_by_nature(self, nature: str) -> List[Compte]:
        """Retourne tous les comptes d'une nature donnée"""
        return [c for c in self.comptes.values() if c.nature == nature]
    
    def get_comptes_mouvement(self) -> List[Compte]:
        """Retourne tous les comptes où on peut passer des écritures"""
        return [c for c in self.comptes.values() if c.est_mouvement]
    
    def get_enfants(self, code_parent: str) -> List[Compte]:
        """Retourne tous les comptes enfants d'un parent donné"""
        return [c for c in self.comptes.values() if c.parent == code_parent]
    
    def get_arborescence(self, code_racine: str = None) -> List[Dict]:
        """
        Retourne l'arborescence des comptes (pour affichage)
        
        Args:
            code_racine: Code du compte racine (si None, prend les comptes sans parent)
        
        Returns:
            Liste d'arbres représentant la hiérarchie des comptes
        """
        if code_racine is None:
            racines = [c for c in self.comptes.values() if c.est_racine]
        else:
            racine = self.get_compte(code_racine)
            if not racine:
                return []
            racines = [racine]
        
        def build_tree(compte: Compte) -> Dict:
            node = {
                "code": compte.code,
                "libelle": compte.libelle,
                "nature": compte.nature,
                "niveau": compte.niveau,
                "type": compte.type,
                "est_mouvement": compte.est_mouvement,
                "enfants": []
            }
            enfants = self.get_enfants(compte.code)
            for enfant in enfants:
                node["enfants"].append(build_tree(enfant))
            return node
        
        return [build_tree(r) for r in racines]
    
    def afficher_plan(self, max_niveau: int = 2):
        """Affiche le plan comptable (pour débogage)"""
        racines = self.get_arborescence()
        
        def print_tree(node: Dict, indent: int = 0):
            prefix = "  " * indent
            mouvement = "✏️" if node["est_mouvement"] else "📁"
            print(f"{prefix}{mouvement} {node['code']} - {node['libelle']}")
            if indent < max_niveau - 1:
                for enfant in node["enfants"]:
                    print_tree(enfant, indent + 1)
        
        for racine in racines:
            print_tree(racine)
            print()
    def obtenir_tous_exercices(self) -> List:
        """Retourne la liste des exercices (à implémenter selon le stockage)"""
        # Cette méthode est appelée par l'export JSON
        # Retourne une liste vide par défaut
        return []


# Utilisation simple pour tester
if __name__ == "__main__":
    # Tester le chargeur
    chargeur = ChargeurPlanComptable()
    comptes = chargeur.charger()
    
    print("\n" + "="*50)
    print("📊 APERÇU DU PLAN COMPTABLE")
    print("="*50)
    
    # Afficher les classes
    for i in range(1, 10):
        classe = str(i)
        comptes_classe = chargeur.get_comptes_by_classe(classe)
        print(f"\nCLASSE {classe}: {len(comptes_classe)} comptes")
    
    # Afficher quelques comptes
    print("\n📋 PREMIERS COMPTES (niveau ≤ 2):")
    for compte in comptes:
        if compte.niveau <= 2:
            print(f"  {compte.code} - {compte.libelle} [{compte.nature}]")
    
    # Afficher le nombre de comptes mouvement
    mouvements = chargeur.get_comptes_mouvement()
    print(f"\n✏️ Comptes mouvement : {len(mouvements)}")
    
    # Afficher l'arborescence de la classe 1
    print("\n🌳 ARBORESCENCE CLASSE 1:")
    chargeur.afficher_plan(max_niveau=3)
    
    