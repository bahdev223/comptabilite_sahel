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





python -m pytest tests/ -v
python -m comptabilite_sahel.tests.test_chargeur
python -m comptabilite_sahel.tests.test_moteur
python -m comptabilite_sahel.tests.test_services