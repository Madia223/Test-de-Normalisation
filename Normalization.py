import pynini
from pynini.lib import pynutil

# Création des FSTs pour les nombres 0-1000

unites = {
    "0": "zéro", "1": "un", "2": "deux", "3": "trois", "4": "quatre",
    "5": "cinq", "6": "six", "7": "sept", "8": "huit", "9": "neuf"
}

teens = {
    "10": "dix", "11": "onze", "12": "douze", "13": "treize",
    "14": "quatorze", "15": "quinze", "16": "seize",
    "17": "dix-sept", "18": "dix-huit", "19": "dix-neuf"
}

tens = {
    "2": "vingt", "3": "trente", "4": "quarante", "5": "cinquante",
    "6": "soixante", "7": "soixante-dix", "8": "quatre-vingt", "9": "quatre-vingt-dix"
}



def I_O_FST(input_str, output_str):
    return pynini.cross(input_str, output_str).optimize()

# Unités
fst_units = pynini.union(*[I_O_FST(k, v) for k, v in unites.items()]).optimize()

# Teens
fst_teens = pynini.union(*[I_O_FST(k, v) for k, v in teens.items()]).optimize()

# Dizaines exactes
fst_tens_digits = pynini.union(*[I_O_FST(k, v) for k, v in tens.items()]).optimize()
fst_eat_zero = I_O_FST("0", "")
fst_exact_tens = (fst_tens_digits + fst_eat_zero).optimize()

# Nombres composés 21-99
compound_units = {k: v for k, v in unites.items() if k != "0"}
fst_compound_units = pynini.union(*[I_O_FST(k, v) for k, v in compound_units.items()]).optimize()
fst_insert_dash = I_O_FST("", "-")
fst_compound_tens = (fst_tens_digits + fst_insert_dash + fst_compound_units).optimize()

# Centaines
fst_hundred = I_O_FST("100", "cent")
fst_hundreds_units = {str(i*100): unites[str(i)] + " cent" for i in range(1, 10)}
fst_hundreds = pynini.union(*[I_O_FST(k, v) for k, v in fst_hundreds_units.items()]).optimize()

# 1000
fst_1000 = I_O_FST("1000", "mille")



# Union de tous les FSTs
number_normalizer_fst = pynini.union(
    fst_units, fst_teens, fst_exact_tens, fst_compound_tens,
    fst_hundred, fst_hundreds, fst_1000
).optimize()




#  Sauvegarde dans un fichier FAR

fichier = "number_normalizer.far"
fichier_ecriture = pynini.Far(fichier, mode="w")
fichier_ecriture["number_normalizer"] = number_normalizer_fst
fichier_ecriture.close()
print(f"FST sauvegardé dans {fichier}")



# Chargement depuis le fichier FAR

fichier_lecture = pynini.Far(fichier, mode="r")
loaded_fst = fichier_lecture["number_normalizer"]



#  Fonction pour appliquer le FST sur un token

def apply_fst(token: str, fst) -> str:
    try:
        return pynini.shortestpath(pynini.accep(token) @ fst).string("utf8")
    except:
        return token  # fallback si non reconnu



#  Exemple d'utilisation

phrases = [
    "J'ai 3 chiens et 21 chats.",
    "Elle a 1000 euros.",
    "Nous avons 16 pommes et 99 poires.",
    "Il a 300 biscuits."
]


for phrase in phrases:
    tokens = phrase.split()
    normalized_tokens = [apply_fst(token, loaded_fst) if token.isdigit() else token for token in tokens]
    normalized_phrase = " ".join(normalized_tokens)
    print("Original:", phrase)
    print("Normalisé:", normalized_phrase)
    print()
