"""
Exceptions du moteur comptable
"""

class ErreurMoteur(Exception):
    """Exception de base du moteur comptable"""
    pass


class ErreurEcritureDeséquilibrée(ErreurMoteur):
    """Exception levée quand une écriture n'est pas équilibrée"""
    pass


class ErreurExerciceCloture(ErreurMoteur):
    """Exception levée quand on tente d'écrire dans un exercice clôturé"""
    pass


class ErreurDateHorsExercice(ErreurMoteur):
    """Exception levée quand la date est hors exercice"""
    pass


class ErreurCompteInexistant(ErreurMoteur):
    """Exception levée quand le compte n'existe pas"""
    pass


class ErreurCompteNonImputable(ErreurMoteur):
    """Exception levée quand on essaie d'imputer un compte non mouvement"""
    pass

