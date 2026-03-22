"""
Export vers PDF
"""

from datetime import date
from decimal import Decimal
from typing import Optional

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("⚠️ reportlab non installé. pip install reportlab")

from ..noyau import MoteurComptable


class ExportPDF:
    """
    Exporte les états financiers vers PDF
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise l'exporteur PDF
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
        
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab est requis pour l'export PDF. pip install reportlab")
    
    def exporter_bilan(self, fichier: str, date_bilan: Optional[date] = None) -> bool:
        """
        Exporte le bilan vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            date_bilan: Date du bilan
            
        Returns:
            True si l'export a réussi
        """
        try:
            from ..etats.bilan import BilanGenerator
            
            doc = SimpleDocTemplate(fichier, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=16, alignment=1)
            story.append(Paragraph("BILAN", titre_style))
            story.append(Spacer(1, 0.5*cm))
            
            if date_bilan:
                story.append(Paragraph(f"Au {date_bilan.strftime('%d/%m/%Y')}", styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
            
            # Générer le bilan
            bilan_gen = BilanGenerator(self.moteur)
            bilan = bilan_gen.generer(date_bilan)
            
            # Données du bilan
            data_actif = [["ACTIF", "Montant (FCFA)"]]
            for section in bilan['actif']['actif_immobilise']['sections']:
                data_actif.append([section["libelle"], f"{section['solde']:,.0f}"])
            for section in bilan['actif']['actif_circulant']['sections']:
                data_actif.append([section["libelle"], f"{section['solde']:,.0f}"])
            data_actif.append(["", ""])
            data_actif.append(["TOTAL ACTIF", f"{bilan['totaux']['total_actif']:,.0f}"])
            
            data_passif = [["PASSIF", "Montant (FCFA)"]]
            for section in bilan['passif']['capitaux_propres']['sections']:
                data_passif.append([section["libelle"], f"{section['solde']:,.0f}"])
            for section in bilan['passif']['dettes']['sections']:
                data_passif.append([section["libelle"], f"{section['solde']:,.0f}"])
            data_passif.append(["", ""])
            data_passif.append(["TOTAL PASSIF", f"{bilan['totaux']['total_passif']:,.0f}"])
            
            # Créer les tableaux
            table_actif = Table(data_actif, colWidths=[12*cm, 4*cm])
            table_actif.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.beige),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            table_passif = Table(data_passif, colWidths=[12*cm, 4*cm])
            table_passif.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.beige),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            story.append(Paragraph("ACTIF", styles['Heading2']))
            story.append(Spacer(1, 0.3*cm))
            story.append(table_actif)
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph("PASSIF", styles['Heading2']))
            story.append(Spacer(1, 0.3*cm))
            story.append(table_passif)
            
            # Vérification de l'équilibre
            diff = bilan['totaux']['total_actif'] - bilan['totaux']['total_passif']
            if abs(diff) > 1:
                story.append(Spacer(1, 0.5*cm))
                story.append(Paragraph(
                    f"⚠️ Écart de {diff:,.0f} FCFA entre l'actif et le passif",
                    styles['Italic']
                ))
            
            doc.build(story)
            print(f"✅ Export PDF bilan réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF bilan: {e}")
            return False
    
    def exporter_compte_resultat(self, fichier: str, date_debut: date, date_fin: date) -> bool:
        """
        Exporte le compte de résultat vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        try:
            from ..etats.compte_resultat import CompteResultatGenerator
            
            doc = SimpleDocTemplate(fichier, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=16, alignment=1)
            story.append(Paragraph("COMPTE DE RÉSULTAT", titre_style))
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph(
                f"Période du {date_debut.strftime('%d/%m/%Y')} au {date_fin.strftime('%d/%m/%Y')}",
                styles['Normal']
            ))
            story.append(Spacer(1, 0.5*cm))
            
            # Générer le compte de résultat
            cr_gen = CompteResultatGenerator(self.moteur)
            cr = cr_gen.generer(date_debut, date_fin)
            
            # Données des produits
            data_produits = [["PRODUITS", "Montant (FCFA)"]]
            for produit in cr['produits']['sections']:
                data_produits.append([produit["libelle"], f"{produit['montant']:,.0f}"])
            data_produits.append(["", ""])
            data_produits.append(["TOTAL PRODUITS", f"{cr['produits']['total']:,.0f}"])
            
            # Données des charges
            data_charges = [["CHARGES", "Montant (FCFA)"]]
            for charge in cr['charges']['sections']:
                data_charges.append([charge["libelle"], f"{charge['montant']:,.0f}"])
            data_charges.append(["", ""])
            data_charges.append(["TOTAL CHARGES", f"{cr['charges']['total']:,.0f}"])
            
            # Créer les tableaux
            table_produits = Table(data_produits, colWidths=[12*cm, 4*cm])
            table_produits.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.lightgreen),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            table_charges = Table(data_charges, colWidths=[12*cm, 4*cm])
            table_charges.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.red),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.lightcoral),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            story.append(Paragraph("PRODUITS", styles['Heading2']))
            story.append(Spacer(1, 0.3*cm))
            story.append(table_produits)
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph("CHARGES", styles['Heading2']))
            story.append(Spacer(1, 0.3*cm))
            story.append(table_charges)
            
            # Résultat
            story.append(Spacer(1, 0.8*cm))
            resultat = cr['resultat']['resultat']
            if resultat >= 0:
                resultat_style = ParagraphStyle('Resultat', parent=styles['Heading2'], textColor=colors.green)
                story.append(Paragraph(f"RÉSULTAT : BÉNÉFICE DE {resultat:,.0f} FCFA", resultat_style))
            else:
                resultat_style = ParagraphStyle('Resultat', parent=styles['Heading2'], textColor=colors.red)
                story.append(Paragraph(f"RÉSULTAT : PERTE DE {abs(resultat):,.0f} FCFA", resultat_style))
            
            doc.build(story)
            print(f"✅ Export PDF compte de résultat réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF compte de résultat: {e}")
            return False
    
    def exporter_balance(self, fichier: str, date_debut: Optional[date] = None,
                         date_fin: Optional[date] = None) -> bool:
        """
        Exporte la balance générale vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        try:
            from ..etats.balance import BalanceGenerator
            
            doc = SimpleDocTemplate(fichier, pagesize=landscape(A4))
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=16, alignment=1)
            story.append(Paragraph("BALANCE GÉNÉRALE", titre_style))
            story.append(Spacer(1, 0.5*cm))
            
            if date_debut or date_fin:
                debut = date_debut.strftime('%d/%m/%Y') if date_debut else "début"
                fin = date_fin.strftime('%d/%m/%Y') if date_fin else "fin"
                story.append(Paragraph(f"Période du {debut} au {fin}", styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
            
            # Générer la balance
            balance_gen = BalanceGenerator(self.moteur)
            balance = balance_gen.generer(date_debut, date_fin, inclure_soldes_nuls=False)
            
            # Données de la balance
            data = [["Code", "Libellé", "Total Débit", "Total Crédit", "Solde Débiteur", "Solde Créditeur"]]
            
            for ligne in balance[:100]:  # Limiter à 100 lignes pour le PDF
                data.append([
                    ligne["code"],
                    ligne["libelle"],
                    f"{ligne['total_debit']:,.0f}",
                    f"{ligne['total_credit']:,.0f}",
                    f"{ligne['solde_debiteur']:,.0f}",
                    f"{ligne['solde_crediteur']:,.0f}"
                ])
            
            if len(balance) > 100:
                data.append(["", f"... et {len(balance) - 100} autres comptes", "", "", "", ""])
            
            # Calcul des totaux
            total_debit = sum(l["total_debit"] for l in balance)
            total_credit = sum(l["total_credit"] for l in balance)
            data.append(["", "TOTAUX", f"{total_debit:,.0f}", f"{total_credit:,.0f}", "", ""])
            
            # Créer le tableau
            table = Table(data, colWidths=[2.5*cm, 7*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.beige),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            story.append(table)
            
            # Vérification de l'équilibre
            story.append(Spacer(1, 0.5*cm))
            if total_debit == total_credit:
                story.append(Paragraph("✅ BALANCE ÉQUILIBRÉE", styles['Normal']))
            else:
                story.append(Paragraph(
                    f"❌ BALANCE DÉSÉQUILIBRÉE : Écart de {abs(total_debit - total_credit):,.0f} FCFA",
                    styles['Normal']
                ))
            
            doc.build(story)
            print(f"✅ Export PDF balance réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF balance: {e}")
            return False
    
    def exporter_journal(self, fichier: str, date_debut: Optional[date] = None,
                         date_fin: Optional[date] = None, journal: Optional[str] = None) -> bool:
        """
        Exporte le journal général vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            journal: Code journal (optionnel)
            
        Returns:
            True si l'export a réussi
        """
        try:
            from ..etats.journal_general import JournalGeneralGenerator
            
            doc = SimpleDocTemplate(fichier, pagesize=landscape(A4))
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=16, alignment=1)
            if journal:
                story.append(Paragraph(f"JOURNAL {journal}", titre_style))
            else:
                story.append(Paragraph("JOURNAL GÉNÉRAL", titre_style))
            story.append(Spacer(1, 0.5*cm))
            
            if date_debut or date_fin:
                debut = date_debut.strftime('%d/%m/%Y') if date_debut else "début"
                fin = date_fin.strftime('%d/%m/%Y') if date_fin else "fin"
                story.append(Paragraph(f"Période du {debut} au {fin}", styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
            
            # Générer le journal
            journal_gen = JournalGeneralGenerator(self.moteur)
            ecritures = journal_gen.generer(date_debut, date_fin, journal)
            
            # Données du journal
            data = [["Date", "Journal", "Pièce", "Libellé", "Compte", "Débit", "Crédit"]]
            
            total_debit = Decimal(0)
            total_credit = Decimal(0)
            
            for ligne in ecritures[:500]:  # Limiter à 500 lignes pour le PDF
                data.append([
                    ligne["date"].strftime('%d/%m/%Y'),
                    ligne["journal"],
                    ligne["piece"] or "",
                    ligne["libelle"][:40],
                    ligne["compte"],
                    f"{ligne['debit']:,.0f}" if ligne['debit'] > 0 else "",
                    f"{ligne['credit']:,.0f}" if ligne['credit'] > 0 else ""
                ])
                total_debit += ligne["debit"]
                total_credit += ligne["credit"]
            
            if len(ecritures) > 500:
                data.append(["", "", "", f"... et {len(ecritures) - 500} autres lignes", "", "", ""])
            
            data.append(["", "", "", "TOTAUX", "", f"{total_debit:,.0f}", f"{total_credit:,.0f}"])
            
            # Créer le tableau
            table = Table(data, colWidths=[2*cm, 1.5*cm, 2*cm, 6*cm, 2*cm, 2.5*cm, 2.5*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (5, 0), (6, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.beige),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            story.append(table)
            
            # Vérification de l'équilibre
            story.append(Spacer(1, 0.5*cm))
            if total_debit == total_credit:
                story.append(Paragraph("✅ JOURNAL ÉQUILIBRÉ", styles['Normal']))
            else:
                story.append(Paragraph(
                    f"❌ JOURNAL DÉSÉQUILIBRÉ : Écart de {abs(total_debit - total_credit):,.0f} FCFA",
                    styles['Normal']
                ))
            
            doc.build(story)
            print(f"✅ Export PDF journal réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF journal: {e}")
            return False
    
    def exporter_grand_livre(self, fichier: str, code_compte: str,
                             date_debut: Optional[date] = None,
                             date_fin: Optional[date] = None) -> bool:
        """
        Exporte le grand livre d'un compte vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            code_compte: Code du compte
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        try:
            from ..etats.grand_livre import GrandLivreGenerator
            
            doc = SimpleDocTemplate(fichier, pagesize=landscape(A4))
            styles = getSampleStyleSheet()
            story = []
            
            # Titre
            compte = self.moteur.comptes_index.get(code_compte)
            if not compte:
                return False
            
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=16, alignment=1)
            story.append(Paragraph(f"GRAND LIVRE DU COMPTE {code_compte}", titre_style))
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph(compte.libelle, styles['Normal']))
            story.append(Spacer(1, 0.5*cm))
            
            if date_debut or date_fin:
                debut = date_debut.strftime('%d/%m/%Y') if date_debut else "début"
                fin = date_fin.strftime('%d/%m/%Y') if date_fin else "fin"
                story.append(Paragraph(f"Période du {debut} au {fin}", styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
            
            # Générer le grand livre
            grand_livre_gen = GrandLivreGenerator(self.moteur)
            gl = grand_livre_gen.generer(code_compte, date_debut, date_fin)
            
            # Données du grand livre
            data = [["Date", "Journal", "Pièce", "Libellé", "Débit", "Crédit", "Solde"]]
            
            for mvt in gl["mouvements"]:
                data.append([
                    mvt["date"].strftime('%d/%m/%Y'),
                    mvt["journal"],
                    mvt["piece"] or "",
                    mvt["libelle"][:35],
                    f"{mvt['debit']:,.0f}" if mvt['debit'] > 0 else "",
                    f"{mvt['credit']:,.0f}" if mvt['credit'] > 0 else "",
                    f"{mvt['solde']:,.0f}"
                ])
            
            data.append(["", "", "", "SOLDE FINAL", "", "", f"{gl['solde_final']:,.0f}"])
            
            # Créer le tableau
            table = Table(data, colWidths=[2*cm, 1.5*cm, 2*cm, 7*cm, 2.5*cm, 2.5*cm, 2.5*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (4, 0), (6, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.black),
                ('BACKGROUND', (-1, -1), (-1, -1), colors.beige),
                ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold')
            ]))
            
            story.append(table)
            
            doc.build(story)
            print(f"✅ Export PDF grand livre réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF grand livre: {e}")
            return False
    
    def exporter_rapport_complet(self, fichier: str, date_debut: date, date_fin: date) -> bool:
        """
        Exporte un rapport complet (bilan, compte de résultat, balance) vers PDF
        
        Args:
            fichier: Chemin du fichier de sortie
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        try:
            doc = SimpleDocTemplate(fichier, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Page de garde
            titre_style = ParagraphStyle('Titre', parent=styles['Title'], fontSize=20, alignment=1)
            story.append(Paragraph("RAPPORT COMPTABLE", titre_style))
            story.append(Spacer(1, 1*cm))
            story.append(Paragraph(f"Période du {date_debut.strftime('%d/%m/%Y')} au {date_fin.strftime('%d/%m/%Y')}", styles['Normal']))
            story.append(Spacer(1, 1*cm))
            story.append(Paragraph(f"Généré le {date.today().strftime('%d/%m/%Y')}", styles['Normal']))
            story.append(PageBreak())
            
            # Compte de résultat
            story.append(Paragraph("1. COMPTE DE RÉSULTAT", styles['Heading1']))
            story.append(Spacer(1, 0.3*cm))
            
            # Générer le compte de résultat
            cr_gen = CompteResultatGenerator(self.moteur)
            cr = cr_gen.generer(date_debut, date_fin)
            
            data_cr = [["PRODUITS", "Montant (FCFA)"]]
            for produit in cr['produits']['sections']:
                data_cr.append([produit["libelle"], f"{produit['montant']:,.0f}"])
            data_cr.append(["", ""])
            data_cr.append(["TOTAL PRODUITS", f"{cr['produits']['total']:,.0f}"])
            data_cr.append(["", ""])
            data_cr.append(["CHARGES", ""])
            for charge in cr['charges']['sections']:
                data_cr.append([charge["libelle"], f"{charge['montant']:,.0f}"])
            data_cr.append(["", ""])
            data_cr.append(["TOTAL CHARGES", f"{cr['charges']['total']:,.0f}"])
            data_cr.append(["", ""])
            resultat = cr['resultat']['resultat']
            if resultat >= 0:
                data_cr.append(["RÉSULTAT", f"BÉNÉFICE DE {resultat:,.0f} FCFA"])
            else:
                data_cr.append(["RÉSULTAT", f"PERTE DE {abs(resultat):,.0f} FCFA"])
            
            table_cr = Table(data_cr, colWidths=[12*cm, 4*cm])
            table_cr.setStyle(TableStyle([
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('BACKGROUND', (0, 4), (-1, 4), colors.red),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT')
            ]))
            story.append(table_cr)
            story.append(PageBreak())
            
            # Bilan
            story.append(Paragraph("2. BILAN", styles['Heading1']))
            story.append(Spacer(1, 0.3*cm))
            
            bilan_gen = BilanGenerator(self.moteur)
            bilan = bilan_gen.generer(date_fin)
            
            data_actif = [["ACTIF", "Montant (FCFA)"]]
            for section in bilan['actif']['actif_immobilise']['sections']:
                data_actif.append([section["libelle"], f"{section['solde']:,.0f}"])
            for section in bilan['actif']['actif_circulant']['sections']:
                data_actif.append([section["libelle"], f"{section['solde']:,.0f}"])
            data_actif.append(["TOTAL ACTIF", f"{bilan['totaux']['total_actif']:,.0f}"])
            
            data_passif = [["PASSIF", "Montant (FCFA)"]]
            for section in bilan['passif']['capitaux_propres']['sections']:
                data_passif.append([section["libelle"], f"{section['solde']:,.0f}"])
            for section in bilan['passif']['dettes']['sections']:
                data_passif.append([section["libelle"], f"{section['solde']:,.0f}"])
            data_passif.append(["TOTAL PASSIF", f"{bilan['totaux']['total_passif']:,.0f}"])
            
            table_actif = Table(data_actif, colWidths=[12*cm, 4*cm])
            table_actif.setStyle(TableStyle([
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT')
            ]))
            
            table_passif = Table(data_passif, colWidths=[12*cm, 4*cm])
            table_passif.setStyle(TableStyle([
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT')
            ]))
            
            story.append(Paragraph("ACTIF", styles['Heading2']))
            story.append(table_actif)
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph("PASSIF", styles['Heading2']))
            story.append(table_passif)
            
            doc.build(story)
            print(f"✅ Export PDF rapport complet réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export PDF rapport complet: {e}")
            return False
        
        