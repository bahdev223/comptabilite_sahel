"""
Tests des services métier - Version réelle
"""

import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from ..syscohada.chargeur import ChargeurPlanComptable
from ..noyau.moteur import MoteurComptable
from ..modeles import Exercice, Tiers
from ..services.saisie_service import ServiceSaisie
from ..services.validation_service import ServiceValidation
from ..services.cloture_service import ServiceCloture
from ..services.lettrage_service import ServiceLettrage


class TestServices(unittest.TestCase):
    """Tests pour les services métier - AVEC LE VRAI PLAN COMPTABLE"""
    
    def setUp(self):
        """Préparation - LIRE LE VRAI FICHIER"""
        self.json_file = Path(__file__).parent.parent / "syscohada" / "plan_comptable.json"
        
        if not self.json_file.exists():
            self.fail(f"Fichier plan comptable introuvable: {self.json_file}")
        
        self.chargeur = ChargeurPlanComptable(str(self.json_file))
        self.chargeur.charger()
        
        self.exercice = Exercice(
            code="2026",
            date_debut=date(2026, 1, 1),
            date_fin=date(2026, 12, 31)
        )
        
        self.moteur = MoteurComptable(self.chargeur, self.exercice)
        
        # Créer des tiers de test avec des comptes QUI EXISTENT DANS LE VRAI PLAN
        self.client = Tiers(
            code="CL001",
            nom="Client Test",
            type="CLIENT",
            compte="4111"  # Client - existe dans le vrai plan
        )
        
        self.fournisseur = Tiers(
            code="FR001",
            nom="Fournisseur Test",
            type="FOURNISSEUR",
            compte="4011"  # Fournisseur - existe dans le vrai plan
        )
        
        self.personnel = Tiers(
            code="PE001",
            nom="Jean Dupont",
            type="PERSONNEL",
            compte="4211"  # Personnel - existe dans le vrai plan
        )
    
    def tearDown(self):
        """NE RIEN FAIRE - GARDER LE FICHIER INTACT"""
        pass
    
    def test_service_saisie_vente(self):
        """Test de saisie d'une vente"""
        service = ServiceSaisie(self.moteur)
        
        ecriture = service.saisir_vente(
            date_ecriture=date(2026, 6, 15),
            client=self.client,
            montant=Decimal(100000)
        )
        
        self.assertEqual(len(self.moteur.ecritures), 1)
        solde_client = self.moteur.calculer_solde_compte("4111")
        self.assertEqual(solde_client, Decimal(100000))
    
    # ... tous les autres tests utilisent les comptes qui existent vraiment ...


if __name__ == "__main__":
    unittest.main()
        