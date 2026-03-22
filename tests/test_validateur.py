"""
Tests du validateur SYSCOHADA - Version réelle
"""

import unittest
from decimal import Decimal
from datetime import date
from pathlib import Path

from ..syscohada.chargeur import ChargeurPlanComptable
from ..syscohada.validateur import (
    ValidateurSYSCOHADA,
    ErreurCompteInexistant,
    ErreurCompteNonImputable,
    ErreurCompteInvalide
)


class TestValidateurSYSCOHADA(unittest.TestCase):
    """Tests pour le validateur SYSCOHADA - avec le vrai fichier"""
    
    def setUp(self):
        """Préparation - utilise le vrai fichier"""
        self.json_file = Path(__file__).parent.parent / "syscohada" / "plan_comptable.json"
        
        if not self.json_file.exists():
            self.skipTest(f"Fichier plan comptable introuvable: {self.json_file}")
        
        self.chargeur = ChargeurPlanComptable(str(self.json_file))
        self.chargeur.charger()
        self.validateur = ValidateurSYSCOHADA(self.chargeur)
    
    def tearDown(self):
        """NE PAS SUPPRIMER LE FICHIER"""
        pass
    
    def test_valider_existence_compte(self):
        """Test de validation d'existence de compte - utiliser un compte qui existe"""
        # Compte qui existe dans le vrai plan
        compte = self.validateur.valider_existence_compte("10")
        self.assertEqual(compte.code, "10")
        
        # Compte qui n'existe pas
        with self.assertRaises(ErreurCompteInexistant):
            self.validateur.valider_existence_compte("9999")
    
    def test_valider_imputabilite(self):
        """Test de validation d'imputabilité"""
        # Compte imputable (compte de niveau 3 ou 4)
        compte = self.validateur.valider_imputabilite("1011")
        self.assertEqual(compte.code, "1011")
        
        # Compte non imputable (classe)
        with self.assertRaises(ErreurCompteNonImputable):
            self.validateur.valider_imputabilite("1")
    
    def test_valider_ligne_ecriture(self):
        """Test de validation d'une ligne d'écriture"""
        # Ligne valide avec un compte qui existe
        ligne_ok = {"compte": "1011", "debit": Decimal(1000), "credit": Decimal(0)}
        compte = self.validateur.valider_ligne_ecriture(ligne_ok)
        self.assertEqual(compte.code, "1011")
        
        # Ligne sans montant
        ligne_vide = {"compte": "1011", "debit": Decimal(0), "credit": Decimal(0)}
        with self.assertRaises(ErreurCompteInvalide):
            self.validateur.valider_ligne_ecriture(ligne_vide)
    
    def test_valider_compte_lettrage(self):
        """Test de validation des comptes lettrables"""
        # Compte lettrable (client)
        compte = self.validateur.valider_compte_lettrage("4111")
        self.assertEqual(compte.code, "4111")
        
        # Compte non lettrable
        with self.assertRaises(ErreurCompteInvalide):
            self.validateur.valider_compte_lettrage("1011")
    
    def test_get_statistiques(self):
        """Test des statistiques"""
        stats = self.validateur.get_statistiques()
        
        self.assertGreater(stats["total_comptes"], 800)  # Plus de 800 comptes
        self.assertGreater(stats["comptes_imputables"], 500)


if __name__ == "__main__":
    unittest.main()
    
    