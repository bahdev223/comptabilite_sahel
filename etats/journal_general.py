"""
Génération du journal général
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional

from ..noyau import MoteurComptable


class JournalGeneralGenerator:
    """
    Générateur du journal général
    
    Le journal général liste toutes les écritures dans l'ordre chronologique
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise le générateur de journal général
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def generer(self, date_debut: Optional[date] = None,
                date_fin: Optional[date] = None,
                journal: Optional[str] = None) -> List[Dict]:
        """
        Génère le journal général
        
        Args:
            date_debut: Date de début (optionnel)
            date_fin: Date de fin (optionnel)
            journal: Filtrer par code journal (optionnel)
            
        Returns:
            Liste des écritures du journal
        """
        resultats = []
        
        for ecriture in sorted(self.moteur.ecritures, key=lambda e: e.date):
            # Filtres
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            if journal and ecriture.journal != journal:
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
    
    def generer_par_journal(self, date_debut: Optional[date] = None,
                            date_fin: Optional[date] = None) -> Dict[str, List[Dict]]:
        """
        Génère le journal général regroupé par journal
        
        Returns:
            Dictionnaire journal -> liste d'écritures
        """
        resultats = {}
        
        for ecriture in sorted(self.moteur.ecritures, key=lambda e: e.date):
            if date_debut and ecriture.date < date_debut:
                continue
            if date_fin and ecriture.date > date_fin:
                continue
            
            if ecriture.journal not in resultats:
                resultats[ecriture.journal] = []
            
            for ligne in ecriture.lignes:
                resultats[ecriture.journal].append({
                    "date": ecriture.date,
                    "piece": ecriture.piece,
                    "libelle": ecriture.libelle,
                    "compte": ligne.compte,
                    "debit": ligne.debit,
                    "credit": ligne.credit
                })
        
        return resultats
    
    def afficher(self, date_debut: Optional[date] = None,
                 date_fin: Optional[date] = None,
                 journal: Optional[str] = None):
        """
        Affiche le journal général de manière formatée
        """
        ecritures = self.generer(date_debut, date_fin, journal)
        
        titre = f"📓 JOURNAL GÉNÉRAL"
        if journal:
            titre += f" - {journal}"
        if date_debut or date_fin:
            debut = date_debut.isoformat() if date_debut else "début"
            fin = date_fin.isoformat() if date_fin else "fin"
            titre += f" du {debut} au {fin}"
        
        print("\n" + "="*90)
        print(titre)
        print("="*90)
        print(f"{'Date':<12} {'Journal':<6} {'Pièce':<10} {'Compte':<10} {'Libellé':<30} {'Débit':>12} {'Crédit':>12}")
        print("-"*90)
        
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ligne in ecritures:
            total_debit += ligne["debit"]
            total_credit += ligne["credit"]
            
            print(f"{ligne['date']:<12} {ligne['journal']:<6} "
                  f"{ligne['piece'] or '':<10} {ligne['compte']:<10} "
                  f"{ligne['libelle'][:28]:<30} "
                  f"{ligne['debit']:>12,.0f} {ligne['credit']:>12,.0f}")
        
        print("-"*90)
        print(f"{'TOTAUX':<68} {total_debit:>12,.0f} {total_credit:>12,.0f}")
        
        if total_debit == total_credit:
            print("\n✅ JOURNAL ÉQUILIBRÉ")
        else:
            print(f"\n❌ JOURNAL DÉSÉQUILIBRÉ: "
                  f"Écart = {abs(total_debit - total_credit):,.0f}")
        print("="*90)
        
        