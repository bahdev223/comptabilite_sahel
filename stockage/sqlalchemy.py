"""
Stockage SQLAlchemy (PostgreSQL, MySQL, SQLite)
Version optimisée pour le Mali
"""

from typing import List, Optional, Dict
from datetime import date
from decimal import Decimal
import json
from contextlib import contextmanager

from sqlalchemy import create_engine, Column, String, Integer, Boolean, Date, DateTime, Numeric, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import event
import uuid

from .base import StockageInterface
from ..modeles import Compte, Ecriture, LigneEcriture, Exercice, Tiers, Journal
from ..modeles.journal import JOURNAUX_STANDARDS

# Base pour les modèles SQLAlchemy
Base = declarative_base()


# =========================================================
# ACTIVATION DES CLÉS ÉTRANGÈRES POUR SQLITE
# =========================================================

@event.listens_for(create_engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """Active les clés étrangères pour SQLite (indispensable pour l'intégrité)"""
    if dbapi_connection.__class__.__module__ == 'sqlite3':
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# =========================================================
# MODÈLES SQLALCHEMY OPTIMISÉS
# =========================================================

class CompteDB(Base):
    """Modèle SQLAlchemy pour les comptes"""
    __tablename__ = "comptes"
    
    code = Column(String(10), primary_key=True)
    libelle = Column(String(255), nullable=False)
    nature = Column(String(20), nullable=False)
    sens = Column(String(10), nullable=False)
    parent = Column(String(10), nullable=True)
    niveau = Column(Integer, default=1)
    type = Column(String(20), default="compte")
    est_mouvement = Column(Boolean, default=True)
    categorie = Column(String(20), default="bilan")
    actif = Column(Boolean, default=True)


class ExerciceDB(Base):
    """Modèle SQLAlchemy pour les exercices"""
    __tablename__ = "exercices"
    
    code = Column(String(10), primary_key=True)
    date_debut = Column(Date, nullable=False)
    date_fin = Column(Date, nullable=False)
    cloture = Column(Boolean, default=False)
    date_cloture = Column(Date, nullable=True)


class TiersDB(Base):
    """Modèle SQLAlchemy pour les tiers"""
    __tablename__ = "tiers"
    
    code = Column(String(50), primary_key=True)
    nom = Column(String(255), nullable=False)
    type = Column(String(20), nullable=False)
    compte = Column(String(10), nullable=False)
    adresse = Column(Text, nullable=True)
    telephone = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)
    identifiant_fiscal = Column(String(100), nullable=True)
    actif = Column(Boolean, default=True)


class JournalDB(Base):
    """Modèle SQLAlchemy pour les journaux"""
    __tablename__ = "journaux"
    
    code = Column(String(5), primary_key=True)
    libelle = Column(String(100), nullable=False)
    type_journal = Column(String(20), nullable=False)
    actif = Column(Boolean, default=True)


class EcritureDB(Base):
    """Modèle SQLAlchemy pour les écritures"""
    __tablename__ = "ecritures"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(Date, nullable=False)
    libelle = Column(String(255), nullable=False)
    journal = Column(String(5), nullable=False)
    piece = Column(String(50), nullable=True)
    date_creation = Column(Date, nullable=False)
    
    # Relations avec cascade
    lignes = relationship("LigneEcritureDB", back_populates="ecriture", 
                          cascade="all, delete-orphan")


class LigneEcritureDB(Base):
    """Modèle SQLAlchemy pour les lignes d'écriture"""
    __tablename__ = "lignes_ecriture"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ecriture_id = Column(UUID(as_uuid=True), ForeignKey("ecritures.id", ondelete="CASCADE"), nullable=False)
    compte = Column(String(10), nullable=False)
    # ✅ Utilisation de Numeric au lieu de Float pour éviter les erreurs d'arrondi
    debit = Column(Numeric(15, 0), default=0)   # 0 décimales pour XOF
    credit = Column(Numeric(15, 0), default=0)  # 0 décimales pour XOF
    libelle = Column(String(255), nullable=True)
    
    # Relations
    ecriture = relationship("EcritureDB", back_populates="lignes")


class StockageSQLAlchemy(StockageInterface):
    """
    Stockage avec SQLAlchemy - Version optimisée
    
    Améliorations:
        - Gestion robuste des sessions avec context manager
        - Transaction par lot pour les écritures groupées
        - Conversion précise Decimal <-> Numeric
        - Activation automatique des clés étrangères pour SQLite
        - Initialisation du plan comptable SYSCOHADA si vide
    """
    
    def __init__(self, url_base_donnees: str):
        """
        Initialise le stockage SQLAlchemy
        
        Args:
            url_base_donnees: URL de connexion (ex: sqlite:///compta.db)
        """
        self.engine = create_engine(url_base_donnees, echo=False)
        self.Session = sessionmaker(bind=self.engine)
        self._plan_comptable_charge = None
    
    @contextmanager
    def session_scope(self):
        """Context manager pour la gestion des sessions"""
        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def _to_compte(self, compte_db: CompteDB) -> Compte:
        """Convertit un objet DB en modèle Compte"""
        return Compte(
            code=compte_db.code,
            libelle=compte_db.libelle,
            nature=compte_db.nature,
            sens=compte_db.sens,
            parent=compte_db.parent,
            niveau=compte_db.niveau,
            type=compte_db.type,
            est_mouvement=compte_db.est_mouvement,
            categorie=compte_db.categorie,
            actif=compte_db.actif
        )
    
    def _to_compte_db(self, compte: Compte) -> CompteDB:
        """Convertit un modèle Compte en objet DB"""
        return CompteDB(
            code=compte.code,
            libelle=compte.libelle,
            nature=compte.nature,
            sens=compte.sens,
            parent=compte.parent,
            niveau=compte.niveau,
            type=compte.type,
            est_mouvement=compte.est_mouvement,
            categorie=compte.categorie,
            actif=compte.actif
        )
    
    def _to_ecriture(self, ecriture_db: EcritureDB) -> Ecriture:
        """Convertit un objet DB en modèle Ecriture"""
        lignes = [
            LigneEcriture(
                compte=l.compte,
                debit=Decimal(str(l.debit)),
                credit=Decimal(str(l.credit)),
                libelle=l.libelle
            )
            for l in ecriture_db.lignes
        ]
        
        return Ecriture(
            id=str(ecriture_db.id),
            date=ecriture_db.date,
            libelle=ecriture_db.libelle,
            lignes=lignes,
            journal=ecriture_db.journal,
            piece=ecriture_db.piece,
            date_creation=ecriture_db.date_creation
        )
    
    def _to_exercice(self, exercice_db: ExerciceDB) -> Exercice:
        """Convertit un objet DB en modèle Exercice"""
        return Exercice(
            code=exercice_db.code,
            date_debut=exercice_db.date_debut,
            date_fin=exercice_db.date_fin,
            cloture=exercice_db.cloture,
            date_cloture=exercice_db.date_cloture
        )
    
    def _to_tiers(self, tiers_db: TiersDB) -> Tiers:
        """Convertit un objet DB en modèle Tiers"""
        return Tiers(
            code=tiers_db.code,
            nom=tiers_db.nom,
            type=tiers_db.type,
            compte=tiers_db.compte,
            adresse=tiers_db.adresse,
            telephone=tiers_db.telephone,
            email=tiers_db.email,
            identifiant_fiscal=tiers_db.identifiant_fiscal,
            actif=tiers_db.actif
        )
    
    # =========================================================
    # COMPTES
    # =========================================================
    
    def sauvegarder_compte(self, compte: Compte) -> Compte:
        with self.session_scope() as session:
            compte_db = self._to_compte_db(compte)
            session.merge(compte_db)
        return compte
    
    def obtenir_compte(self, code: str) -> Optional[Compte]:
        with self.session_scope() as session:
            compte_db = session.query(CompteDB).filter_by(code=code).first()
            return self._to_compte(compte_db) if compte_db else None
    
    def obtenir_tous_comptes(self) -> List[Compte]:
        with self.session_scope() as session:
            comptes_db = session.query(CompteDB).all()
            return [self._to_compte(c) for c in comptes_db]
    
    def obtenir_comptes_par_classe(self, classe: str) -> List[Compte]:
        with self.session_scope() as session:
            comptes_db = session.query(CompteDB).filter(
                CompteDB.code.startswith(classe)
            ).all()
            return [self._to_compte(c) for c in comptes_db]
    
    def obtenir_comptes_mouvement(self) -> List[Compte]:
        with self.session_scope() as session:
            comptes_db = session.query(CompteDB).filter_by(est_mouvement=True).all()
            return [self._to_compte(c) for c in comptes_db]
    
    def supprimer_compte(self, code: str) -> bool:
        with self.session_scope() as session:
            compte_db = session.query(CompteDB).filter_by(code=code).first()
            if compte_db:
                session.delete(compte_db)
                return True
        return False
    
    # =========================================================
    # ÉCRITURES - VERSION OPTIMISÉE AVEC TRANSACTIONS GROUPÉES
    # =========================================================
    
    def _preparer_sauvegarde_ecriture(self, session: Session, ecriture: Ecriture):
        """Prépare une écriture dans la session sans commit"""
        ecriture_db = session.query(EcritureDB).filter_by(id=uuid.UUID(ecriture.id)).first()
        
        if ecriture_db:
            # Mise à jour
            ecriture_db.date = ecriture.date
            ecriture_db.libelle = ecriture.libelle
            ecriture_db.journal = ecriture.journal
            ecriture_db.piece = ecriture.piece
            ecriture_db.date_creation = ecriture.date_creation
            
            # Supprimer les anciennes lignes
            for ligne in ecriture_db.lignes:
                session.delete(ligne)
        else:
            # Création
            ecriture_db = EcritureDB(
                id=uuid.UUID(ecriture.id),
                date=ecriture.date,
                libelle=ecriture.libelle,
                journal=ecriture.journal,
                piece=ecriture.piece,
                date_creation=ecriture.date_creation
            )
            session.add(ecriture_db)
        
        # Ajouter les nouvelles lignes
        for ligne in ecriture.lignes:
            ligne_db = LigneEcritureDB(
                ecriture_id=uuid.UUID(ecriture.id),
                compte=ligne.compte,
                debit=ligne.debit,      # ✅ Decimal reste Decimal avec Numeric
                credit=ligne.credit,    # ✅ Decimal reste Decimal avec Numeric
                libelle=ligne.libelle
            )
            session.add(ligne_db)
        
        return ecriture
    
    def sauvegarder_ecriture(self, ecriture: Ecriture) -> Ecriture:
        """Sauvegarde une écriture (avec transaction individuelle)"""
        with self.session_scope() as session:
            self._preparer_sauvegarde_ecriture(session, ecriture)
        return ecriture
    
    def sauvegarder_ecritures(self, ecritures: List[Ecriture]) -> List[Ecriture]:
        """
        ✅ OPTIMISATION: Sauvegarde groupée des écritures
        Un seul commit pour toutes les écritures, beaucoup plus performant
        """
        with self.session_scope() as session:
            for ecriture in ecritures:
                self._preparer_sauvegarde_ecriture(session, ecriture)
        return ecritures
    
    def obtenir_ecriture(self, id_ecriture: str) -> Optional[Ecriture]:
        with self.session_scope() as session:
            ecriture_db = session.query(EcritureDB).filter_by(id=uuid.UUID(id_ecriture)).first()
            return self._to_ecriture(ecriture_db) if ecriture_db else None
    
    def obtenir_toutes_ecritures(self) -> List[Ecriture]:
        with self.session_scope() as session:
            ecritures_db = session.query(EcritureDB).all()
            return [self._to_ecriture(e) for e in ecritures_db]
    
    def obtenir_ecritures_par_periode(self, date_debut: date, date_fin: date) -> List[Ecriture]:
        with self.session_scope() as session:
            ecritures_db = session.query(EcritureDB).filter(
                EcritureDB.date >= date_debut,
                EcritureDB.date <= date_fin
            ).all()
            return [self._to_ecriture(e) for e in ecritures_db]
    
    def obtenir_ecritures_par_compte(self, code_compte: str) -> List[Ecriture]:
        with self.session_scope() as session:
            lignes = session.query(LigneEcritureDB.ecriture_id).filter_by(compte=code_compte).all()
            ids = [l[0] for l in lignes]
            ecritures_db = session.query(EcritureDB).filter(EcritureDB.id.in_(ids)).all()
            return [self._to_ecriture(e) for e in ecritures_db]
    
    def obtenir_ecritures_par_journal(self, code_journal: str) -> List[Ecriture]:
        with self.session_scope() as session:
            ecritures_db = session.query(EcritureDB).filter_by(journal=code_journal).all()
            return [self._to_ecriture(e) for e in ecritures_db]
    
    def supprimer_ecriture(self, id_ecriture: str) -> bool:
        with self.session_scope() as session:
            ecriture_db = session.query(EcritureDB).filter_by(id=uuid.UUID(id_ecriture)).first()
            if ecriture_db:
                session.delete(ecriture_db)
                return True
        return False
    
    # =========================================================
    # EXERCICES
    # =========================================================
    
    def sauvegarder_exercice(self, exercice: Exercice) -> Exercice:
        with self.session_scope() as session:
            exercice_db = ExerciceDB(
                code=exercice.code,
                date_debut=exercice.date_debut,
                date_fin=exercice.date_fin,
                cloture=exercice.cloture,
                date_cloture=exercice.date_cloture
            )
            session.merge(exercice_db)
        return exercice
    
    def obtenir_exercice(self, code: str) -> Optional[Exercice]:
        with self.session_scope() as session:
            exercice_db = session.query(ExerciceDB).filter_by(code=code).first()
            return self._to_exercice(exercice_db) if exercice_db else None
    
    def obtenir_exercice_courant(self) -> Optional[Exercice]:
        with self.session_scope() as session:
            exercice_db = session.query(ExerciceDB).filter_by(cloture=False).first()
            return self._to_exercice(exercice_db) if exercice_db else None
    
    def obtenir_tous_exercices(self) -> List[Exercice]:
        with self.session_scope() as session:
            exercices_db = session.query(ExerciceDB).all()
            return [self._to_exercice(e) for e in exercices_db]
    
    def cloturer_exercice(self, code: str) -> Exercice:
        with self.session_scope() as session:
            exercice_db = session.query(ExerciceDB).filter_by(code=code).first()
            if exercice_db:
                exercice_db.cloture = True
                exercice_db.date_cloture = date.today()
            return self._to_exercice(exercice_db) if exercice_db else None
    
    # =========================================================
    # TIERS
    # =========================================================
    
    def sauvegarder_tiers(self, tiers: Tiers) -> Tiers:
        with self.session_scope() as session:
            tiers_db = TiersDB(
                code=tiers.code,
                nom=tiers.nom,
                type=tiers.type,
                compte=tiers.compte,
                adresse=tiers.adresse,
                telephone=tiers.telephone,
                email=tiers.email,
                identifiant_fiscal=tiers.identifiant_fiscal,
                actif=tiers.actif
            )
            session.merge(tiers_db)
        return tiers
    
    def obtenir_tiers(self, code: str) -> Optional[Tiers]:
        with self.session_scope() as session:
            tiers_db = session.query(TiersDB).filter_by(code=code).first()
            return self._to_tiers(tiers_db) if tiers_db else None
    
    def obtenir_tiers_par_type(self, type_tiers: str) -> List[Tiers]:
        with self.session_scope() as session:
            tiers_db = session.query(TiersDB).filter_by(type=type_tiers).all()
            return [self._to_tiers(t) for t in tiers_db]
    
    def obtenir_tous_tiers(self) -> List[Tiers]:
        with self.session_scope() as session:
            tiers_db = session.query(TiersDB).all()
            return [self._to_tiers(t) for t in tiers_db]
    
    def supprimer_tiers(self, code: str) -> bool:
        with self.session_scope() as session:
            tiers_db = session.query(TiersDB).filter_by(code=code).first()
            if tiers_db:
                session.delete(tiers_db)
                return True
        return False
    
    # =========================================================
    # JOURNAUX
    # =========================================================
    
    def sauvegarder_journal(self, journal: Journal) -> Journal:
        with self.session_scope() as session:
            journal_db = JournalDB(
                code=journal.code,
                libelle=journal.libelle,
                type_journal=journal.type_journal,
                actif=journal.actif
            )
            session.merge(journal_db)
        return journal
    
    def obtenir_journal(self, code: str) -> Optional[Journal]:
        with self.session_scope() as session:
            journal_db = session.query(JournalDB).filter_by(code=code).first()
            if journal_db:
                return Journal(
                    code=journal_db.code,
                    libelle=journal_db.libelle,
                    type_journal=journal_db.type_journal,
                    actif=journal_db.actif
                )
        return None
    
    def obtenir_tous_journaux(self) -> List[Journal]:
        with self.session_scope() as session:
            journaux_db = session.query(JournalDB).all()
            return [
                Journal(
                    code=j.code,
                    libelle=j.libelle,
                    type_journal=j.type_journal,
                    actif=j.actif
                )
                for j in journaux_db
            ]
    
    # =========================================================
    # UTILITAIRES
    # =========================================================
    
    def initialiser(self, chargeur_plan_comptable=None) -> bool:
        """
        Initialise la base de données
        
        Args:
            chargeur_plan_comptable: Chargeur du plan comptable SYSCOHADA
                                    (pour importer les comptes si la table est vide)
        """
        Base.metadata.create_all(self.engine)
        
        with self.session_scope() as session:
            # ✅ Initialiser les journaux standards
            for journal in JOURNAUX_STANDARDS:
                if not session.query(JournalDB).filter_by(code=journal.code).first():
                    journal_db = JournalDB(
                        code=journal.code,
                        libelle=journal.libelle,
                        type_journal=journal.type_journal,
                        actif=journal.actif
                    )
                    session.add(journal_db)
            
            # ✅ Initialiser le plan comptable SYSCOHADA si la table est vide
            if chargeur_plan_comptable and session.query(CompteDB).count() == 0:
                print("📊 Importation du plan comptable SYSCOHADA...")
                for compte in chargeur_plan_comptable.comptes.values():
                    compte_db = CompteDB(
                        code=compte.code,
                        libelle=compte.libelle,
                        nature=compte.nature,
                        sens=compte.sens,
                        parent=compte.parent,
                        niveau=compte.niveau,
                        type=compte.type,
                        est_mouvement=compte.est_mouvement,
                        categorie=compte.categorie,
                        actif=compte.actif
                    )
                    session.merge(compte_db)
                print(f"✅ {len(chargeur_plan_comptable.comptes)} comptes importés")
        
        return True
    
    def vider(self) -> bool:
        """Vide toutes les tables"""
        Base.metadata.drop_all(self.engine)
        Base.metadata.create_all(self.engine)
        return True
    
    def sauvegarder(self, fichier: str) -> bool:
        """Exporte les données vers un fichier JSON"""
        try:
            data = {
                "comptes": [
                    {
                        "code": c.code,
                        "libelle": c.libelle,
                        "nature": c.nature,
                        "sens": c.sens,
                        "parent": c.parent,
                        "niveau": c.niveau,
                        "type": c.type,
                        "est_mouvement": c.est_mouvement,
                        "categorie": c.categorie,
                        "actif": c.actif
                    }
                    for c in self.obtenir_tous_comptes()
                ],
                "ecritures": [
                    {
                        "id": e.id,
                        "date": e.date.isoformat(),
                        "libelle": e.libelle,
                        "journal": e.journal,
                        "piece": e.piece,
                        "lignes": [
                            {
                                "compte": l.compte,
                                "debit": str(l.debit),
                                "credit": str(l.credit),
                                "libelle": l.libelle
                            }
                            for l in e.lignes
                        ],
                        "date_creation": e.date_creation.isoformat()
                    }
                    for e in self.obtenir_toutes_ecritures()
                ],
                "exercices": [
                    {
                        "code": e.code,
                        "date_debut": e.date_debut.isoformat(),
                        "date_fin": e.date_fin.isoformat(),
                        "cloture": e.cloture,
                        "date_cloture": e.date_cloture.isoformat() if e.date_cloture else None
                    }
                    for e in self.obtenir_tous_exercices()
                ],
                "tiers": [
                    {
                        "code": t.code,
                        "nom": t.nom,
                        "type": t.type,
                        "compte": t.compte,
                        "adresse": t.adresse,
                        "telephone": t.telephone,
                        "email": t.email,
                        "identifiant_fiscal": t.identifiant_fiscal,
                        "actif": t.actif
                    }
                    for t in self.obtenir_tous_tiers()
                ]
            }
            
            with open(fichier, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
            return False
    
    def charger(self, fichier: str) -> bool:
        """Importe les données depuis un fichier JSON"""
        try:
            with open(fichier, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Vider les données actuelles
            self.vider()
            
            with self.session_scope() as session:
                # Charger les comptes
                for c in data.get("comptes", []):
                    compte = CompteDB(
                        code=c["code"],
                        libelle=c["libelle"],
                        nature=c["nature"],
                        sens=c["sens"],
                        parent=c.get("parent"),
                        niveau=c.get("niveau", 1),
                        type=c.get("type", "compte"),
                        est_mouvement=c.get("est_mouvement", True),
                        categorie=c.get("categorie", "bilan"),
                        actif=c.get("actif", True)
                    )
                    session.merge(compte)
                
                # Charger les exercices
                for e in data.get("exercices", []):
                    exercice = ExerciceDB(
                        code=e["code"],
                        date_debut=date.fromisoformat(e["date_debut"]),
                        date_fin=date.fromisoformat(e["date_fin"]),
                        cloture=e.get("cloture", False),
                        date_cloture=date.fromisoformat(e["date_cloture"]) if e.get("date_cloture") else None
                    )
                    session.merge(exercice)
                
                # Charger les tiers
                for t in data.get("tiers", []):
                    tiers = TiersDB(
                        code=t["code"],
                        nom=t["nom"],
                        type=t["type"],
                        compte=t["compte"],
                        adresse=t.get("adresse"),
                        telephone=t.get("telephone"),
                        email=t.get("email"),
                        identifiant_fiscal=t.get("identifiant_fiscal"),
                        actif=t.get("actif", True)
                    )
                    session.merge(tiers)
                
                # Charger les écritures
                for e in data.get("ecritures", []):
                    ecriture = EcritureDB(
                        id=uuid.UUID(e["id"]),
                        date=date.fromisoformat(e["date"]),
                        libelle=e["libelle"],
                        journal=e.get("journal", "OD"),
                        piece=e.get("piece"),
                        date_creation=date.fromisoformat(e["date_creation"])
                    )
                    session.add(ecriture)
                    session.flush()
                    
                    for l in e["lignes"]:
                        ligne = LigneEcritureDB(
                            ecriture_id=ecriture.id,
                            compte=l["compte"],
                            debit=Decimal(l["debit"]),
                            credit=Decimal(l["credit"]),
                            libelle=l.get("libelle")
                        )
                        session.add(ligne)
            
            return True
        except Exception as e:
            print(f"Erreur lors du chargement: {e}")
            return False
    
    def get_statistiques(self) -> Dict:
        """Retourne des statistiques sur le stockage"""
        with self.session_scope() as session:
            return {
                "type": "sqlalchemy",
                "nombre_comptes": session.query(CompteDB).count(),
                "nombre_ecritures": session.query(EcritureDB).count(),
                "nombre_exercices": session.query(ExerciceDB).count(),
                "nombre_tiers": session.query(TiersDB).count(),
                "nombre_journaux": session.query(JournalDB).count()
            }
            
            