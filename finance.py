import math
def valeur_acquise_fin_periode(a, i, n):
    if n <= 0:
        raise ValueError("La durée n doit être strictement positive.")
    if i == 0:
        return a * n
    return (a*(((1+i)**n)-1))/i

def valeur_actuelle_fin_periode(a, i, n):
    if n <= 0:
        raise ValueError("La durée n doit être strictement positive.")
    if i == 0:
        return a * n
    return (a*(1-((1+i)**(-n))))/i

def annuite_depuis_valeur_actuelle(v0, i, n):
    if n <= 0:
        raise ValueError("La durée n doit être strictement positive.")
    if i == 0:
        return v0 / n
    else:
        return (v0*i)/((1-((1+i)**(-n))))

def annuite_depuis_valeur_acquise(vn, i, n):
    if n <= 0:
        raise ValueError("La durée n doit être strictement positive.")
    if i == 0:
        return vn / n
    return (vn*i)/(((1+i)**n)-1)

def annuite_depuis_valeur_actuelle(v0, i, n):
    """Calcule l'annuité constante a à partir de la valeur actuelle V_0."""
    if n <= 0:
        raise ValueError("La durée n doit être strictement positive.")
    if i == 0:
        return v0 / n
    return v0 * (i / (1 - (1 + i) ** (-n)))

def nombre_periodes_actuelle(v0: float, a: float, i: float) -> float:
    """Calcule le nombre de périodes n à partir de V_0, a et i."""
    if i == 0:
        if a == 0:
            raise ValueError("L'annuité a doit être non nulle.")
        return v0 / a
    ratio = 1 - (v0 * i) / a
    if ratio <= 0:
        raise ValueError("Aucune solution réelle : l'annuité est trop faible face aux intérêts.")
    return -math.log(ratio) / math.log(1 + i)

def nombre_periodes_acquise(vn: float, a: float, i: float) -> float:
    """Calcule le nombre de périodes n à partir de V_n, a et i."""
    if i == 0:
        if a == 0:
            raise ValueError("L'annuité a doit être non nulle.")
        return vn / a
    ratio = 1 + (vn * i) / a
    if ratio <= 0:
        raise ValueError("Ratio invalide pour le calcul logarithmique.")
    return math.log(ratio) / math.log(1 + i)

def taux_periodique_implicite(
    v0: float, a: float, n: int, tol: float = 1e-9, max_iter: int = 200
) -> float:
    """Détermine le taux périodique i par dichotomie à partir de V_0, a et n."""
    if n <= 0 or v0 <= 0 or a <= 0:
        raise ValueError("v0, a et n doivent être strictement positifs.")
    # Si a * n == v0, le taux est nul
    if abs(a * n - v0) < tol:
        return 0.0

    bas = 0.0
    haut = 1.0  # 100 % par période comme borne haute initiale

    # Élargit la borne haute si nécessaire
    while valeur_actuelle_fin_periode(a, haut, n) > v0 and haut < 10.0:
        bas = haut
        haut *= 2.0

    for _ in range(max_iter):
        milieu = (bas + haut) / 2.0
        va_milieu = valeur_actuelle_fin_periode(a, milieu, n)
        if abs(va_milieu - v0) < tol or (haut - bas) < tol:
            return milieu
        if va_milieu > v0:
            bas = milieu
        else:
            haut = milieu

    return (bas + haut) / 2.0

def ajustement_annuites_debut_periode(montant: float, i: float, n: int, mode: str = "actuelle") -> float:
    """Adapte une valeur actuelle ou acquise de fin de période en début de période."""
    if mode not in ("actuelle", "acquise"):
        raise ValueError("Le mode doit être 'actuelle' ou 'acquise'.")
    # Pour une suite de n versements en début de période, chaque flux est avancé d'une période
    return montant * (1 + i)


def taux_equivalent_et_proportionnel(taux_annuel: float, p: int, type_taux: str = "equivalent") -> float:
    """Convertit un taux annuel en taux périodique (p périodes par an)."""
    if p <= 0:
        raise ValueError("Le nombre de subdivisions p doit être supérieur à 0.")
    if type_taux == "proportionnel":
        return taux_annuel / p
    if type_taux == "equivalent":
        return (1 + taux_annuel) ** (1 / p) - 1
    raise ValueError("type_taux doit être 'equivalent' ou 'proportionnel'.")



def caracteristiques_emprunt(
    n_obligations: int,
    nominal: float,
    taux_nominal: float,
    duree: int,
    prix_emission: float | None = None,
    prix_remboursement: float | None = None,
) -> dict:
    """Retourne les grandeurs clés d'un emprunt obligataire."""
    if n_obligations <= 0 or duree <= 0:
        raise ValueError("Le nombre d'obligations et la durée doivent être positifs.")
    emission = nominal if prix_emission is None else prix_emission
    remboursement = nominal if prix_remboursement is None else prix_remboursement

    montant_nominal = n_obligations * nominal
    montant_encaisse = n_obligations * emission
    prime_emission_unit = nominal - emission
    prime_remb_unit = remboursement - nominal
    coupon_unit = nominal * taux_nominal

    return {
        "n_obligations": n_obligations,
        "nominal": nominal,
        "taux_nominal": taux_nominal,
        "duree": duree,
        "prix_emission": emission,
        "prix_remboursement": remboursement,
        "montant_nominal": montant_nominal,
        "montant_encaisse": montant_encaisse,
        "prime_emission_unitaire": prime_emission_unit,
        "prime_emission_totale": prime_emission_unit * n_obligations,
        "prime_remboursement_unitaire": prime_remb_unit,
        "prime_remboursement_totale": prime_remb_unit * n_obligations,
        "coupon_unitaire": coupon_unit,
        "masse_interets_initiale": coupon_unit * n_obligations,
    }


def coupon_unitaire(nominal: float, taux_nominal: float) -> float:
    """Calcule le coupon périodique par obligation."""
    return nominal * taux_nominal


def amortissement_constant_obligations(n_obligations: int, duree: int) -> list[int]:
    """Répartit n_obligations de façon constante sur duree périodes (entiers)."""
    if n_obligations < 0 or duree <= 0:
        raise ValueError("Paramètres invalides pour l'amortissement constant.")
    base = n_obligations // duree
    reste = n_obligations % duree
    # Ajoute 1 obligation sur les premières périodes pour conserver le total exact
    return [base + (1 if k < reste else 0) for k in range(duree)]


def amortissement_annuites_constantes(
    n_obligations: int,
    nominal: float,
    taux_nominal: float,
    duree: int,
    prix_remboursement: float | None = None,
) -> list[dict]:
    """Calcule l'amortissement par annuités constantes en nombre entier d'obligations."""
    remb = nominal if prix_remboursement is None else prix_remboursement
    coupon = coupon_unitaire(nominal, taux_nominal)
    capital_initial = n_obligations * remb
    annuite_theorique = annuite_depuis_valeur_actuelle(capital_initial, taux_nominal, duree)

    vivantes = n_obligations
    lignes = []

    for periode in range(1, duree + 1):
        interets = vivantes * coupon
        if periode == duree:
            # Solde exact des obligations restantes à la dernière période
            nb_amorties = vivantes
        else:
            nb_theorique = (annuite_theorique - interets) / remb
            nb_amorties = max(0, min(vivantes, round(nb_theorique)))

        montant_amorti = nb_amorties * remb
        annuite_reelle = interets + montant_amorti
        vivantes_fin = vivantes - nb_amorties

        lignes.append(
            {
                "periode": periode,
                "obligations_debut": vivantes,
                "interets": interets,
                "obligations_amorties": nb_amorties,
                "montant_amorti": montant_amorti,
                "annuite": annuite_reelle,
                "obligations_fin": vivantes_fin,
            }
        )
        vivantes = vivantes_fin

    return lignes


def valeur_obligation_cote(
    nominal: float,
    taux_nominal: float,
    fraction_coupon_couru: float,
    taux_actuariel_marche: float,
    periodes_restantes: int,
    prix_remboursement: float | None = None,
) -> dict:
    """Calcule la valeur d'une obligation (coupon couru et valeur au pied du coupon)."""
    remb = nominal if prix_remboursement is None else prix_remboursement
    coupon = coupon_unitaire(nominal, taux_nominal)
    coupon_couru = coupon * fraction_coupon_couru

    if periodes_restantes <= 0:
        valeur_globale = remb
    elif taux_actuariel_marche == 0:
        valeur_globale = coupon * periodes_restantes + remb
    else:
        va_coupons = coupon * (
            (1 - (1 + taux_actuariel_marche) ** (-periodes_restantes))
            / taux_actuariel_marche
        )
        va_remb = remb * ((1 + taux_actuariel_marche) ** (-periodes_restantes))
        valeur_globale = va_coupons + va_remb

    return {
        "coupon_couru": coupon_couru,
        "valeur_globale_coupon_inclus": valeur_globale,
        "valeur_pied_coupon": valeur_globale - coupon_couru,
    }


def taux_actuariel_reel(
    nominal: float,
    prix_emission: float,
    prix_remboursement: float,
    taux_nominal: float,
    duree: int,
    tol: float = 1e-9,
    max_iter: int = 200,
) -> float:
    """Calcule le taux actuariel (TRA) d'une obligation souscrite à l'émission et remboursée in fine."""
    if duree <= 0 or prix_emission <= 0:
        raise ValueError("La durée et le prix d'émission doivent être positifs.")
    coupon = coupon_unitaire(nominal, taux_nominal)

    def npv(taux: float) -> float:
        if taux == 0:
            flux_actualises = coupon * duree + prix_remboursement
        else:
            va_c = coupon * ((1 - (1 + taux) ** (-duree)) / taux)
            va_r = prix_remboursement * ((1 + taux) ** (-duree))
            flux_actualises = va_c + va_r
        return flux_actualises - prix_emission

    bas = -0.5
    haut = 1.0
    for _ in range(max_iter):
        milieu = (bas + haut) / 2.0
        val = npv(milieu)
        if abs(val) < tol or (haut - bas) < tol:
            return milieu
        if val > 0:
            bas = milieu
        else:
            haut = milieu

    return (bas + haut) / 2.0

import csv
import io
import json



def tableau_annuites_constantes(capital: float, taux: float, duree: int) -> list[dict]:
    """Génère l'échéancier d'un prêt remboursé par annuités constantes."""
    if capital <= 0 or duree <= 0:
        raise ValueError("Le capital et la durée doivent être strictement positifs.")
    annuite = annuite_depuis_valeur_actuelle(capital, taux, duree)
    crd = capital
    lignes = []

    for periode in range(1, duree + 1):
        interet = crd * taux
        if periode == duree:
            amortissement = crd
            annuite_periode = interet + amortissement
            crd_fin = 0.0
        else:
            amortissement = annuite - interet
            annuite_periode = annuite
            crd_fin = max(0.0, crd - amortissement)

        lignes.append(
            {
                "periode": periode,
                "capital_debut": crd,
                "interets": interet,
                "amortissement": amortissement,
                "annuite": annuite_periode,
                "capital_fin": crd_fin,
            }
        )
        crd = crd_fin

    return lignes


def tableau_emprunt_obligataire(
    n_obligations: int,
    nominal: float,
    taux_nominal: float,
    duree: int,
    mode: str = "annuites_constantes",
    prix_remboursement: float | None = None,
) -> list[dict]:
    """Génère l'échéancier d'un emprunt obligataire selon le mode choisi."""
    if mode == "annuites_constantes":
        return amortissement_annuites_constantes(
            n_obligations, nominal, taux_nominal, duree, prix_remboursement
        )

    remb = nominal if prix_remboursement is None else prix_remboursement
    coupon = coupon_unitaire(nominal, taux_nominal)
    vivantes = n_obligations
    lignes = []

    if mode == "amortissement_constant":
        liste_amort = amortissement_constant_obligations(n_obligations, duree)
    elif mode == "in_fine":
        liste_amort = [0] * (duree - 1) + [n_obligations]
    else:
        raise ValueError(
            "Mode inconnu. Utiliser 'annuites_constantes', 'amortissement_constant' ou 'in_fine'."
        )

    for periode, nb_amorties in enumerate(liste_amort, start=1):
        interets = vivantes * coupon
        montant_amorti = nb_amorties * remb
        annuite = interets + montant_amorti
        vivantes_fin = vivantes - nb_amorties

        lignes.append(
            {
                "periode": periode,
                "obligations_debut": vivantes,
                "interets": interets,
                "obligations_amorties": nb_amorties,
                "montant_amorti": montant_amorti,
                "annuite": annuite,
                "obligations_fin": vivantes_fin,
            }
        )
        vivantes = vivantes_fin

    return lignes


def synthese_emprunt(tableau: list[dict]) -> dict:
    """Calcule les totaux d'un tableau d'amortissement."""
    return {
        "total_interets": sum(ligne.get("interets", 0.0) for ligne in tableau),
        "total_amorti": sum(
            ligne.get("montant_amorti", ligne.get("amortissement", 0.0))
            for ligne in tableau
        ),
        "total_annuites": sum(ligne.get("annuite", 0.0) for ligne in tableau),
    }


def exporter_resume_csv_ou_json(tableau: list[dict], format_sortie: str = "json") -> str:
    """Exporte un tableau d'amortissement en chaîne JSON ou CSV."""
    if format_sortie == "json":
        return json.dumps(tableau, indent=2, ensure_ascii=False)
    if format_sortie == "csv":
        if not tableau:
            return ""
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=list(tableau[0].keys()))
        writer.writeheader()
        writer.writerows(tableau)
        return output.getvalue()
    raise ValueError("format_sortie doit être 'json' ou 'csv'.")

from decimal import Decimal, ROUND_HALF_UP


def valider_parametres_financiers(
    taux: float, duree: int, capital: float | None = None
) -> tuple[bool, str]:
    """Vérifie la validité des entrées utilisateur avant le calcul."""
    if taux < 0:
        return False, "Le taux d'intérêt ne peut pas être négatif."
    if not isinstance(duree, int) or isinstance(duree, bool) or duree <= 0:
        return False, "La durée doit être un entier strictement supérieur à 0."
    if capital is not None and capital <= 0:
        return False, "Le montant ou capital doit être strictement positif."
    return True, "Paramètres valides."


def arrondir_monetaire(montant: float, decimales: int = 2) -> float:
    """Arrondit proprement un montant monétaire (demi-valeur supérieure)."""
    quantize_str = "1" if decimales == 0 else "0." + ("0" * decimales)
    arrondi = Decimal(str(montant)).quantize(
        Decimal(quantize_str), rounding=ROUND_HALF_UP
    )
    return float(arrondi)


def formater_resultats_ecran(
    donnees: dict, devise: str = "TND", decimales: int = 2
) -> dict[str, str]:
    """Formate les valeurs numériques d'un dictionnaire pour l'affichage mobile."""
    resultat_formate = {}
    for cle, valeur in donnees.items():
        if isinstance(valeur, float):
            arrondi = arrondir_monetaire(valeur, decimales)
            texte = f"{arrondi:,.{decimales}f}".replace(",", " ")
            resultat_formate[cle] = f"{texte} {devise}".strip()
        else:
            resultat_formate[cle] = str(valeur)
    return resultat_formate



