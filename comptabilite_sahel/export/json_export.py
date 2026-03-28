"""
Export vers JSON
"""

import json
from datetime import date
from decimal import Decimal
from typing import Optional
from pathlib import Path

from ..noyau import MoteurComptable


class ExportJSON:
    """
    Exporte les données vers un fichier JSON
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise l'exporteur JSON
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def _decimal_to_float(self, obj):
        """Convertit les Decimal en float pour JSON"""
        if isinstance(obj, Decimal):
            return float(obj)
        raise TypeError
    
    def exporter(self, fichier: str, date_debut: Optional[date] = None,
                 date_fin: Optional[date] = None) -> bool:
        """
        Exporte les données vers un fichier JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début (optionnel)
            date_fin: Date de fin (optionnel)
            
        Returns:
            True si l'export a réussi
        """
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            # Filtrer les écritures si dates fournies
            ecritures = self.moteur.ecritures
            if date_debut or date_fin:
                ecritures = [
                    e for e in ecritures
                    if (not date_debut or e.date >= date_debut) and
                       (not date_fin or e.date <= date_fin)
                ]
            
            # Structurer les données
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "exercice_courant": self.moteur.exercice.code,
                    "total_ecritures": len(ecritures),
                    "periode": {
                        "debut": date_debut.isoformat() if date_debut else None,
                        "fin": date_fin.isoformat() if date_fin else None
                    }
                },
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
                    for c in self.moteur.comptes_index.values()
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
                                "debit": float(l.debit),
                                "credit": float(l.credit),
                                "libelle": l.libelle
                            }
                            for l in e.lignes
                        ],
                        "date_creation": e.date_creation.isoformat()
                    }
                    for e in ecritures
                ],
                "exercices": [
                    {
                        "code": ex.code,
                        "date_debut": ex.date_debut.isoformat(),
                        "date_fin": ex.date_fin.isoformat(),
                        "cloture": ex.cloture,
                        "date_cloture": ex.date_cloture.isoformat() if ex.date_cloture else None
                    }
                    for ex in self.moteur.chargeur.obtenir_tous_exercices()
                ]
            }
            
            # Ajouter les tiers s'ils existent
            if hasattr(self.moteur.chargeur, 'tiers'):
                data["tiers"] = [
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
                    for t in self.moteur.chargeur.tiers.values()
                ]
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON: {e}")
            return False
    
    def exporter_balance(self, fichier: str, date_debut: Optional[date] = None,
                         date_fin: Optional[date] = None) -> bool:
        """
        Exporte la balance générale en JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        from ..etats.balance import BalanceGenerator
        
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            balance_gen = BalanceGenerator(self.moteur)
            balance = balance_gen.generer(date_debut, date_fin)
            
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "type": "balance_generale",
                    "periode": {
                        "debut": date_debut.isoformat() if date_debut else None,
                        "fin": date_fin.isoformat() if date_fin else None
                    }
                },
                "balance": balance
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON balance réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON balance: {e}")
            return False
    
    def exporter_bilan(self, fichier: str, date_bilan: Optional[date] = None) -> bool:
        """
        Exporte le bilan en JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            date_bilan: Date du bilan
            
        Returns:
            True si l'export a réussi
        """
        from ..etats.bilan import BilanGenerator
        
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            bilan_gen = BilanGenerator(self.moteur)
            bilan = bilan_gen.generer(date_bilan)
            
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "type": "bilan",
                    "date_bilan": date_bilan.isoformat() if date_bilan else None
                },
                "bilan": bilan
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON bilan réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON bilan: {e}")
            return False
    
    def exporter_compte_resultat(self, fichier: str, date_debut: date, date_fin: date) -> bool:
        """
        Exporte le compte de résultat en JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        from ..etats.compte_resultat import CompteResultatGenerator
        
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            cr_gen = CompteResultatGenerator(self.moteur)
            cr = cr_gen.generer(date_debut, date_fin)
            
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "type": "compte_resultat",
                    "periode": {
                        "debut": date_debut.isoformat(),
                        "fin": date_fin.isoformat()
                    }
                },
                "compte_resultat": cr
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON compte de résultat réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON compte de résultat: {e}")
            return False
    
    def exporter_grand_livre(self, fichier: str, code_compte: str,
                             date_debut: Optional[date] = None,
                             date_fin: Optional[date] = None) -> bool:
        """
        Exporte le grand livre d'un compte en JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            code_compte: Code du compte
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        from ..etats.grand_livre import GrandLivreGenerator
        
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            grand_livre_gen = GrandLivreGenerator(self.moteur)
            gl = grand_livre_gen.generer(code_compte, date_debut, date_fin)
            
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "type": "grand_livre",
                    "compte": code_compte,
                    "periode": {
                        "debut": date_debut.isoformat() if date_debut else None,
                        "fin": date_fin.isoformat() if date_fin else None
                    }
                },
                "grand_livre": gl
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON grand livre réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON grand livre: {e}")
            return False
    
    def exporter_journal(self, fichier: str, date_debut: Optional[date] = None,
                         date_fin: Optional[date] = None, journal: Optional[str] = None) -> bool:
        """
        Exporte le journal en JSON
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            journal: Code journal (optionnel)
            
        Returns:
            True si l'export a réussi
        """
        from ..etats.journal_general import JournalGeneralGenerator
        
        if not fichier.endswith('.json'):
            fichier += '.json'
        
        try:
            journal_gen = JournalGeneralGenerator(self.moteur)
            ecritures = journal_gen.generer(date_debut, date_fin, journal)
            
            data = {
                "metadata": {
                    "date_export": date.today().isoformat(),
                    "type": "journal",
                    "journal": journal,
                    "periode": {
                        "debut": date_debut.isoformat() if date_debut else None,
                        "fin": date_fin.isoformat() if date_fin else None
                    }
                },
                "ecritures": ecritures
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=self._decimal_to_float)
            
            print(f"✅ Export JSON journal réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export JSON journal: {e}")
            return False
        
        