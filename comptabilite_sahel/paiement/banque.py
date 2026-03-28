"""
Paiement par carte bancaire ou virement
"""

from decimal import Decimal
from typing import Optional

from .interfaces import PaiementInterface, PaiementResultat


class PaiementBanque(PaiementInterface):
    """
    Paiement par carte bancaire ou virement
    
    Impact comptable:
        - Débit: Compte de banque (521)
        - Crédit: Compte de vente (701)
    """
    
    COMPTE_BANQUE = "5211"  # Banque principale
    
    def __init__(self, moteur_comptable=None, compte_banque: str = None):
        self.moteur = moteur_comptable
        self.compte_banque = compte_banque or self.COMPTE_BANQUE
    
    @property
    def compte_comptable(self) -> str:
        return self.compte_banque
    
    def payer(self, montant: Decimal, reference: str = None, **kwargs) -> PaiementResultat:
        """
        Enregistre un paiement par carte/virement
        
        Args:
            montant: Montant à payer
            reference: Référence transaction
            **kwargs: client, vente, etc.
        """
        try:
            ecriture = None
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                client = kwargs.get("client")
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=f"Paiement carte {reference or ''} - {client.nom if client else 'Client'}"[:255],
                    journal="BQ",
                    lignes=[
                        LigneEcriture(
                            compte=self.compte_banque,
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
                mode="carte",
                reference=reference,
                message="Paiement par carte effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode="carte",
                reference=reference,
                message=str(e)
            )
    
    def rembourser(self, reference: str, montant: Decimal = None) -> PaiementResultat:
        """Rembourse un paiement par carte"""
        try:
            ecriture = None
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=f"Remboursement carte {reference}",
                    journal="OD",
                    lignes=[
                        LigneEcriture(
                            compte=self.compte_banque,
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
                mode="carte",
                reference=reference,
                message="Remboursement effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode="carte",
                reference=reference,
                message=str(e)
            )
            
            
            