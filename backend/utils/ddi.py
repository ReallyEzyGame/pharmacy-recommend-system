from schemas.drug_search import RecommendRequest
from data.ddi_db import DDI_DATABASE


def check_ddi(ingredients: list[str], med_ingredients: list[str]) -> bool:
    safety_check = True

    for ing in ingredients:
        if ing in DDI_DATABASE:
            danger_drugs = set(DDI_DATABASE[ing])
            if danger_drugs.intersection(med_ingredients):
                safety_check = False
                break

    return safety_check