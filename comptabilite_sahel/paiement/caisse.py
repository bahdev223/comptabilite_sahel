"""
Paiement par espèces (caisse)
"""

from decimal import Decimal
from typing import Optional

from .interfaces import PaiementInterface, PaiementResultat


class PaiementCaisse(PaiementInterface):
    """
    Paiement en espèces
    
    Impact comptable:
        - Débit: Compte de caisse (571)
        - Crédit: Compte de vente (701)
    """
    
    COMPTE_CAISSE = "5711"  # Caisse principale
    
    def __init__(self, moteur_comptable=None):
        """
        Args:
            moteur_comptable: Instance du moteur comptable (pour créer l'écriture)
        """
        self.moteur = moteur_comptable
    
    @property
    def compte_comptable(self) -> str:
        return self.COMPTE_CAISSE
    
    def payer(self, montant: Decimal, reference: str = None, **kwargs) -> PaiementResultat:
        """
        Enregistre un paiement en espèces
        
        Args:
            montant: Montant à payer
            reference: Référence (n° ticket, etc.)
            **kwargs: client, vente, etc.
        """
        try:
            ecriture = None
            
            if self.moteur:
                # Créer l'écriture comptable
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                client = kwargs.get("client")
                vente = kwargs.get("vente")
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=f"Paiement {reference or ''} - {client.nom if client else 'Client'}"[:255],
                    journal="BQ",
                    lignes=[
                        LigneEcriture(
                            compte=self.COMPTE_CAISSE,
                            debit=montant
                        ),
                        LigneEcriture(
                            compte="7011",  # Compte de vente
                            credit=montant
                        )
                    ]
                )
                
                self.moteur.enregistrer_ecriture(ecriture)
            
            return PaiementResultat(
                success=True,
                montant=montant,
                mode="especes",
                reference=reference,
                message="Paiement en espèces effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode="especes",
                reference=reference,
                message=str(e)
            )
    
    def rembourser(self, reference: str, montant: Decimal = None) -> PaiementResultat:
        """Rembourse un paiement en espèces"""
        try:
            ecriture = None
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=f"Remboursement {reference}",
                    journal="OD",
                    lignes=[
                        LigneEcriture(
                            compte=self.COMPTE_CAISSE,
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
                mode="especes",
                reference=reference,
                message="Remboursement effectué",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode="especes",
                reference=reference,
                message=str(e)
            )
            
            