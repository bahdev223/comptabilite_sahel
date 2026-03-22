"""
Tests du chargeur de plan comptable - Version réelle
"""

import unittest
from pathlib import Path

from ..syscohada.chargeur import ChargeurPlanComptable


class TestChargeurPlanComptable(unittest.TestCase):
    """Tests pour le chargeur de plan comptable - AVEC LE VRAI FICHIER"""
    
    def setUp(self):
        """Préparation - LIRE LE VRAI FICHIER"""
        self.json_file = Path(__file__).parent.parent / "syscohada" / "plan_comptable.json"
        
        if not self.json_file.exists():
            self.fail(f"Fichier plan comptable introuvable: {self.json_file}")
        
        # LIRE seulement - PAS D'ÉCRITURE !
        self.chargeur = ChargeurPlanComptable(str(self.json_file))
        self.chargeur.charger()
    
    def tearDown(self):
        """NE RIEN FAIRE - GARDER LE FICHIER INTACT"""
        pass
    
    def test_charger_fichier(self):
        """Test du chargement du fichier JSON"""
        comptes = self.chargeur.comptes
        self.assertGreater(len(comptes), 800, "Le fichier devrait contenir plus de 800 comptes")
        self.assertIsNotNone(self.chargeur.metadata)
    
    def test_get_compte(self):
        """Test de récupération d'un compte par code"""
        compte = self.chargeur.get_compte("10")
        self.assertIsNotNone(compte)
        self.assertEqual(compte.code, "10")
        self.assertEqual(compte.libelle, "CAPITAL")
    
    def test_get_comptes_by_classe(self):
        """Test de récupération des comptes par classe"""
        comptes_classe1 = self.chargeur.get_comptes_by_classe("1")
        self.assertGreater(len(comptes_classe1), 50, "La classe 1 devrait avoir beaucoup de comptes")
    
    def test_get_comptes_mouvement(self):
        """Test de récupération des comptes imputables"""
        mouvements = self.chargeur.get_comptes_mouvement()
        self.assertGreater(len(mouvements), 500, "Plus de 500 comptes devraient être imputables")
    
    def test_get_enfants(self):
        """Test de récupération des enfants d'un compte"""
        enfants = self.chargeur.get_enfants("10")
        self.assertGreater(len(enfants), 0, "Le compte 10 devrait avoir des enfants")
    
    def test_proprietes_compte(self):
        """Test des propriétés du compte"""
        compte = self.chargeur.get_compte("10")
        self.assertEqual(compte.classe, "1")
        self.assertFalse(compte.est_racine)
        
        classe = self.chargeur.get_compte("1")
        self.assertTrue(classe.est_racine)
    
    def test_hierarchie_complete(self):
        """Test de la hiérarchie complète"""
        # Vérifier que 10 est enfant de 1
        compte10 = self.chargeur.get_compte("10")
        self.assertEqual(compte10.parent, "1")
        
        # Vérifier que 101 est enfant de 10
        compte101 = self.chargeur.get_compte("101")
        self.assertEqual(compte101.parent, "10")
        
        # Vérifier que 1011 est enfant de 101
        compte1011 = self.chargeur.get_compte("1011")
        self.assertEqual(compte1011.parent, "101")


if __name__ == "__main__":
    unittest.main()
    