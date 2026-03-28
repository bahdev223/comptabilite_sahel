"""
Export vers Excel (XLSX)
"""

from datetime import date
from decimal import Decimal
from typing import Optional, List
import os

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("⚠️ openpyxl non installé. pip install openpyxl")

from ..noyau import MoteurComptable
from ..modeles import Exercice


class ExportExcel:
    """
    Exporte les données vers Excel (.xlsx)
    
    Génère plusieurs onglets:
        - Balance générale
        - Grand livre
        - Journal général
        - Bilan
        - Compte de résultat
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise l'exporteur Excel
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
        
        if not OPENPYXL_AVAILABLE:
            raise ImportError("openpyxl est requis pour l'export Excel. pip install openpyxl")
    
    def exporter(self, fichier: str, date_debut: Optional[date] = None,
                 date_fin: Optional[date] = None) -> bool:
        """
        Exporte les données vers un fichier Excel
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début pour les états
            date_fin: Date de fin pour les états
            
        Returns:
            True si l'export a réussi
        """
        if not fichier.endswith('.xlsx'):
            fichier += '.xlsx'
        
        try:
            wb = Workbook()
            
            # Supprimer l'onglet par défaut
            wb.remove(wb.active)
            
            # Onglet Balance
            self._ajouter_onglet_balance(wb, date_debut, date_fin)
            
            # Onglet Grand livre
            self._ajouter_onglet_grand_livre(wb, date_debut, date_fin)
            
            # Onglet Journal général
            self._ajouter_onglet_journal(wb, date_debut, date_fin)
            
            # Onglet Bilan
            self._ajouter_onglet_bilan(wb, date_fin)
            
            # Onglet Compte de résultat
            self._ajouter_onglet_cr(wb, date_debut, date_fin)
            
            # Sauvegarder
            wb.save(fichier)
            print(f"✅ Export Excel réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export Excel: {e}")
            return False
    
    def _ajouter_onglet_balance(self, wb, date_debut: Optional[date], date_fin: Optional[date]):
        """Ajoute l'onglet Balance générale"""
        
        from ..etats.balance import BalanceGenerator
        
        ws = wb.create_sheet("Balance générale")
        
        # Titre
        ws['A1'] = "BALANCE GÉNÉRALE"
        ws['A1'].font = Font(bold=True, size=14)
        
        if date_debut or date_fin:
            ws['A2'] = f"Période: {date_debut or 'début'} au {date_fin or 'fin'}"
        
        # En-têtes
        headers = ["Code", "Libellé", "Total Débit", "Total Crédit", "Solde Débiteur", "Solde Créditeur"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Données
        balance_gen = BalanceGenerator(self.moteur)
        balance = balance_gen.generer(date_debut, date_fin, inclure_soldes_nuls=False)
        
        row = 5
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ligne in balance:
            ws.cell(row=row, column=1, value=ligne["code"])
            ws.cell(row=row, column=2, value=ligne["libelle"])
            ws.cell(row=row, column=3, value=float(ligne["total_debit"]))
            ws.cell(row=row, column=4, value=float(ligne["total_credit"]))
            ws.cell(row=row, column=5, value=float(ligne["solde_debiteur"]))
            ws.cell(row=row, column=6, value=float(ligne["solde_crediteur"]))
            
            total_debit += ligne["total_debit"]
            total_credit += ligne["total_credit"]
            row += 1
        
        # Totaux
        row += 1
        ws.cell(row=row, column=2, value="TOTAUX").font = Font(bold=True)
        ws.cell(row=row, column=3, value=float(total_debit))
        ws.cell(row=row, column=4, value=float(total_credit))
        
        # Ajuster les colonnes
        for col in range(1, 7):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    def _ajouter_onglet_grand_livre(self, wb, date_debut: Optional[date], date_fin: Optional[date]):
        """Ajoute l'onglet Grand livre"""
        
        from ..etats.grand_livre import GrandLivreGenerator
        
        ws = wb.create_sheet("Grand livre")
        
        # Titre
        ws['A1'] = "GRAND LIVRE"
        ws['A1'].font = Font(bold=True, size=14)
        
        # En-têtes
        headers = ["Compte", "Libellé", "Date", "Journal", "Pièce", "Libellé", "Débit", "Crédit", "Solde"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Données pour chaque compte
        row = 4
        grand_livre = GrandLivreGenerator(self.moteur)
        
        for code, compte in self.moteur.comptes_index.items():
            if not compte.est_mouvement:
                continue
            
            try:
                gl = grand_livre.generer(code, date_debut, date_fin)
                
                if gl["mouvements"]:
                    # Ligne de titre du compte
                    ws.cell(row=row, column=1, value=code).font = Font(bold=True)
                    ws.cell(row=row, column=2, value=compte.libelle).font = Font(bold=True)
                    row += 1
                    
                    for mvt in gl["mouvements"]:
                        ws.cell(row=row, column=3, value=mvt["date"].isoformat())
                        ws.cell(row=row, column=4, value=mvt["journal"])
                        ws.cell(row=row, column=5, value=mvt["piece"] or "")
                        ws.cell(row=row, column=6, value=mvt["libelle"])
                        ws.cell(row=row, column=7, value=float(mvt["debit"]))
                        ws.cell(row=row, column=8, value=float(mvt["credit"]))
                        ws.cell(row=row, column=9, value=float(mvt["solde"]))
                        row += 1
                    
                    # Ligne de séparation
                    row += 1
            except:
                continue
        
        # Ajuster les colonnes
        for col in range(1, 10):
            ws.column_dimensions[get_column_letter(col)].width = 15
        ws.column_dimensions['F'].width = 30
    
    def _ajouter_onglet_journal(self, wb, date_debut: Optional[date], date_fin: Optional[date]):
        """Ajoute l'onglet Journal général"""
        
        from ..etats.journal_general import JournalGeneralGenerator
        
        ws = wb.create_sheet("Journal général")
        
        # Titre
        ws['A1'] = "JOURNAL GÉNÉRAL"
        ws['A1'].font = Font(bold=True, size=14)
        
        if date_debut or date_fin:
            ws['A2'] = f"Période: {date_debut or 'début'} au {date_fin or 'fin'}"
        
        # En-têtes
        headers = ["Date", "Journal", "Pièce", "Libellé", "Compte", "Débit", "Crédit"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Données
        journal_gen = JournalGeneralGenerator(self.moteur)
        ecritures = journal_gen.generer(date_debut, date_fin)
        
        row = 5
        total_debit = Decimal(0)
        total_credit = Decimal(0)
        
        for ligne in ecritures:
            ws.cell(row=row, column=1, value=ligne["date"].isoformat())
            ws.cell(row=row, column=2, value=ligne["journal"])
            ws.cell(row=row, column=3, value=ligne["piece"] or "")
            ws.cell(row=row, column=4, value=ligne["libelle"])
            ws.cell(row=row, column=5, value=ligne["compte"])
            ws.cell(row=row, column=6, value=float(ligne["debit"]))
            ws.cell(row=row, column=7, value=float(ligne["credit"]))
            
            total_debit += ligne["debit"]
            total_credit += ligne["credit"]
            row += 1
        
        # Totaux
        row += 1
        ws.cell(row=row, column=5, value="TOTAUX").font = Font(bold=True)
        ws.cell(row=row, column=6, value=float(total_debit))
        ws.cell(row=row, column=7, value=float(total_credit))
        
        # Ajuster les colonnes
        for col in range(1, 8):
            ws.column_dimensions[get_column_letter(col)].width = 15
        ws.column_dimensions['D'].width = 30
    
    def _ajouter_onglet_bilan(self, wb, date_bilan: Optional[date]):
        """Ajoute l'onglet Bilan"""
        
        from ..etats.bilan import BilanGenerator
        
        ws = wb.create_sheet("Bilan")
        
        # Titre
        ws['A1'] = "BILAN"
        ws['A1'].font = Font(bold=True, size=14)
        
        if date_bilan:
            ws['A2'] = f"Au {date_bilan.isoformat()}"
        
        bilan_gen = BilanGenerator(self.moteur)
        bilan = bilan_gen.generer(date_bilan)
        
        row = 4
        
        # ACTIF
        ws.cell(row=row, column=1, value="ACTIF").font = Font(bold=True, size=12)
        row += 1
        
        for section in bilan['actif']['actif_immobilise']['sections']:
            ws.cell(row=row, column=1, value=section["code"])
            ws.cell(row=row, column=2, value=section["libelle"])
            ws.cell(row=row, column=3, value=float(section["solde"]))
            row += 1
        
        row += 1
        for section in bilan['actif']['actif_circulant']['sections']:
            ws.cell(row=row, column=1, value=section["code"])
            ws.cell(row=row, column=2, value=section["libelle"])
            ws.cell(row=row, column=3, value=float(section["solde"]))
            row += 1
        
        row += 1
        ws.cell(row=row, column=2, value="TOTAL ACTIF").font = Font(bold=True)
        ws.cell(row=row, column=3, value=float(bilan['totaux']['total_actif']))
        row += 2
        
        # PASSIF
        ws.cell(row=row, column=1, value="PASSIF").font = Font(bold=True, size=12)
        row += 1
        
        for section in bilan['passif']['capitaux_propres']['sections']:
            ws.cell(row=row, column=1, value=section["code"])
            ws.cell(row=row, column=2, value=section["libelle"])
            ws.cell(row=row, column=3, value=float(section["solde"]))
            row += 1
        
        row += 1
        for section in bilan['passif']['dettes']['sections']:
            ws.cell(row=row, column=1, value=section["code"])
            ws.cell(row=row, column=2, value=section["libelle"])
            ws.cell(row=row, column=3, value=float(section["solde"]))
            row += 1
        
        row += 1
        ws.cell(row=row, column=2, value="TOTAL PASSIF").font = Font(bold=True)
        ws.cell(row=row, column=3, value=float(bilan['totaux']['total_passif']))
        
        # Ajuster les colonnes
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 15
    
    def _ajouter_onglet_cr(self, wb, date_debut: Optional[date], date_fin: Optional[date]):
        """Ajoute l'onglet Compte de résultat"""
        
        from ..etats.compte_resultat import CompteResultatGenerator
        
        ws = wb.create_sheet("Compte de résultat")
        
        # Titre
        ws['A1'] = "COMPTE DE RÉSULTAT"
        ws['A1'].font = Font(bold=True, size=14)
        
        if date_debut and date_fin:
            ws['A2'] = f"Période du {date_debut.isoformat()} au {date_fin.isoformat()}"
        
        cr_gen = CompteResultatGenerator(self.moteur)
        cr = cr_gen.generer(date_debut or date.today().replace(month=1, day=1),
                           date_fin or date.today())
        
        row = 4
        
        # PRODUITS
        ws.cell(row=row, column=1, value="PRODUITS").font = Font(bold=True, size=12)
        row += 1
        
        for produit in cr['produits']['sections']:
            ws.cell(row=row, column=1, value=produit["code"])
            ws.cell(row=row, column=2, value=produit["libelle"])
            ws.cell(row=row, column=3, value=float(produit["montant"]))
            row += 1
        
        row += 1
        ws.cell(row=row, column=2, value="TOTAL PRODUITS").font = Font(bold=True)
        ws.cell(row=row, column=3, value=float(cr['produits']['total']))
        row += 2
        
        # CHARGES
        ws.cell(row=row, column=1, value="CHARGES").font = Font(bold=True, size=12)
        row += 1
        
        for charge in cr['charges']['sections']:
            ws.cell(row=row, column=1, value=charge["code"])
            ws.cell(row=row, column=2, value=charge["libelle"])
            ws.cell(row=row, column=3, value=float(charge["montant"]))
            row += 1
        
        row += 1
        ws.cell(row=row, column=2, value="TOTAL CHARGES").font = Font(bold=True)
        ws.cell(row=row, column=3, value=float(cr['charges']['total']))
        row += 2
        
        # RÉSULTAT
        ws.cell(row=row, column=2, value="RÉSULTAT").font = Font(bold=True, size=12)
        ws.cell(row=row, column=3, value=float(cr['resultat']['resultat']))
        
        if cr['resultat']['resultat'] >= 0:
            ws.cell(row=row+1, column=2, value="BÉNÉFICE")
        else:
            ws.cell(row=row+1, column=2, value="PERTE")
        
        # Ajuster les colonnes
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 15
        
        