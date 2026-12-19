"""PRO 4.26: Yemen kit, made for the story of Abdulmalik al-Houthi but general. Hooked from syria2.setup / draw_pre / draw_post
and from Shot.screen (chapters, timeline ribbon, fact stamps).

Roles (look keys from kit_yemen: jambiya, jacket_over, maawaz, hat "shal"):
  abdulmalik, hussein_houthi, saleh, hadi, houthi_fighter, houthi_fighter_b, yemeni_man, yemeni_man_b, yemeni_elder,
  yemeni_soldier, un_expert, imam_1962, republican_officer, yemeni_woman
Factions (epic): houthi (a plain green-and-white banner, no slogan), government (Yemen flag), stc (South Yemen flag), saleh.
Map: story "provinces": {"country": "Yemen", ...} (21 governorates, syria2.gov_data); cities Saada, Amran, Hodeidah, Dhamar,
Taiz, Marib, Ibb, Hajjah, Mukalla, Marran, Dammaj, Bayda (plus Sanaa, Aden)."""
from .kit import make_look

YEMEN_ROLES = dict(
    abdulmalik=dict(outfit="thobe", color="#ECE6D6", jacket_over="#2C2E34", jambiya=True, hat="shal", hat_col="#EFE9DA", hat_band="#5E6A4E",
                    beard="full", hair_col="#141210", skin="tan", build="average"),
    hussein_houthi=dict(outfit="thobe", color="#EEE9DC", jacket_over="#4A4238", jambiya=True, hat="turban", hat_col="#F2EEE2",
                        beard="full", hair_col="#2A2622", skin="tan", build="average"),
    saleh=dict(outfit="suit", color="#2A2C34", tie="#6A1E24", hair="short", hair_col="#1E1A16", moustache=True, skin="tan", build="heavy"),
    hadi=dict(outfit="suit", color="#3A3E48", tie="#2A4A6A", hair="short", hair_col="#8C8A84", moustache=True, skin="tan", build="heavy"),
    houthi_fighter=dict(outfit="jacket", color="#5E5A44", maawaz="#4E5866", jambiya=True, hat="shal", hat_col="#D8CFB4", hat_band="#6A3A2A",
                        beard="stubble", hair_col="#1A1412", skin="tan", item="rifle", build="slim"),
    houthi_fighter_b=dict(outfit="camo", color="#6A6A4A", jambiya=True, hat="shal", hat_col="#4E5A3E", hat_band="#2A2A22",
                          beard="full", hair_col="#1A1412", skin="tan", item="rifle", build="slim"),
    yemeni_man=dict(outfit="thobe", color="#E8E2D2", jacket_over="#4A4E58", jambiya=True, hat="shal", hat_col="#E4DCC6", hat_band="#7A2E2A",
                    moustache=True, hair_col="#1E1A16", skin="tan"),
    yemeni_man_b=dict(outfit="tshirt", color="#7A8A9A", shirt="#9AAABA", maawaz="#5A4A3A", jambiya=True, hat="shal", hat_col="#C8B88A",
                      beard="stubble", hair_col="#1E1A16", skin="tan"),
    yemeni_elder=dict(outfit="thobe", color="#E6DFCC", jacket_over="#5A4E40", jambiya=True, hat="shal", hat_col="#F4F0E4", hat_band="#3A5A3A",
                      beard="full", hair_col="#D8D4CC", skin="tan"),
    yemeni_soldier=dict(outfit="camo", color="#7A6E4E", hat="helmet", hat_col="#6A6248", moustache=True, skin="tan", item="rifle"),
    un_expert=dict(outfit="suit", color="#3A4A5E", tie="#4A90C8", hair="short", hair_col="#6A5A48", glasses=True, skin="fair", item="clipboard"),
    imam_1962=dict(outfit="robe", color="#EDE6D2", bisht="#3A3226", trim="#C9A23A", hat="turban", hat_col="#FFFFFF", beard="full",
                   hair_col="#3A3430", skin="tan", build="heavy"),
    republican_officer=dict(outfit="uniform", color="#7A7250", hat="officer_cap", hat_col="#5A5238", moustache=True, skin="tan"),
    yemeni_woman=dict(outfit="robe", color="#1C1C22", hat="hood", hat_col="#1C1C22", mask="niqab", skin="tan"))
YEMEN_ROLES_AR = {"عبدالملك الحوثي": "abdulmalik", "عبد الملك الحوثي": "abdulmalik", "الحوثي": "abdulmalik", "حسين الحوثي": "hussein_houthi",
                  "حسين بدر الدين الحوثي": "hussein_houthi", "علي عبدالله صالح": "saleh", "صالح": "saleh", "هادي": "hadi",
                  "عبدربه منصور هادي": "hadi", "مقاتل حوثي": "houthi_fighter", "يمني": "yemeni_man", "مواطن يمني": "yemeni_man",
                  "شيخ يمني": "yemeni_elder", "جندي يمني": "yemeni_soldier", "خبير أممي": "un_expert", "الإمام": "imam_1962",
                  "ضابط جمهوري": "republican_officer", "يمنية": "yemeni_woman"}


def _register_roles():
    from . import kit_extra as KX
    for k, v in YEMEN_ROLES.items(): KX.ROLES[k] = v
    for k, v in YEMEN_ROLES_AR.items(): KX.ROLE_AR.setdefault(k, v)


_register_roles()
