import streamlit as st

st.set_page_config(
    page_title="PayMeTrust Reconciliation",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

from styles.custom import load_css, render_header, render_sidebar_logo
from partenaires import get_processor, get_available_partners, RECO_TYPES
from datetime import date, timedelta
import traceback

load_css()
render_sidebar_logo()
render_header()

# ---------- Sidebar ----------
st.sidebar.markdown("### ⚙️ Paramètres de réconciliation")

# --- Type de réconciliation ---
reco_type = st.sidebar.selectbox(
    "Type de réconciliation",
    options=RECO_TYPES,
    index=0,
    #help="Sélectionnez le type de flux à réconcilier (Payin ou Payout).",
    key="reco_type_select",
)

# --- Partenaire (liste dynamique selon le type) ---
available_partners = get_available_partners(reco_type)
if not available_partners:
    st.sidebar.warning(f"Aucun partenaire configuré pour « {reco_type} ».")
    partner = None
else:
    partner = st.sidebar.selectbox(
        "Partenaire",
        options=available_partners,
        index=0,
        #help="Sélectionnez le partenaire correspondant au fichier importé.",
        key="partner_select",
    )

st.sidebar.markdown("---")
st.sidebar.markdown("### 📁 Chargement des fichiers")
st.sidebar.caption("Limite relevée à **10 Go** par fichier")

st.sidebar.markdown("**1️⃣ Fichier Données PMT**")
data_file = st.sidebar.file_uploader(
    "PMT (CSV / Excel)",
    type=["csv", "xlsx", "xls"],
    #help="Fichier extrait de la plateforme PMT",
    key="pmt_uploader",
)

st.sidebar.markdown("**2️⃣ Fichier Partenaire**")
partenaire_file = st.sidebar.file_uploader(
    "Partenaire (CSV / Excel)",
    type=["csv", "xlsx", "xls"],
    #help="Fichier fourni par le partenaire (Wave, MTN, CinetPay…). Le nom du fichier n'a plus d'importance.",
    key="partner_uploader",
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📅 Période de réconciliation")

_today = date.today()
_default_start = _today - timedelta(days=1)

col_d1, col_d2 = st.sidebar.columns(2)
with col_d1:
    reco_start = st.date_input(
        "Date début",
        value=_default_start,
        #help="Début de la période (inclus) pour filtrer les SUCCESS PMT absents chez le partenaire.",
        key="reco_start_input",
    )
with col_d2:
    reco_end = st.date_input(
        "Date fin",
        value=_today,
        #help="Fin de la période (inclus) pour filtrer les SUCCESS PMT absents chez le partenaire.",
        key="reco_end_input",
    )

if reco_start and reco_end and reco_start > reco_end:
    st.sidebar.error("⚠️ Date début > Date fin — corrigez la plage.")
    range_ok = False
else:
    range_ok = True
    st.sidebar.caption(
        f"Plage active : **{reco_start.strftime('%d/%m/%Y')}** → **{reco_end.strftime('%d/%m/%Y')}**"
    )

files_ready = bool(data_file and partenaire_file and partner)
already = st.session_state.get("already_processed", False)

# Signature incluant type + partenaire pour invalider le cache si changement
file_sig = (
    (data_file.name if data_file else None, data_file.size if data_file else 0),
    (partenaire_file.name if partenaire_file else None, partenaire_file.size if partenaire_file else 0),
    str(reco_start),
    str(reco_end),
    reco_type,
    partner,
)
if st.session_state.get("file_sig") != file_sig:
    st.session_state["file_sig"] = file_sig
    st.session_state["already_processed"] = False
    st.session_state.pop("excel_report_bytes", None)
    st.session_state.pop("excel_report_name", None)
    st.session_state.pop("reco_results", None)
    already = False

if not files_ready:
    st.info(
        "👈 Sélectionnez le **type**, le **partenaire**, puis chargez les **deux fichiers** "
        "dans la barre latérale pour démarrer la réconciliation."
    )
    st.markdown("""
    ### Comment utiliser l'application
    1. Sélectionnez le **Type de réconciliation** (Payin / Payout)
    2. Sélectionnez le **Partenaire**
    3. Chargez le fichier **PMT** (export de votre système)
    4. Chargez le fichier **Partenaire** (n'importe quel nom de fichier est accepté)
    5. Sélectionnez la **période de réconciliation** (date début / date fin)
    6. Cliquez sur **Lancer la réconciliation**
    7. Consultez les onglets puis **Télécharger le rapport final**
    """)
    st.stop()

if not range_ok:
    st.warning("Corrigez la période de réconciliation (date début ≤ date fin) avant de lancer.")
    st.stop()

st.sidebar.markdown("---")
if already:
    if st.sidebar.button("🔄 Relancer", type="primary", use_container_width=True, key="rerun_btn"):
        st.session_state["already_processed"] = False
        st.session_state.pop("excel_report_bytes", None)
        st.session_state.pop("excel_report_name", None)
        st.session_state.pop("reco_results", None)
        st.rerun()
    run_btn = False
else:
    run_btn = st.sidebar.button(
        "🚀 Lancer la réconciliation",
        type="primary",
        use_container_width=True,
        key="run_sidebar",
    )
    st.markdown(
        '<p style="color:#C5DCFF;font-weight:500;text-shadow:0 1px 3px rgba(0,0,0,0.45);">'
        '👈 Cliquez sur <strong style="color:#FFFFFF;">Lancer la réconciliation</strong> '
        'dans la barre latérale pour démarrer.</p>',
        unsafe_allow_html=True,
    )


def _run_processor():
    processor = get_processor(
        reco_type=reco_type,
        partner=partner,
        data_file=data_file,
        partner_file=partenaire_file,
        reco_start=reco_start,
        reco_end=reco_end,
    )
    processor.process()


if run_btn:
    st.session_state["already_processed"] = True
    st.session_state.pop("excel_report_bytes", None)
    st.session_state.pop("excel_report_name", None)
    with st.spinner(
        f"Traitement en cours… ({reco_type} / {partner}) — "
        f"Période : {reco_start.strftime('%d/%m/%Y')} → {reco_end.strftime('%d/%m/%Y')}"
    ):
        try:
            _run_processor()
        except ValueError as e:
            st.error(f"❌ Configuration non reconnue : {e}")
            st.info(
                "Vérifiez que le couple **Type de réconciliation + Partenaire** "
                "est bien supporté par l'application."
            )
            st.session_state["already_processed"] = False
        except Exception as e:
            st.error(f"❌ Erreur de traitement : {e}")
            with st.expander("Détails techniques"):
                st.code(traceback.format_exc())
            st.session_state["already_processed"] = False

elif already:
    try:
        _run_processor()
    except Exception as e:
        st.error(f"❌ Erreur de traitement : {e}")
        with st.expander("Détails techniques"):
            st.code(traceback.format_exc())
        st.session_state["already_processed"] = False

st.markdown("---")
st.markdown("""
<div class="pmt-footer">
    <p>📊 <strong>APPLICATION Reconciliation V4</strong> · PayMeTrust</p>
    <p>🔄 Fichiers jusqu'à 2 GB · 📥© 2026 PayMeTrust. Tous droits réservés.</p>
    <p style="font-size: 0.8rem; margin-top: 8px;">
        Support : revenu.assurancepmt@paymetrust.net
    </p>
</div>
""", unsafe_allow_html=True)
