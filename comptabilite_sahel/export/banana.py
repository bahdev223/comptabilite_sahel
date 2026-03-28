"""
Export vers le format Banana Comptabilité (.ac2)
"""

import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
import uuid

from ..noyau import MoteurComptable
from ..modeles import Compte, Ecriture, Exercice


class ExportBanana:
    """
    Exporte les données vers le format Banana Comptabilité (.ac2)
    
    Le format .ac2 est un fichier ZIP contenant des fichiers XML:
        - accounting.xml: Métadonnées de la comptabilité
        - table0.xml: Plan comptable
        - table1.xml: Écritures comptables
        - databaseproperties.xml: Propriétés
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise l'exporteur Banana
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def exporter(self, fichier: str, exercice: Optional[Exercice] = None) -> bool:
        """
        Exporte les données vers un fichier .ac2
        
        Args:
            fichier: Chemin du fichier de sortie (doit se terminer par .ac2)
            exercice: Exercice à exporter (défaut: exercice courant)
            
        Returns:
            True si l'export a réussi
        """
        if not fichier.endswith('.ac2'):
            fichier += '.ac2'
        
        try:
            with zipfile.ZipFile(fichier, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Ajouter accounting.xml
                zipf.writestr('accounting.xml', self._generer_accounting_xml(exercice))
                
                # Ajouter table0.xml (plan comptable)
                zipf.writestr('table0.xml', self._generer_table0_xml())
                
                # Ajouter table1.xml (écritures)
                zipf.writestr('table1.xml', self._generer_table1_xml(exercice))
                
                # Ajouter databaseproperties.xml
                zipf.writestr('databaseproperties.xml', self._generer_databaseproperties_xml())
            
            print(f"✅ Export Banana réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export Banana: {e}")
            return False
    
    def _generer_accounting_xml(self, exercice: Optional[Exercice] = None) -> str:
        """Génère le fichier accounting.xml"""
        
        if exercice is None:
            exercice = self.moteur.exercice
        
        root = ET.Element("accounting")
        
        # Section générale
        general = ET.SubElement(root, "general")
        
        description = ET.SubElement(general, "description")
        description.text = "Export SYSCOHADA"
        
        startdate = ET.SubElement(general, "startdate")
        startdate.text = exercice.date_debut.isoformat() if exercice else "2026-01-01"
        
        enddate = ET.SubElement(general, "enddate") 
        enddate.text = exercice.date_fin.isoformat() if exercice else "2026-12-31"
        
        currency = ET.SubElement(general, "currency")
        currency.text = "XOF"
        
        country = ET.SubElement(general, "country")
        country.text = "ML"
        
        # Tables
        tables = ET.SubElement(root, "tables")
        
        table0 = ET.SubElement(tables, "table")
        table0.set("id", "0")
        table0.set("name", "Conti")
        table0.set("type", "0")
        
        table1 = ET.SubElement(tables, "table")
        table1.set("id", "1")
        table1.set("name", "Giornale")
        table1.set("type", "1")
        
        # Propriétés
        props = ET.SubElement(root, "properties")
        
        prop1 = ET.SubElement(props, "property")
        prop1.set("name", "AccountingStandard")
        prop1.text = "SYSCOHADA"
        
        prop2 = ET.SubElement(props, "property")
        prop2.set("name", "Version")
        prop2.text = "2014"
        
        prop3 = ET.SubElement(props, "property")
        prop3.set("name", "BaseCurrency")
        prop3.text = "XOF"
        
        return ET.tostring(root, encoding="UTF-8", xml_declaration=True).decode('utf-8')
    
    def _generer_table0_xml(self) -> str:
        """Génère le fichier table0.xml (plan comptable)"""
        
        root = ET.Element("table")
        root.set("name", "Conti")
        root.set("type", "0")
        
        # Colonnes
        columns = ET.SubElement(root, "columns")
        
        colonnes = [
            ("0", "AccountId", "integer"),
            ("1", "Account", "string"),
            ("2", "Description", "string"),
            ("3", "Debit", "string"),
            ("4", "Credit", "string"),
            ("5", "Group_", "string"),
            ("6", "AccountType", "string"),
            ("7", "VatCode", "string"),
            ("8", "Rac", "string"),  # Rac = D pour Débit, C pour Crédit
        ]
        
        for col_id, col_name, col_type in colonnes:
            col = ET.SubElement(columns, "column")
            col.set("id", col_id)
            col.set("name", col_name)
            col.set("type", col_type)
        
        # Lignes (comptes)
        rows = ET.SubElement(root, "rows")
        
        for i, compte in enumerate(self.moteur.comptes_index.values(), 1):
            row = ET.SubElement(rows, "row")
            
            # AccountId
            data_id = ET.SubElement(row, "data")
            data_id.set("column", "0")
            data_id.text = str(i)
            
            # Account (numéro)
            data_account = ET.SubElement(row, "data")
            data_account.set("column", "1")
            data_account.text = compte.code
            
            # Description
            data_desc = ET.SubElement(row, "data")
            data_desc.set("column", "2")
            data_desc.text = compte.libelle
            
            # Debit (ACTIF)
            data_debit = ET.SubElement(row, "data")
            data_debit.set("column", "3")
            data_debit.text = "ACTIF" if compte.nature in ["ACTIF", "CHARGE"] else ""
            
            # Credit (PASSIF)
            data_credit = ET.SubElement(row, "data")
            data_credit.set("column", "4")
            data_credit.text = "PASSIF" if compte.nature in ["PASSIF", "PRODUIT"] else ""
            
            # Group (parent)
            data_group = ET.SubElement(row, "data")
            data_group.set("column", "5")
            data_group.text = compte.parent if compte.parent else ""
            
            # AccountType
            data_type = ET.SubElement(row, "data")
            data_type.set("column", "6")
            data_type.text = "BILAN" if compte.categorie == "bilan" else "GESTION"
            
            # VatCode (vide)
            data_vat = ET.SubElement(row, "data")
            data_vat.set("column", "7")
            data_vat.text = ""
            
            # Rac (sens normal)
            data_rac = ET.SubElement(row, "data")
            data_rac.set("column", "8")
            data_rac.text = "D" if compte.nature in ["ACTIF", "CHARGE"] else "C"
        
        return ET.tostring(root, encoding="UTF-8", xml_declaration=True).decode('utf-8')
    
    def _generer_table1_xml(self, exercice: Optional[Exercice] = None) -> str:
        """Génère le fichier table1.xml (écritures)"""
        
        root = ET.Element("table")
        root.set("name", "Giornale")
        root.set("type", "1")
        
        # Colonnes
        columns = ET.SubElement(root, "columns")
        
        colonnes = [
            ("0", "Date", "date"),
            ("1", "Doc", "string"),
            ("2", "Description", "string"),
            ("3", "Account", "string"),
            ("4", "Debit", "float"),
            ("5", "Credit", "float"),
        ]
        
        for col_id, col_name, col_type in colonnes:
            col = ET.SubElement(columns, "column")
            col.set("id", col_id)
            col.set("name", col_name)
            col.set("type", col_type)
        
        # Lignes (écritures)
        rows = ET.SubElement(root, "rows")
        
        ecritures = self.moteur.ecritures
        
        if exercice:
            ecritures = [e for e in ecritures if exercice.contient_date(e.date)]
        
        for ecriture in sorted(ecritures, key=lambda e: e.date):
            for ligne in ecriture.lignes:
                row = ET.SubElement(rows, "row")
                
                # Date
                data_date = ET.SubElement(row, "data")
                data_date.set("column", "0")
                data_date.text = ecriture.date.isoformat()
                
                # Doc (pièce)
                data_doc = ET.SubElement(row, "data")
                data_doc.set("column", "1")
                data_doc.text = ecriture.piece or ecriture.journal
                
                # Description
                data_desc = ET.SubElement(row, "data")
                data_desc.set("column", "2")
                data_desc.text = ecriture.libelle
                
                # Account
                data_account = ET.SubElement(row, "data")
                data_account.set("column", "3")
                data_account.text = ligne.compte
                
                # Debit
                data_debit = ET.SubElement(row, "data")
                data_debit.set("column", "4")
                data_debit.text = str(float(ligne.debit)) if ligne.debit > 0 else ""
                
                # Credit
                data_credit = ET.SubElement(row, "data")
                data_credit.set("column", "5")
                data_credit.text = str(float(ligne.credit)) if ligne.credit > 0 else ""
        
        return ET.tostring(root, encoding="UTF-8", xml_declaration=True).decode('utf-8')
    
    def _generer_databaseproperties_xml(self) -> str:
        """Génère le fichier databaseproperties.xml"""
        
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<databaseproperties>
    <version>2</version>
    <created>{datetime.now().isoformat()}</created>
    <software>Sahel Accounting</software>
    <softwareversion>1.0.0</softwareversion>
</databaseproperties>"""

