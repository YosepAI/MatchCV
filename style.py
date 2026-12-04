"""MatchCV style: colour palette, CSS and small visual helpers."""
import streamlit as st

NOM_SITE = "MatchCV"
SLOGAN = "Your next opportunity starts with better preparation."

# Palette « Sapin », the same as the presentation site (keep in sync with .streamlit/config.toml)
LIGNE = "#DDE8E0"   # thin borders
FORET = "#103D3A"   # sapin (ink): structure, titles, strong surfaces
SAUGE = "#BDE8D6"   # menthe (mint): highlights, active menu
OR = "#FF9156"      # mandarine: the accent
SABLE = "#E3F4EC"   # light mint surface: secondary surfaces
IVOIRE = "#F8FAF5"  # paper: page background
TEXTE = "#103D3A"
GRIS = "#56706C"    # secondary text
VERT = "#1E8468"    # match
ORANGE = "#B4770F"  # partial
ROUGE = "#B03A55"   # gap

LOGO = (f'<div class="logo"><span class="marque"><i></i><i></i></span>{NOM_SITE}</div>')

CSS = f"""
<style>
@import url("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Serif:ital@1&display=swap");
h1, h2, h3, h4, .chiffre .valeur {{ font-family: "Bricolage Grotesque", sans-serif !important; }}
h1 em, h2 em {{ font-family: "Instrument Serif", serif; font-style: italic; font-weight: 400; color: {OR}; }}
.block-container {{ padding-top: 2rem; max-width: 1050px; }}
h1, h2, h3 {{ color: {FORET}; letter-spacing: -0.02em; font-weight: 800; }}

/* Buttons: pill shaped */
.stButton button {{ border-radius: 999px; padding: .65rem 1.4rem; }}
.stButton button p {{ font-weight: 700; }}
.message {{ background: {SABLE}; border-radius: 16px; padding: 1rem 1.2rem; color: {FORET}; font-weight: 500; }}
.stButton button[kind="secondary"] {{ border: 2px solid {FORET}; color: {FORET}; background: transparent; }}

/* Logo */
.logo {{ display: flex; align-items: center; gap: .6rem; font-weight: 800; font-size: 1.35rem; color: {FORET}; }}
.logo {{ font-family: "Bricolage Grotesque", sans-serif; letter-spacing: -.04em; }}
.logo .marque {{ width: 30px; height: 28px; position: relative; display: inline-block; flex: none; }}
.logo .marque i {{ position: absolute; width: 19px; height: 23px; border-radius: 6px; }}
.logo .marque i:nth-child(1) {{ background: {SAUGE}; left: 0; top: 4px; transform: rotate(-12deg); }}
.logo .marque i:nth-child(2) {{ background: {OR}; right: 0; top: 0; transform: rotate(8deg); }}

/* Cards */
.carte {{ background: white; border: 1px solid {LIGNE}; border-radius: 22px; padding: 1.4rem; height: 100%; }}
.carte .icone {{ font-size: 1.6rem; }}
.carte h4 {{ margin: .6rem 0 .3rem 0; color: {FORET}; font-weight: 800; }}
.carte p {{ color: {GRIS}; margin: 0; font-size: .95rem; line-height: 1.5; }}

/* Key figures */
.chiffre {{ text-align: center; }}
.chiffre .valeur {{ font-size: 2.4rem; font-weight: 900; line-height: 1.1; letter-spacing: -.03em; }}
.chiffre .legende {{ color: {GRIS}; font-size: .9rem; }}

/* Badges */
.badge {{ display: inline-block; padding: .2rem .7rem; border-radius: 999px;
         font-size: .78rem; font-weight: 700; margin-right: .4rem; }}
.badge-ecart {{ background: #FBE1E6; color: {ROUGE}; }}
.badge-approfondissement {{ background: #DDF2EA; color: {VERT}; }}

.note {{ color: {GRIS}; font-size: .9rem; }}

/* Hide Streamlit's developer buttons (Deploy, menu) */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"] {{ display: none; }}

/* Left sidebar of the app */
[data-testid="stSidebar"] {{ background: {FORET}; }}
[data-testid="stSidebar"] * {{ color: {SABLE}; }}
[data-testid="stSidebar"] .logo {{ color: {IVOIRE}; margin: 0 0 1.6rem .4rem; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {{ border-radius: 14px; padding: .55rem .8rem; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {{ background: rgba(255,255,255,.08); }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] {{ background: rgba(189,232,214,.16); box-shadow: inset 3px 0 0 {OR}; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {{ font-size: 1rem; }}
[data-testid="stSidebar"] .stButton button {{ background: transparent; border: 1px solid rgba(227,244,236,.4); }}
.utilisateur {{ border-top: 1px solid rgba(227,244,236,.2); padding-top: 1rem; margin-top: 2rem; font-size: .9rem; }}

/* Public header and link-buttons */
.entete {{ display: flex; justify-content: space-between; align-items: center; position: relative; z-index: 2; }}
.entete a {{ text-decoration: none; }}
.entete .liens {{ display: flex; gap: 1.6rem; align-items: center; font-weight: 600; }}
.entete .liens a {{ color: {FORET}; }}
a.bouton {{ display: inline-block; padding: .8rem 1.5rem; border-radius: 999px; font-weight: 700;
           text-decoration: none; border: 2px solid {FORET}; white-space: nowrap; }}
a.bouton-plein, .entete .liens a.bouton-plein {{ background: {FORET}; color: {IVOIRE}; }}
a.bouton-contour {{ color: {FORET}; background: transparent; }}

/* Status labels */
.statut {{ display: inline-block; padding: .2rem .7rem; border-radius: 999px; font-size: .78rem; font-weight: 700; }}
.st-satisfaite {{ background: #DDF2EA; color: {VERT}; }}
.st-partielle {{ background: #FFF0CC; color: {ORANGE}; }}
.st-absente {{ background: #FBE1E6; color: {ROUGE}; }}
.citation {{ border-left: 3px solid {OR}; padding-left: .8rem; color: {GRIS}; font-size: .93rem; line-height: 1.45; margin: .4rem 0; }}
.citation small {{ display: block; font-size: .78rem; opacity: .85; margin-top: .15rem; }}
/* Reorganised CV drawn as a sheet of paper */
.feuille {{ background: white; border-radius: 6px; padding: 2.4rem 2.6rem; box-shadow: 0 24px 50px -28px rgba(16,61,58,.45),
           0 0 0 1px {LIGNE}; font-size: .86rem; line-height: 1.45; color: {TEXTE}; }}
.feuille .nom {{ font-family: "Bricolage Grotesque", sans-serif; font-size: 1.6rem; font-weight: 800; letter-spacing: -.03em; }}
.feuille .poste {{ font-weight: 700; color: {GRIS}; }}
.feuille .contact {{ color: {GRIS}; font-size: .8rem; margin-bottom: .6rem; }}
.feuille h5 {{ font-family: "Bricolage Grotesque", sans-serif; font-size: .8rem; letter-spacing: .12em; color: {FORET};
              border-bottom: 2px solid {OR}; padding: 0 0 .2rem; margin: 1.1rem 0 .45rem; }}
.feuille ul {{ margin: .1rem 0 .4rem 1.1rem; padding: 0; }}
.feuille li {{ margin: .1rem 0; }}
.feuille p {{ margin: .2rem 0; }}
.feuille .ligne-forte {{ font-weight: 700; margin-top: .5rem; }}
.changements {{ padding-left: 1.1rem; margin: .4rem 0 0; color: {GRIS}; font-size: .93rem; line-height: 1.5; }}
.changements li {{ margin: .45rem 0; }}
.changements b {{ color: {FORET}; }}

/* Numbered steps (ATS diagram, journey) */
.etapes {{ display: grid; grid-template-columns: repeat(var(--n, 3), 1fr); gap: 1rem; margin: .4rem 0 1.2rem; }}
.etape {{ background: white; border: 1px solid {LIGNE}; border-radius: 20px; padding: 1.1rem 1.2rem; position: relative; }}
.etape .num {{ width: 2rem; height: 2rem; border-radius: 50%; display: grid; place-items: center; font-weight: 800;
              background: {SABLE}; color: {FORET}; margin-bottom: .55rem; }}
.etape b {{ color: {FORET}; display: block; margin-bottom: .2rem; }}
.etape span {{ color: {GRIS}; font-size: .9rem; line-height: 1.45; }}
.etape.fait .num {{ background: {VERT}; color: white; }}
.etape.actuelle {{ border: 2px solid {OR}; }}
.etape.actuelle .num {{ background: {OR}; color: {FORET}; }}
.liste-ok, .liste-non {{ list-style: none; padding: 0; margin: .3rem 0 0; }}
.liste-ok li, .liste-non li {{ padding: .35rem 0 .35rem 1.7rem; position: relative; color: {TEXTE}; font-size: .93rem; }}
.liste-ok li::before {{ content: "✓"; position: absolute; left: 0; color: {VERT}; font-weight: 800; }}
.liste-non li::before {{ content: "✕"; position: absolute; left: 0; color: {ROUGE}; font-weight: 800; }}
.astuce {{ background: {FORET}; color: {IVOIRE}; border-radius: 20px; padding: 1.1rem 1.3rem; }}
.astuce small {{ color: {OR}; font-weight: 800; letter-spacing: .12em; }}
.astuce p {{ margin: .3rem 0 0; color: {IVOIRE}; }}

.pied {{ text-align: center; color: {GRIS}; font-size: .85rem; margin-top: 3rem; }}
</style>
"""


def appliquer_style() -> None:
    st.html(CSS)


def barre_laterale(compte: dict) -> None:
    """The app's left sidebar: logo, the 8 sections, the user and Log out."""
    with st.sidebar:
        st.html(LOGO)
        st.page_link("pages_site/tableau_de_bord.py", label="Dashboard", icon=":material/space_dashboard:")
        st.page_link("pages_site/nouvelle_analyse.py", label="New analysis", icon=":material/add:")
        st.page_link("pages_site/mes_analyses.py", label="My analyses", icon=":material/list:")
        st.page_link("pages_site/ats.py", label="ATS check", icon=":material/fact_check:")
        st.page_link("pages_site/cv_reorganise.py", label="Reorganised CV", icon=":material/description:")
        st.page_link("pages_site/preparation.py", label="Interview preparation", icon=":material/forum:")
        st.page_link("pages_site/profil.py", label="My profile", icon=":material/person:")
        st.page_link("pages_site/parametres.py", label="Settings", icon=":material/settings:")
        st.html(f'<div class="utilisateur">Logged in as <b>{compte["prenom"]}</b></div>')
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.switch_page("pages_site/accueil.py")


def exiger_connexion() -> dict:
    """For the app's pages: sends visitors who are not logged in to the login page."""
    compte = st.session_state.get("compte")
    if not compte:
        st.switch_page("pages_site/connexion.py")
    barre_laterale(compte)
    return compte


def entete_public() -> None:
    """Header of the public pages: logo on the left, Log in / Create an account on the right."""
    st.html(f"""
    <style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'], [data-testid='stHeader'] {{display:none}}</style>
    <div class="entete">
      <a href="/" target="_self">{LOGO}</a>
      <div class="liens"><a href="/connexion" target="_self">Log in</a>
      <a class="bouton bouton-plein" href="/inscription" target="_self">Create an account</a></div>
    </div>""")


def carte(titre: str, texte: str, icone: str = "") -> None:
    """A white card with an optional icon, a title and a short text."""
    haut = f'<span class="icone">{icone}</span>' if icone else ""
    st.html(f'<div class="carte">{haut}<h4>{titre}</h4><p>{texte}</p></div>')


def chiffre(valeur: str, legende: str, couleur: str = FORET) -> None:
    """A big number with its caption (for the results)."""
    st.html(f'<div class="carte chiffre"><div class="valeur" style="color:{couleur}">{valeur}</div>'
            f'<div class="legende">{legende}</div></div>')


def etapes(liste: list[tuple[str, str, str]]) -> None:
    """Numbered steps in a row. liste = [(title, text, state)], state = "" / "fait" / "actuelle"."""
    cartes = "".join(f'<div class="etape {etat}"><div class="num">{"✓" if etat == "fait" else i}</div>'
                     f"<b>{titre}</b><span>{texte}</span></div>"
                     for i, (titre, texte, etat) in enumerate(liste, 1))
    st.html(f'<div class="etapes" style="--n:{len(liste)}">{cartes}</div>')


def pied_de_page() -> None:
    st.html(f'<div class="pied">{NOM_SITE} · {SLOGAN}<br>A tool to practise, not a verdict: '
            "the score does not replace a recruiter's judgement.</div>")
