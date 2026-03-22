"""
Export vers SQL (fichier .sql ou connexion directe)
"""

import json
from datetime import date
from decimal import Decimal
from typing import Optional, Union, List
from pathlib import Path

from ..noyau import MoteurComptable
from ..modeles import Exercice


class ExportSQL:
    """
    Exporte les données vers SQL
    
    Génère:
        - Fichier .sql avec les instructions INSERT
        - Peut aussi exporter directement vers une base de données
    """
    
    def __init__(self, moteur: MoteurComptable):
        """
        Initialise l'exporteur SQL
        
        Args:
            moteur: Instance du moteur comptable
        """
        self.moteur = moteur
    
    def exporter_fichier_sql(self, fichier: str, 
                             date_debut: Optional[date] = None,
                             date_fin: Optional[date] = None,
                             nom_base: str = "comptabilite",
                             engine: str = "postgresql") -> bool:
        """
        Exporte les données vers un fichier .sql
        
        Args:
            fichier: Chemin du fichier de sortie (.sql)
            date_debut: Date de début (optionnel)
            date_fin: Date de fin (optionnel)
            nom_base: Nom de la base de données
            engine: Moteur SQL (postgresql, mysql, sqlite)
            
        Returns:
            True si l'export a réussi
        """
        if not fichier.endswith('.sql'):
            fichier += '.sql'
        
        try:
            with open(fichier, 'w', encoding='utf-8') as f:
                # En-tête du fichier
                f.write(f"-- Export comptabilité SYSCOHADA\n")
                f.write(f"-- Généré le {date.today().strftime('%d/%m/%Y')}\n")
                f.write(f"-- Base: {nom_base}\n")
                f.write(f"-- Moteur: {engine}\n\n")
                
                # Création des tables
                f.write(self._generer_create_tables(engine))
                f.write("\n")
                
                # Insertion des comptes
                f.write(self._generer_insert_comptes(engine))
                f.write("\n")
                
                # Insertion des exercices
                f.write(self._generer_insert_exercices(engine))
                f.write("\n")
                
                # Insertion des écritures
                f.write(self._generer_insert_ecritures(engine, date_debut, date_fin))
                f.write("\n")
                
                # Insertion des tiers
                f.write(self._generer_insert_tiers(engine))
                f.write("\n")
                
                # Création des index
                f.write(self._generer_index(engine))
                f.write("\n")
                
                # Commande de commit
                f.write("COMMIT;\n")
            
            print(f"✅ Export SQL réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export SQL: {e}")
            return False
    
    def _generer_create_tables(self, engine: str) -> str:
        """Génère les instructions CREATE TABLE"""
        
        if engine == "postgresql":
            return """
-- Table des comptes
CREATE TABLE IF NOT EXISTS comptes (
    code VARCHAR(10) PRIMARY KEY,
    libelle VARCHAR(255) NOT NULL,
    nature VARCHAR(20) NOT NULL,
    sens VARCHAR(10) NOT NULL,
    parent VARCHAR(10),
    niveau INTEGER DEFAULT 1,
    type VARCHAR(20) DEFAULT 'compte',
    est_mouvement BOOLEAN DEFAULT TRUE,
    categorie VARCHAR(20) DEFAULT 'bilan',
    actif BOOLEAN DEFAULT TRUE
);

-- Table des exercices
CREATE TABLE IF NOT EXISTS exercices (
    code VARCHAR(10) PRIMARY KEY,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    cloture BOOLEAN DEFAULT FALSE,
    date_cloture DATE
);

-- Table des tiers
CREATE TABLE IF NOT EXISTS tiers (
    code VARCHAR(50) PRIMARY KEY,
    nom VARCHAR(255) NOT NULL,
    type VARCHAR(20) NOT NULL,
    compte VARCHAR(10) NOT NULL,
    adresse TEXT,
    telephone VARCHAR(50),
    email VARCHAR(100),
    identifiant_fiscal VARCHAR(100),
    actif BOOLEAN DEFAULT TRUE
);

-- Table des écritures
CREATE TABLE IF NOT EXISTS ecritures (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date_ecriture DATE NOT NULL,
    libelle VARCHAR(255) NOT NULL,
    journal VARCHAR(5) NOT NULL,
    piece VARCHAR(50),
    date_creation DATE NOT NULL
);

-- Table des lignes d'écriture
CREATE TABLE IF NOT EXISTS lignes_ecriture (
    id SERIAL PRIMARY KEY,
    ecriture_id UUID NOT NULL REFERENCES ecritures(id) ON DELETE CASCADE,
    compte VARCHAR(10) NOT NULL REFERENCES comptes(code),
    debit NUMERIC(15,0) DEFAULT 0,
    credit NUMERIC(15,0) DEFAULT 0,
    libelle VARCHAR(255)
);
"""
        elif engine == "mysql":
            return """
-- Table des comptes
CREATE TABLE IF NOT EXISTS comptes (
    code VARCHAR(10) PRIMARY KEY,
    libelle VARCHAR(255) NOT NULL,
    nature VARCHAR(20) NOT NULL,
    sens VARCHAR(10) NOT NULL,
    parent VARCHAR(10),
    niveau INT DEFAULT 1,
    type VARCHAR(20) DEFAULT 'compte',
    est_mouvement BOOLEAN DEFAULT TRUE,
    categorie VARCHAR(20) DEFAULT 'bilan',
    actif BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table des exercices
CREATE TABLE IF NOT EXISTS exercices (
    code VARCHAR(10) PRIMARY KEY,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    cloture BOOLEAN DEFAULT FALSE,
    date_cloture DATE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table des tiers
CREATE TABLE IF NOT EXISTS tiers (
    code VARCHAR(50) PRIMARY KEY,
    nom VARCHAR(255) NOT NULL,
    type VARCHAR(20) NOT NULL,
    compte VARCHAR(10) NOT NULL,
    adresse TEXT,
    telephone VARCHAR(50),
    email VARCHAR(100),
    identifiant_fiscal VARCHAR(100),
    actif BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table des écritures
CREATE TABLE IF NOT EXISTS ecritures (
    id CHAR(36) PRIMARY KEY,
    date_ecriture DATE NOT NULL,
    libelle VARCHAR(255) NOT NULL,
    journal VARCHAR(5) NOT NULL,
    piece VARCHAR(50),
    date_creation DATE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table des lignes d'écriture
CREATE TABLE IF NOT EXISTS lignes_ecriture (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ecriture_id CHAR(36) NOT NULL,
    compte VARCHAR(10) NOT NULL,
    debit DECIMAL(15,0) DEFAULT 0,
    credit DECIMAL(15,0) DEFAULT 0,
    libelle VARCHAR(255),
    FOREIGN KEY (ecriture_id) REFERENCES ecritures(id) ON DELETE CASCADE,
    FOREIGN KEY (compte) REFERENCES comptes(code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""
        else:  # sqlite
            return """
-- Table des comptes
CREATE TABLE IF NOT EXISTS comptes (
    code VARCHAR(10) PRIMARY KEY,
    libelle VARCHAR(255) NOT NULL,
    nature VARCHAR(20) NOT NULL,
    sens VARCHAR(10) NOT NULL,
    parent VARCHAR(10),
    niveau INTEGER DEFAULT 1,
    type VARCHAR(20) DEFAULT 'compte',
    est_mouvement INTEGER DEFAULT 1,
    categorie VARCHAR(20) DEFAULT 'bilan',
    actif INTEGER DEFAULT 1
);

-- Table des exercices
CREATE TABLE IF NOT EXISTS exercices (
    code VARCHAR(10) PRIMARY KEY,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    cloture INTEGER DEFAULT 0,
    date_cloture DATE
);

-- Table des tiers
CREATE TABLE IF NOT EXISTS tiers (
    code VARCHAR(50) PRIMARY KEY,
    nom VARCHAR(255) NOT NULL,
    type VARCHAR(20) NOT NULL,
    compte VARCHAR(10) NOT NULL,
    adresse TEXT,
    telephone VARCHAR(50),
    email VARCHAR(100),
    identifiant_fiscal VARCHAR(100),
    actif INTEGER DEFAULT 1
);

-- Table des écritures
CREATE TABLE IF NOT EXISTS ecritures (
    id VARCHAR(36) PRIMARY KEY,
    date_ecriture DATE NOT NULL,
    libelle VARCHAR(255) NOT NULL,
    journal VARCHAR(5) NOT NULL,
    piece VARCHAR(50),
    date_creation DATE NOT NULL
);

-- Table des lignes d'écriture
CREATE TABLE IF NOT EXISTS lignes_ecriture (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ecriture_id VARCHAR(36) NOT NULL,
    compte VARCHAR(10) NOT NULL,
    debit NUMERIC(15,0) DEFAULT 0,
    credit NUMERIC(15,0) DEFAULT 0,
    libelle VARCHAR(255),
    FOREIGN KEY (ecriture_id) REFERENCES ecritures(id) ON DELETE CASCADE
);
"""
    
    def _generer_insert_comptes(self, engine: str) -> str:
        """Génère les INSERT pour les comptes"""
        
        sql = "-- Insertion des comptes\n"
        
        for compte in self.moteur.comptes_index.values():
            parent = f"'{compte.parent}'" if compte.parent else "NULL"
            est_mouvement = "TRUE" if compte.est_mouvement else "FALSE"
            actif = "TRUE" if compte.actif else "FALSE"
            
            if engine == "sqlite":
                est_mouvement = "1" if compte.est_mouvement else "0"
                actif = "1" if compte.actif else "0"
            
            sql += f"""
INSERT INTO comptes (code, libelle, nature, sens, parent, niveau, type, est_mouvement, categorie, actif)
VALUES ('{compte.code}', '{self._echapper(compte.libelle)}', '{compte.nature}', '{compte.sens}', {parent}, {compte.niveau}, '{compte.type}', {est_mouvement}, '{compte.categorie}', {actif})
ON CONFLICT (code) DO UPDATE SET
    libelle = EXCLUDED.libelle,
    nature = EXCLUDED.nature,
    sens = EXCLUDED.sens,
    parent = EXCLUDED.parent,
    niveau = EXCLUDED.niveau,
    type = EXCLUDED.type,
    est_mouvement = EXCLUDED.est_mouvement,
    categorie = EXCLUDED.categorie,
    actif = EXCLUDED.actif;
"""
        
        return sql
    
    def _generer_insert_exercices(self, engine: str) -> str:
        """Génère les INSERT pour les exercices"""
        
        sql = "-- Insertion des exercices\n"
        
        # Récupérer les exercices du chargeur
        exercices = self.moteur.chargeur.obtenir_tous_exercices()
        
        for ex in exercices:
            cloture = "TRUE" if ex.cloture else "FALSE"
            date_cloture = f"'{ex.date_cloture}'" if ex.date_cloture else "NULL"
            
            if engine == "sqlite":
                cloture = "1" if ex.cloture else "0"
            
            sql += f"""
INSERT INTO exercices (code, date_debut, date_fin, cloture, date_cloture)
VALUES ('{ex.code}', '{ex.date_debut}', '{ex.date_fin}', {cloture}, {date_cloture})
ON CONFLICT (code) DO UPDATE SET
    date_debut = EXCLUDED.date_debut,
    date_fin = EXCLUDED.date_fin,
    cloture = EXCLUDED.cloture,
    date_cloture = EXCLUDED.date_cloture;
"""
        
        # Ajouter l'exercice courant s'il n'est pas dans la liste
        if self.moteur.exercice.code not in [ex.code for ex in exercices]:
            cloture = "TRUE" if self.moteur.exercice.cloture else "FALSE"
            date_cloture = f"'{self.moteur.exercice.date_cloture}'" if self.moteur.exercice.date_cloture else "NULL"
            
            if engine == "sqlite":
                cloture = "1" if self.moteur.exercice.cloture else "0"
            
            sql += f"""
INSERT INTO exercices (code, date_debut, date_fin, cloture, date_cloture)
VALUES ('{self.moteur.exercice.code}', '{self.moteur.exercice.date_debut}', '{self.moteur.exercice.date_fin}', {cloture}, {date_cloture})
ON CONFLICT (code) DO NOTHING;
"""
        
        return sql
    
    def _generer_insert_ecritures(self, engine: str, 
                                   date_debut: Optional[date] = None,
                                   date_fin: Optional[date] = None) -> str:
        """Génère les INSERT pour les écritures"""
        
        sql = "-- Insertion des écritures\n"
        
        ecritures = self.moteur.ecritures
        
        if date_debut or date_fin:
            ecritures = [
                e for e in ecritures
                if (not date_debut or e.date >= date_debut) and
                   (not date_fin or e.date <= date_fin)
            ]
        
        for ecriture in ecritures:
            # Insertion de l'écriture
            if engine == "mysql":
                sql += f"""
INSERT INTO ecritures (id, date_ecriture, libelle, journal, piece, date_creation)
VALUES ('{ecriture.id}', '{ecriture.date}', '{self._echapper(ecriture.libelle)}', '{ecriture.journal}', {f"'{ecriture.piece}'" if ecriture.piece else "NULL"}, '{ecriture.date_creation}')
ON DUPLICATE KEY UPDATE
    date_ecriture = VALUES(date_ecriture),
    libelle = VALUES(libelle),
    journal = VALUES(journal),
    piece = VALUES(piece),
    date_creation = VALUES(date_creation);
"""
            else:
                sql += f"""
INSERT INTO ecritures (id, date_ecriture, libelle, journal, piece, date_creation)
VALUES ('{ecriture.id}', '{ecriture.date}', '{self._echapper(ecriture.libelle)}', '{ecriture.journal}', {f"'{ecriture.piece}'" if ecriture.piece else "NULL"}, '{ecriture.date_creation}')
ON CONFLICT (id) DO UPDATE SET
    date_ecriture = EXCLUDED.date_ecriture,
    libelle = EXCLUDED.libelle,
    journal = EXCLUDED.journal,
    piece = EXCLUDED.piece,
    date_creation = EXCLUDED.date_creation;
"""
            
            # Insertion des lignes
            for ligne in ecriture.lignes:
                sql += f"""
INSERT INTO lignes_ecriture (ecriture_id, compte, debit, credit, libelle)
VALUES ('{ecriture.id}', '{ligne.compte}', {ligne.debit}, {ligne.credit}, {f"'{self._echapper(ligne.libelle)}'" if ligne.libelle else "NULL"});
"""
        
        return sql
    
    def _generer_insert_tiers(self, engine: str) -> str:
        """Génère les INSERT pour les tiers"""
        
        sql = "-- Insertion des tiers\n"
        
        # Récupérer les tiers du chargeur s'ils existent
        if hasattr(self.moteur.chargeur, 'tiers'):
            for tiers in self.moteur.chargeur.tiers.values():
                actif = "TRUE" if tiers.actif else "FALSE"
                
                if engine == "sqlite":
                    actif = "1" if tiers.actif else "0"
                
                sql += f"""
INSERT INTO tiers (code, nom, type, compte, adresse, telephone, email, identifiant_fiscal, actif)
VALUES ('{tiers.code}', '{self._echapper(tiers.nom)}', '{tiers.type}', '{tiers.compte}', {f"'{self._echapper(tiers.adresse)}'" if tiers.adresse else "NULL"}, {f"'{tiers.telephone}'" if tiers.telephone else "NULL"}, {f"'{tiers.email}'" if tiers.email else "NULL"}, {f"'{tiers.identifiant_fiscal}'" if tiers.identifiant_fiscal else "NULL"}, {actif})
ON CONFLICT (code) DO UPDATE SET
    nom = EXCLUDED.nom,
    type = EXCLUDED.type,
    compte = EXCLUDED.compte,
    adresse = EXCLUDED.adresse,
    telephone = EXCLUDED.telephone,
    email = EXCLUDED.email,
    identifiant_fiscal = EXCLUDED.identifiant_fiscal,
    actif = EXCLUDED.actif;
"""
        
        return sql
    
    def _generer_index(self, engine: str) -> str:
        """Génère les index pour optimiser les requêtes"""
        
        if engine == "sqlite":
            return """
-- Création des index
CREATE INDEX IF NOT EXISTS idx_lignes_ecriture_ecriture_id ON lignes_ecriture(ecriture_id);
CREATE INDEX IF NOT EXISTS idx_lignes_ecriture_compte ON lignes_ecriture(compte);
CREATE INDEX IF NOT EXISTS idx_ecritures_date ON ecritures(date_ecriture);
CREATE INDEX IF NOT EXISTS idx_ecritures_journal ON ecritures(journal);
"""
        else:
            return """
-- Création des index
CREATE INDEX IF NOT EXISTS idx_lignes_ecriture_ecriture_id ON lignes_ecriture(ecriture_id);
CREATE INDEX IF NOT EXISTS idx_lignes_ecriture_compte ON lignes_ecriture(compte);
CREATE INDEX IF NOT EXISTS idx_ecritures_date ON ecritures(date_ecriture);
CREATE INDEX IF NOT EXISTS idx_ecritures_journal ON ecritures(journal);
CREATE INDEX IF NOT EXISTS idx_tiers_compte ON tiers(compte);
CREATE INDEX IF NOT EXISTS idx_tiers_type ON tiers(type);
"""
    
    def _echapper(self, texte: str) -> str:
        """Échappe les caractères spéciaux pour SQL"""
        if not texte:
            return ""
        return texte.replace("'", "''").replace("\\", "\\\\")
    
    def exporter_connexion_directe(self, connexion, 
                                    date_debut: Optional[date] = None,
                                    date_fin: Optional[date] = None) -> bool:
        """
        Exporte directement vers une base de données via une connexion SQLAlchemy
        
        Args:
            connexion: Connexion SQLAlchemy (engine ou session)
            date_debut: Date de début
            date_fin: Date de fin
            
        Returns:
            True si l'export a réussi
        """
        try:
            from sqlalchemy import text
            
            # Créer les tables si elles n'existent pas
            engine_type = str(connexion.url).split("://")[0] if hasattr(connexion, 'url') else "postgresql"
            create_sql = self._generer_create_tables(engine_type)
            
            for stmt in create_sql.split(';'):
                if stmt.strip():
                    connexion.execute(text(stmt))
            
            # Insérer les comptes
            for compte in self.moteur.comptes_index.values():
                sql = """
                INSERT INTO comptes (code, libelle, nature, sens, parent, niveau, type, est_mouvement, categorie, actif)
                VALUES (:code, :libelle, :nature, :sens, :parent, :niveau, :type, :est_mouvement, :categorie, :actif)
                ON CONFLICT (code) DO UPDATE SET
                    libelle = EXCLUDED.libelle,
                    nature = EXCLUDED.nature,
                    sens = EXCLUDED.sens,
                    parent = EXCLUDED.parent,
                    niveau = EXCLUDED.niveau,
                    type = EXCLUDED.type,
                    est_mouvement = EXCLUDED.est_mouvement,
                    categorie = EXCLUDED.categorie,
                    actif = EXCLUDED.actif
                """
                connexion.execute(text(sql), {
                    "code": compte.code,
                    "libelle": compte.libelle,
                    "nature": compte.nature,
                    "sens": compte.sens,
                    "parent": compte.parent,
                    "niveau": compte.niveau,
                    "type": compte.type,
                    "est_mouvement": compte.est_mouvement,
                    "categorie": compte.categorie,
                    "actif": compte.actif
                })
            
            # Insérer les écritures
            ecritures = self.moteur.ecritures
            if date_debut or date_fin:
                ecritures = [
                    e for e in ecritures
                    if (not date_debut or e.date >= date_debut) and
                       (not date_fin or e.date <= date_fin)
                ]
            
            for ecriture in ecritures:
                # Insérer l'écriture
                sql_ecriture = """
                INSERT INTO ecritures (id, date_ecriture, libelle, journal, piece, date_creation)
                VALUES (:id, :date_ecriture, :libelle, :journal, :piece, :date_creation)
                ON CONFLICT (id) DO UPDATE SET
                    date_ecriture = EXCLUDED.date_ecriture,
                    libelle = EXCLUDED.libelle,
                    journal = EXCLUDED.journal,
                    piece = EXCLUDED.piece,
                    date_creation = EXCLUDED.date_creation
                """
                connexion.execute(text(sql_ecriture), {
                    "id": ecriture.id,
                    "date_ecriture": ecriture.date,
                    "libelle": ecriture.libelle,
                    "journal": ecriture.journal,
                    "piece": ecriture.piece,
                    "date_creation": ecriture.date_creation
                })
                
                # Insérer les lignes
                for ligne in ecriture.lignes:
                    sql_ligne = """
                    INSERT INTO lignes_ecriture (ecriture_id, compte, debit, credit, libelle)
                    VALUES (:ecriture_id, :compte, :debit, :credit, :libelle)
                    """
                    connexion.execute(text(sql_ligne), {
                        "ecriture_id": ecriture.id,
                        "compte": ligne.compte,
                        "debit": float(ligne.debit),
                        "credit": float(ligne.credit),
                        "libelle": ligne.libelle
                    })
            
            connexion.commit()
            print(f"✅ Export SQL direct réussi")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors de l'export SQL direct: {e}")
            return False
        
        