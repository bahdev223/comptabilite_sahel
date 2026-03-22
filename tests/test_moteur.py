"""
Tests du moteur comptable - Version réelle
"""

import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from ..syscohada.chargeur import ChargeurPlanComptable
from ..noyau.moteur import MoteurComptable
from ..noyau.exceptions import ErreurEcritureDeséquilibrée
from ..modeles import Ecriture, LigneEcriture, Exercice


class TestMoteurComptable(unittest.TestCase):
    """Tests pour le moteur comptable - avec le vrai fichier"""
    
    def setUp(self):
        """Préparation - utilise le vrai fichier"""
        self.json_file = Path(__file__).parent.parent / "syscohada" / "plan_comptable.json"
        
        if not self.json_file.exists():
            self.skipTest(f"Fichier plan comptable introuvable: {self.json_file}")
        
        self.chargeur = ChargeurPlanComptable(str(self.json_file))
        self.chargeur.charger()
        
        self.exercice = Exercice(
            code="2026",
            date_debut=date(2026, 1, 1),
            date_fin=date(2026, 12, 31)
        )
        
        self.moteur = MoteurComptable(self.chargeur, self.exercice)
    
    def tearDown(self):
        """NE PAS SUPPRIMER LE FICHIER"""
        pass
    
    def test_enregistrer_ecriture_valide(self):
        """Test d'enregistrement d'une écriture valide"""
        ecriture = Ecriture(
            date=date(2026, 6, 15),
            libelle="Vente",
            journal="VN",
            lignes=[
                LigneEcriture(compte="4111", debit=Decimal(100000)),  # Client
                LigneEcriture(compte="7011", credit=Decimal(100000))   # Vente
            ]
        )
        
        resultat = self.moteur.enregistrer_ecriture(ecriture)
        self.assertEqual(resultat.id, ecriture.id)
        self.assertEqual(len(self.moteur.ecritures), 1)
    
    def test_calculer_solde_compte(self):
        """Test de calcul du solde d'un compte"""
        ecriture = Ecriture(
            date=date(2026, 6, 15),
            libelle="Vente",
            journal="VN",
            lignes=[
                LigneEcriture(compte="4111", debit=Decimal(100000)),
                LigneEcriture(compte="7011", credit=Decimal(100000))
            ]
        )
        
        self.moteur.enregistrer_ecriture(ecriture)
        
        solde = self.moteur.calculer_solde_compte("4111")
        self.assertEqual(solde, Decimal(100000))
    
    def test_balance_generale(self):
        """Test de génération de la balance générale"""
        ecriture = Ecriture(
            date=date(2026, 6, 15),
            libelle="Vente",
            journal="VN",
            lignes=[
                LigneEcriture(compte="4111", debit=Decimal(100000)),
                LigneEcriture(compte="7011", credit=Decimal(100000))
            ]
        )
        
        self.moteur.enregistrer_ecriture(ecriture)
        balance = self.moteur.balance_generale()
        
        self.assertGreater(len(balance), 0)
        
        # Vérifier les comptes utilisés
        comptes_dans_balance = [b["code"] for b in balance]
        self.assertIn("4111", comptes_dans_balance)
        self.assertIn("7011", comptes_dans_balance)
    
    def test_grand_livre(self):
        """Test de génération du grand livre"""
        ecriture = Ecriture(
            date=date(2026, 6, 15),
            libelle="Vente",
            journal="VN",
            lignes=[
                LigneEcriture(compte="4111", debit=Decimal(100000)),
                LigneEcriture(compte="7011", credit=Decimal(100000))
            ]
        )
        
        self.moteur.enregistrer_ecriture(ecriture)
        
        grand_livre = self.moteur.grand_livre("4111")
        self.assertEqual(grand_livre["compte"]["code"], "4111")
        self.assertEqual(len(grand_livre["mouvements"]), 1)
        self.assertEqual(grand_livre["solde_final"], Decimal(100000))
    
    def test_journal_general(self):
        """Test de génération du journal général"""
        ecriture = Ecriture(
            date=date(2026, 6, 15),
            libelle="Vente",
            journal="VN",
            lignes=[
                LigneEcriture(compte="4111", debit=Decimal(100000)),
                LigneEcriture(compte="7011", credit=Decimal(100000))
            ]
        )
        
        self.moteur.enregistrer_ecriture(ecriture)
        
        journal = self.moteur.journal_general()
        self.assertEqual(len(journal), 2)


if __name__ == "__main__":
    unittest.main()
    
    