Parfait ! On passe à la **documentation** pour que ton package soit prêt à être utilisé et partagé.

---

## 📁 FICHIER : `README.md` (DOCUMENTATION COMPLÈTE)

```markdown
# 📊 Comptabilité Sahel

**Moteur comptable SYSCOHADA pour applications Mali et zone UEMOA**

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style](https://img.shields.io/badge/code%20style-black-black)](https://github.com/psf/black)

Un package Python complet pour gérer la comptabilité selon le système **SYSCOHADA (OHADA)**, conçu pour les entreprises et développeurs au Mali et dans la zone UEMOA.

---

## 📋 Table des matières

- [Fonctionnalités](#-fonctionnalités)
- [Installation](#-installation)
- [Structure du package](#-structure-du-package)
- [Démarrage rapide](#-démarrage-rapide)
- [Guide d'utilisation](#-guide-dutilisation)
  - [Charger le plan comptable](#charger-le-plan-comptable)
  - [Enregistrer une écriture](#enregistrer-une-écriture)
  - [Calculer un solde](#calculer-un-solde)
  - [Générer la balance](#générer-la-balance)
  - [Générer le grand livre](#générer-le-grand-livre)
  - [États financiers](#états-financiers)
- [Services métier](#-services-métier)
  - [Saisie d'une vente](#saisie-dune-vente)
  - [Saisie d'un achat](#saisie-dun-achat)
  - [Paiement client/fournisseur](#paiement-clientfournisseur)
  - [Clôture d'exercice](#clôture-dexercice)
- [Export](#-export)
  - [Export Banana (.ac2)](#export-banana-ac2)
  - [Export Excel](#export-excel)
  - [Export PDF](#export-pdf)
  - [Export SQL](#export-sql)
- [Stockage](#-stockage)
- [Tests](#-tests)
- [Licence](#-licence)

---

## 🎯 Fonctionnalités

| Fonctionnalité | Description |
|----------------|-------------|
| ✅ **Plan comptable SYSCOHADA complet** | 1 402 comptes (classes 1 à 9) avec hiérarchie |
| ✅ **Gestion des écritures** | Enregistrement avec validation d'équilibre |
| ✅ **Calcul des soldes** | Comptes individuels et agrégés (récursif) |
| ✅ **États financiers** | Bilan, Compte de résultat, Balance générale |
| ✅ **Grand livre et journal** | Suivi détaillé des mouvements |
| ✅ **Gestion des exercices** | Clôture, report à nouveau |
| ✅ **Services métier** | Saisie vente, achat, paiement, salaire |
| ✅ **Export multi-formats** | Banana (.ac2), Excel, PDF, JSON, SQL |
| ✅ **Stockage** | Mémoire (tests), SQLAlchemy (PostgreSQL, MySQL, SQLite) |
| ✅ **Tests unitaires** | 19+ tests avec vrai plan comptable |

---

## 📦 Installation

```bash
# Installation de base
pip install comptabilite-sahel

# Avec support Excel
pip install comptabilite-sahel[excel]

# Avec support PDF
pip install comptabilite-sahel[pdf]

# Avec support SQL
pip install comptabilite-sahel[sql]

# Installation complète
pip install comptabilite-sahel[full]

# Installation en mode développement
git clone https://github.com/sahel-solutions/comptabilite-sahel.git
cd comptabilite-sahel
pip install -e .
```

---

## 📁 Structure du package

```
comptabilite_sahel/
├── noyau/              # Moteur comptable (enregistrement, soldes)
├── modeles/            # Modèles de données (Compte, Ecriture, Exercice)
├── syscohada/          # Plan comptable SYSCOHADA (JSON + chargeur)
├── services/           # Services métier (saisie, validation, clôture)
├── etats/              # États financiers (bilan, CR, balance)
├── stockage/           # Stockage (mémoire, SQLAlchemy)
├── export/             # Export (Banana, Excel, PDF, JSON, SQL)
├── utils/              # Utilitaires (decimal, date, validation)
└── tests/              # Tests unitaires
```

---

## 🚀 Démarrage rapide

```python
from datetime import date
from decimal import Decimal

from comptabilite_sahel import (
    ChargeurPlanComptable,
    MoteurComptable,
    Exercice,
    Tiers,
    ServiceSaisie
)

# 1. Charger le plan comptable SYSCOHADA
chargeur = ChargeurPlanComptable()
plan = chargeur.charger()  # ✅ 1402 comptes chargés

# 2. Créer un exercice
exercice = Exercice(
    code="2026",
    date_debut=date(2026, 1, 1),
    date_fin=date(2026, 12, 31)
)

# 3. Initialiser le moteur comptable
moteur = MoteurComptable(chargeur, exercice)

# 4. Créer un client
client = Tiers(
    code="CL001",
    nom="Client Test",
    type="CLIENT",
    compte="4111"  # Compte clients dans SYSCOHADA
)

# 5. Saisir une vente
service = ServiceSaisie(moteur)
service.saisir_vente(
    date_ecriture=date(2026, 6, 15),
    client=client,
    montant=Decimal(100000)
)

# 6. Consulter le solde client
solde = moteur.calculer_solde_compte("4111")
print(f"Solde client: {solde:,.0f} FCFA")  # 100 000 FCFA
```

---

## 📖 Guide d'utilisation

### Charger le plan comptable

```python
from comptabilite_sahel import ChargeurPlanComptable

# Avec le fichier par défaut
chargeur = ChargeurPlanComptable()
comptes = chargeur.charger()

# Avec un fichier personnalisé
chargeur = ChargeurPlanComptable("chemin/vers/mon_plan.json")
comptes = chargeur.charger()

# Accéder à un compte
compte_10 = chargeur.get_compte("10")  # CAPITAL
compte_101 = chargeur.get_compte("101")  # CAPITAL SOCIAL

# Récupérer les enfants d'un compte
enfants_10 = chargeur.get_enfants("10")

# Récupérer tous les comptes d'une classe
classe_1 = chargeur.get_comptes_by_classe("1")

# Récupérer les comptes imputables (où on peut passer des écritures)
mouvements = chargeur.get_comptes_mouvement()
```

### Enregistrer une écriture

```python
from comptabilite_sahel.modeles import Ecriture, LigneEcriture

ecriture = Ecriture(
    date=date(2026, 6, 15),
    libelle="Vente de marchandises",
    journal="VN",
    lignes=[
        LigneEcriture(compte="4111", debit=Decimal(100000)),
        LigneEcriture(compte="7011", credit=Decimal(100000))
    ]
)

moteur.enregistrer_ecriture(ecriture)
```

### Calculer un solde

```python
# Solde à ce jour
solde = moteur.calculer_solde_compte("4111")

# Solde à une date précise
solde_31_12 = moteur.calculer_solde_compte("4111", date(2026, 12, 31))

# Solde agrégé (avec enfants)
solde_agrege = moteur.calculer_solde_agrege("41")  # Tous les comptes clients
```

### Générer la balance

```python
from comptabilite_sahel.etats import BalanceGenerator

balance = BalanceGenerator(moteur)

# Balance générale
balance_globale = balance.generer()

# Balance sur une période
balance_periode = balance.generer(date(2026, 1, 1), date(2026, 12, 31))

# Balance par classe
balance_par_classe = balance.generer_balance_par_classe()

# Afficher la balance
balance.afficher()
```

### Générer le grand livre

```python
from comptabilite_sahel.etats import GrandLivreGenerator

grand_livre = GrandLivreGenerator(moteur)
resultat = grand_livre.generer("4111")

print(f"Compte: {resultat['compte']['code']} - {resultat['compte']['libelle']}")
for mvt in resultat['mouvements']:
    print(f"{mvt['date']} - {mvt['libelle']}: {mvt['debit']} / {mvt['credit']}")

# Afficher
grand_livre.afficher("4111")
```

### États financiers

```python
from comptabilite_sahel.etats import BilanGenerator, CompteResultatGenerator

# Bilan
bilan = BilanGenerator(moteur)
resultat_bilan = bilan.generer(date(2026, 12, 31))
bilan.afficher(date(2026, 12, 31))

# Compte de résultat
cr = CompteResultatGenerator(moteur)
cr.generer(date(2026, 1, 1), date(2026, 12, 31))
cr.afficher(date(2026, 1, 1), date(2026, 12, 31))
```

---

## 🛠️ Services métier

### Saisie d'une vente

```python
from comptabilite_sahel.services import ServiceSaisie

service = ServiceSaisie(moteur)

# Vente sans TVA
service.saisir_vente(
    date_ecriture=date(2026, 6, 15),
    client=client,
    montant=Decimal(100000)
)

# Vente avec TVA
service.saisir_vente(
    date_ecriture=date(2026, 6, 15),
    client=client,
    montant=Decimal(100000),
    tva=Decimal(18000)  # TVA 18%
)
```

### Saisie d'un achat

```python
# Sans TVA
service.saisir_achat(
    date_ecriture=date(2026, 6, 15),
    fournisseur=fournisseur,
    montant=Decimal(50000)
)

# Avec TVA
service.saisir_achat(
    date_ecriture=date(2026, 6, 15),
    fournisseur=fournisseur,
    montant=Decimal(50000),
    tva=Decimal(9000)
)
```

### Paiement client/fournisseur

```python
# Paiement client par banque
service.saisir_paiement_client(
    date_ecriture=date(2026, 6, 20),
    client=client,
    montant=Decimal(100000),
    mode="BQ"  # BQ = Banque, CA = Caisse
)

# Paiement fournisseur
service.saisir_paiement_fournisseur(
    date_ecriture=date(2026, 6, 20),
    fournisseur=fournisseur,
    montant=Decimal(50000),
    mode="BQ"
)
```

### Clôture d'exercice

```python
from comptabilite_sahel.services import ServiceCloture

service_cloture = ServiceCloture(moteur)

# Préparer la clôture
preparation = service_cloture.preparer_cloture()
print(f"Produits: {preparation['total_produits']}")
print(f"Charges: {preparation['total_charges']}")
print(f"Résultat: {preparation['resultat']}")

# Clôturer les comptes de gestion
ecriture_cloture = service_cloture.cloturer_comptes_gestion(date(2026, 12, 31))

# Affecter le résultat
ecriture_affectation = service_cloture.affecter_resultat(date(2027, 1, 15))

# Fermer l'exercice et ouvrir le suivant
nouvel_exercice = Exercice("2027", date(2027,1,1), date(2027,12,31))
service_cloture.fermer_exercice(nouvel_exercice)
```

---

## 📤 Export

### Export Banana (.ac2)

```python
from comptabilite_sahel.export import ExportBanana

export = ExportBanana(moteur)
export.exporter("mon_bilan.ac2")
```

### Export Excel

```python
from comptabilite_sahel.export import ExportExcel

export = ExportExcel(moteur)
export.exporter("rapport.xlsx")
```

### Export PDF

```python
from comptabilite_sahel.export import ExportPDF

export = ExportPDF(moteur)

# Bilan
export.exporter_bilan("bilan.pdf", date(2026, 12, 31))

# Compte de résultat
export.exporter_compte_resultat("cr.pdf", date(2026, 1, 1), date(2026, 12, 31))

# Balance générale
export.exporter_balance("balance.pdf", date(2026, 1, 1), date(2026, 12, 31))

# Journal général
export.exporter_journal("journal.pdf", date(2026, 1, 1), date(2026, 12, 31))

# Rapport complet
export.exporter_rapport_complet("rapport_complet.pdf", date(2026, 1, 1), date(2026, 12, 31))
```

### Export SQL

```python
from comptabilite_sahel.export import ExportSQL

export = ExportSQL(moteur)

# Fichier SQL
export.exporter_fichier_sql("export_postgres.sql", engine="postgresql")
export.exporter_fichier_sql("export_mysql.sql", engine="mysql")
export.exporter_fichier_sql("export_sqlite.sql", engine="sqlite")

# Export direct vers une base
from sqlalchemy import create_engine
engine = create_engine("postgresql://user:pass@localhost/compta")
export.exporter_connexion_directe(engine)
```

---

## 💾 Stockage

### Stockage mémoire (tests)

```python
from comptabilite_sahel.stockage import StockageMemoire

stockage = StockageMemoire()
stockage.initialiser()
```

### Stockage SQLAlchemy

```python
from comptabilite_sahel.stockage import StockageSQLAlchemy

# SQLite
stockage = StockageSQLAlchemy("sqlite:///compta.db")

# PostgreSQL
stockage = StockageSQLAlchemy("postgresql://user:pass@localhost/compta")

# MySQL
stockage = StockageSQLAlchemy("mysql+pymysql://user:pass@localhost/compta")

# Initialiser avec plan comptable
stockage.initialiser(chargeur_plan_comptable=chargeur)
```

---

## 🧪 Tests

```bash
# Lancer tous les tests
python -m pytest tests/ -v

# Avec couverture
python -m pytest tests/ --cov=comptabilite_sahel --cov-report=html

# Test spécifique
python -m pytest tests/test_moteur.py -v
```

---

## 📝 Licence

MIT License - voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

---

## 📞 Contact

**Sahel Solutions** - contact@sahel-solutions.com

---

## 🌍 Applications compatibles

- AVENYX
- SahelBake 360
- Solar Plus
- Tous projets Django/Flask nécessitant une comptabilité SYSCOHADA

---

**Développé avec ❤️ au Mali** 🇲🇱
```

---

## 📁 FICHIER : `LICENSE` (MIT)

```markdown
MIT License

Copyright (c) 2026 Sahel Solutions

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

