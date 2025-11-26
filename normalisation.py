import pynini
from pynini.lib import pynutil
import re

# Chargement du FAR avec la version actuelle de Pynini
fichier = "number_normalizer.far"
fichier_lecture = pynini.Far(fichier, mode="r")  # mode lecture
number_fst = fichier_lecture["number_normalizer"]

# Fonction pour appliquer le FST à un nombre
def normalize_number(token: str) -> str:
    """Normalise un nombre sous forme de chaîne à l'aide du FST."""
    try:
        return pynini.shortestpath(
            pynini.accep(token) @ number_fst
        ).string("utf8")
    except pynini.FstOpError:
        # Retourne le token inchangé si le FST échoue
        return token

# Normalisation d'une phrase entière
def normalize_sentence(sentence: str) -> str:
    """
    Normalise tous les nombres d'une phrase française en texte.
    Exemple : "J'ai 3 chiens et 21 chats" -> "J'ai trois chiens et vingt-et-un chats"
    """
    # Remplacer tous les nombres entiers (0 à 1000) par leur forme verbale
    def replace_number(match):
        token = match.group()
        return normalize_number(token)
    
    normalized_sentence = re.sub(r'\b\d{1,4}\b', replace_number, sentence)
    return normalized_sentence

# Exemples d'utilisation
exemples = [
    "J'ai 3 chiens et 21 chats.",
    "Elle a 1000 euros et 42 centimes.",
    "Nous avons 16 pommes, 99 poires et 100 oranges.",
    "Le numéro 7 est magique."
]

for sentence in exemples:
    print("Original :", sentence)
    print("Normalisé:", normalize_sentence(sentence))
    print()
