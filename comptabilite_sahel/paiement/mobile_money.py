"""
Paiement par Mobile Money (Orange Money, Wave, Moov Money, etc.)
"""

from decimal import Decimal
from typing import Optional

from .interfaces import PaiementInterface, PaiementResultat


class PaiementMobileMoney(PaiementInterface):
    """
    Paiement par Mobile Money
    
    Impact comptable:
        - Débit: Compte mobile money (sous-compte de caisse ou banque)
        - Crédit: Compte de vente (701)
    
    Par défaut, on utilise un compte de caisse spécifique pour mobile money
    """
    
    COMPTE_MOBILE_MONEY = "5712"  # Caisse mobile money
    
    def __init__(self, moteur_comptable=None, operateur: str = "orange_money", compte: str = None):
        """
        Args:
            moteur_comptable: Instance du moteur comptable
            operateur: orange_money, wave, moov_money, etc.
            compte: Compte comptable spécifique (optionnel)
        """
        self.moteur = moteur_comptable
        self.operateur = operateur
        self.compte = compte or self.COMPTE_MOBILE_MONEY
    
    @property
    def compte_comptable(self) -> str:
        return self.compte
    
    def payer(self, montant: Decimal, reference: str = None, **kwargs) -> PaiementResultat:
        """
        Enregistre un paiement par mobile money
        
        Args:
            montant: Montant à payer
            reference: Référence transaction mobile money
            **kwargs: client, vente, numéro_téléphone
        """
        try:
            ecriture = None
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                client = kwargs.get("client")
                telephone = kwargs.get("telephone")
                
                libelle = f"Paiement {self.operateur} {reference or ''}"
                if telephone:
                    libelle += f" - {telephone}"
                if client:
                    libelle += f" - {client.nom}"
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=libelle[:255],
                    journal="BQ",
                    lignes=[
                        LigneEcriture(
                            compte=self.compte,
                            debit=montant
                        ),
                        LigneEcriture(
                            compte="7011",
                            credit=montant
                        )
                    ]
                )
                
                self.moteur.enregistrer_ecriture(ecriture)
            
            return PaiementResultat(
                success=True,
                montant=montant,
                mode=f"mobile_money_{self.operateur}",
                reference=reference,
                message=f"Paiement par {self.operateur} effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode=f"mobile_money_{self.operateur}",
                reference=reference,
                message=str(e)
            )
    
    def rembourser(self, reference: str, montant: Decimal = None) -> PaiementResultat:
        """Rembourse un paiement mobile money"""
        try:
            ecriture = None
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=f"Remboursement {self.operateur} {reference}",
                    journal="OD",
                    lignes=[
                        LigneEcriture(
                            compte=self.compte,
                            credit=montant
                        ),
                        LigneEcriture(
                            compte="7011",
                            debit=montant
                        )
                    ]
                )
                
                self.moteur.enregistrer_ecriture(ecriture)
            
            return PaiementResultat(
                success=True,
                montant=montant,
                mode=f"mobile_money_{self.operateur}",
                reference=reference,
                message="Remboursement effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode=f"mobile_money_{self.operateur}",
                reference=reference,
                message=str(e)
            )
            
            