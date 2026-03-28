"""
Virement interne - Transfert d'argent entre comptes (caisse, banque, mobile money)
"""

from decimal import Decimal
from typing import Optional, Dict

from .interfaces import PaiementResultat


class VirementInterne:
    """
    Virement interne entre comptes
    
    Principe:
        1. Cherche le compte dans le plan comptable chargé (JSON)
        2. Si trouvé → utilise ce compte
        3. Si non trouvé → utilise le compte par défaut
    """
    
    # Comptes par défaut (fallback si non trouvés dans le JSON)
    COMPTES_PAR_DEFAUT = {
        "caisse": "5711",
        "caisse_principale": "5711",
        "banque": "5211",
        "banque_principale": "5211",
        "orange_money": "5712",
        "wave": "5713",
        "moov_money": "5714",
        "carte": "5212",
        "virement": "5211",
    }
    
    def __init__(self, moteur_comptable=None):
        """
        Args:
            moteur_comptable: Instance du moteur comptable (contient le plan comptable)
        """
        self.moteur = moteur_comptable
        self._cache_comptes: Dict[str, str] = {}  # Cache des comptes trouvés
    
    def _get_compte(self, nom: str) -> Optional[str]:
        """
        Retourne le compte comptable pour un nom de compte
        
        Logique:
            1. Vérifier dans le cache
            2. Chercher dans le plan comptable (JSON)
            3. Si trouvé → utiliser et cacher
            4. Si non trouvé → utiliser le compte par défaut
        """
        nom = nom.lower()
        
        # Vérifier dans le cache
        if nom in self._cache_comptes:
            return self._cache_comptes[nom]
        
        # Chercher dans le plan comptable (JSON)
        if self.moteur and hasattr(self.moteur, 'comptes_index'):
            # Chercher par libellé (approche flexible)
            for code, compte in self.moteur.comptes_index.items():
                # Vérifier si le libellé du compte correspond
                if compte.libelle and nom in compte.libelle.lower():
                    self._cache_comptes[nom] = code
                    return code
                
                # Vérifier par alias (si le compte a un alias)
                if hasattr(compte, 'alias') and compte.alias:
                    for alias in compte.alias:
                        if nom in alias.lower():
                            self._cache_comptes[nom] = code
                            return code
            
            # Chercher par code direct (ex: "5711")
            if nom.isdigit() and len(nom) in (3, 4):
                # Vérifier si le code existe dans le plan comptable
                if nom in self.moteur.comptes_index:
                    self._cache_comptes[nom] = nom
                    return nom
        
        # Fallback: utiliser le compte par défaut
        compte_defaut = self.COMPTES_PAR_DEFAUT.get(nom)
        if compte_defaut:
            self._cache_comptes[nom] = compte_defaut
            return compte_defaut
        
        return None
    
    def transferer(self, 
                   source: str, 
                   destination: str, 
                   montant: Decimal,
                   reference: str = None,
                   motif: str = None,
                   frais: Decimal = Decimal(0),
                   journal: str = "TR") -> PaiementResultat:
        """
        Effectue un virement interne
        
        Args:
            source: Compte source (caisse, banque, orange_money, wave, etc.)
            destination: Compte destination
            montant: Montant à transférer
            reference: Référence du transfert
            motif: Motif du transfert
            frais: Frais de transaction (ex: Orange Money prend 1%)
            journal: Code journal (TR = Trésorerie, VI = Virement interne)
        
        Returns:
            PaiementResultat avec l'écriture comptable
        """
        try:
            # Vérifier le solde source
            if self.moteur:
                compte_source_code = self._get_compte(source)
                if compte_source_code:
                    solde = self.moteur.calculer_solde_compte(compte_source_code)
                    if solde < montant:
                        return PaiementResultat(
                            success=False,
                            montant=montant,
                            mode="virement_interne",
                            reference=reference,
                            message=f"Solde insuffisant: {solde:,.0f} FCFA < {montant:,.0f} FCFA"
                        )
            
            # Récupérer les comptes comptables
            compte_source = self._get_compte(source)
            compte_dest = self._get_compte(destination)
            
            if not compte_source or not compte_dest:
                return PaiementResultat(
                    success=False,
                    montant=montant,
                    mode="virement_interne",
                    reference=reference,
                    message=f"Compte inconnu: source={source}, destination={destination}"
                )
            
            ecriture = None
            lignes = []
            
            if self.moteur:
                from ..modeles.ecriture import Ecriture, LigneEcriture
                from datetime import date
                
                # Ligne principale: transfert
                libelle = f"Virement interne: {source} → {destination}"
                if reference:
                    libelle += f" - {reference}"
                if motif:
                    libelle += f" ({motif})"
                
                lignes.append(LigneEcriture(
                    compte=compte_source,
                    credit=montant  # Le compte source diminue
                ))
                lignes.append(LigneEcriture(
                    compte=compte_dest,
                    debit=montant   # Le compte destination augmente
                ))
                
                # Gestion des frais (ex: Orange Money prend 1%)
                if frais > 0:
                    frais_compte = self._get_compte("frais_transaction")
                    if not frais_compte:
                        frais_compte = "629"  # Compte de charges par défaut
                    
                    lignes.append(LigneEcriture(
                        compte=frais_compte,
                        debit=frais
                    ))
                    lignes.append(LigneEcriture(
                        compte=compte_source,
                        credit=frais
                    ))
                    
                    libelle += f" (frais: {frais:,.0f})"
                
                ecriture = Ecriture(
                    date=date.today(),
                    libelle=libelle[:255],
                    journal=journal,
                    lignes=lignes
                )
                
                self.moteur.enregistrer_ecriture(ecriture)
            
            return PaiementResultat(
                success=True,
                montant=montant,
                mode="virement_interne",
                reference=reference,
                message=f"Virement interne: {source} → {destination}",
                ecriture=ecriture.to_dict() if ecriture else None
            )
            
        except Exception as e:
            return PaiementResultat(
                success=False,
                montant=montant,
                mode="virement_interne",
                reference=reference,
                message=str(e)
            )
    
    # =========================================================
    # MÉTHODES DE CONVENANCE
    # =========================================================
    
    def transferer_caisse_banque(self, montant: Decimal, reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de la caisse vers la banque"""
        return self.transferer("caisse", "banque", montant, reference, "Approvisionnement banque", frais)
    
    def transferer_banque_caisse(self, montant: Decimal, reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de la banque vers la caisse"""
        return self.transferer("banque", "caisse", montant, reference, "Alimentation caisse", frais)
    
    def transferer_caisse_mobile(self, montant: Decimal, operateur: str = "orange_money", reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de la caisse vers mobile money"""
        return self.transferer("caisse", operateur, montant, reference, f"Chargement {operateur}", frais)
    
    def transferer_mobile_caisse(self, montant: Decimal, operateur: str = "orange_money", reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de mobile money vers la caisse"""
        return self.transferer(operateur, "caisse", montant, reference, f"Déchargement {operateur}", frais)
    
    def transferer_banque_mobile(self, montant: Decimal, operateur: str = "orange_money", reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de la banque vers mobile money"""
        return self.transferer("banque", operateur, montant, reference, f"Chargement {operateur}", frais)
    
    def transferer_mobile_banque(self, montant: Decimal, operateur: str = "orange_money", reference: str = None, frais: Decimal = Decimal(0)) -> PaiementResultat:
        """Transfert de mobile money vers la banque"""
        return self.transferer(operateur, "banque", montant, reference, f"Déchargement {operateur}", frais)
    
    
    