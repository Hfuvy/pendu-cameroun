import streamlit as st
from src import jeu, classement

st.set_page_config(page_title="Pendu Pro Cameroun", page_icon="")
st.title("Pendu Pro Cameroun - Defi entre jeunes")

# Initialisation de la base
classement.init_db()

# Initialisation session
if "jeu" not in st.session_state:
    st.session_state.jeu = None
if "historique" not in st.session_state:
    st.session_state.historique = []
if "message" not in st.session_state:
    st.session_state.message = ""
if "pseudo" not in st.session_state:
    st.session_state.pseudo = ""
if "score_inscrit" not in st.session_state:
    st.session_state.score_inscrit = False

# Sidebar
with st.sidebar:
    st.header("Joueur")
    pseudo = st.text_input("Pseudo", value=st.session_state.pseudo)
    if pseudo != st.session_state.pseudo:
        st.session_state.pseudo = pseudo
        st.rerun()

    st.header("Classement")
    difficulte_filtre = st.selectbox("Filtrer par difficulte", ["Toutes", "facile", "normal", "difficile"])
    filtre = None if difficulte_filtre == "Toutes" else difficulte_filtre
    scores = classement.get_meilleurs_scores(filtre, limit=10)
    if scores:
        for i, (p, diff, essais, mot, gagne, date) in enumerate(scores, 1):
            st.write(f"{i}. {p} ({diff}) - {essais} essais restants - mot: {mot}")
    else:
        st.write("Aucun score enregistre.")

# Corps principal
if st.session_state.pseudo:
    st.write(f"Bienvenue, **{st.session_state.pseudo}** !")
else:
    st.warning("Veuillez entrer un pseudo dans la barre laterale.")

difficulte = st.selectbox("Difficulte", ["facile", "normal", "difficile"], key="diff")

if st.button("Nouvelle partie"):
    if not st.session_state.pseudo:
        st.error("Veuillez entrer un pseudo avant de commencer.")
    else:
        st.session_state.jeu = jeu.JeuPendu(difficulte)
        st.session_state.historique = []
        st.session_state.message = ""
        st.session_state.score_inscrit = False
        st.rerun()

if st.session_state.jeu is None:
    st.info("Cliquez sur 'Nouvelle partie' pour commencer")
    st.stop()

j = st.session_state.jeu

st.markdown(f"### {j.etat()}")

col1, col2 = st.columns([3, 1])
with col1:
    lettre = st.text_input("Proposez une lettre", max_chars=1).upper()
with col2:
    st.write("")
    if st.button("Valider") and lettre:
        if not lettre.isalpha():
            st.session_state.message = "Veuillez entrer une lettre valide."
        else:
            resultat = j.proposer_lettre(lettre)
            st.session_state.historique.append(f"{lettre} -> {resultat}")
            st.session_state.message = ""
        st.rerun()

if st.session_state.message:
    st.warning(st.session_state.message)

# --- Historique (affiché même s'il est vide) ---
st.subheader("Historique des essais")
if st.session_state.historique:
    for h in st.session_state.historique[-10:]:
        st.write(h)
else:
    st.write("Aucun essai pour l'instant.")
# ---------------------------------------------

if j.termine and not st.session_state.score_inscrit:
    classement.sauvegarder_score(
        pseudo=st.session_state.pseudo,
        difficulte=st.session_state.jeu.difficulte,
        essais_restants=j.essais_restants,
        mot=j.mot,
        gagne=j.gagne
    )
    st.session_state.score_inscrit = True
    st.rerun()

if j.termine:
    if j.gagne:
        st.success(f"Bravo ! Vous avez trouve le mot : {j.mot}")
    else:
        st.error(f"Perdu ! Le mot etait : {j.mot}")
    if st.button("Rejouer"):
        st.session_state.jeu = jeu.JeuPendu(difficulte)
        st.session_state.historique = []
        st.session_state.message = ""
        st.session_state.score_inscrit = False
        st.rerun()