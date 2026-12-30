
import streamlit as st
import pandas as pd
import uuid
import html

from io import BytesIO
from datetime import date
from copy import deepcopy

from modules.blockchain import Blockchain
from modules.database import (
    initialize_database,
    save_block,
    load_blocks,
    get_block_count,
    create_program,
    get_programs,
    get_user_count,
    get_users,
    create_user,
    authenticate_user,
    audit_block_storage
)
from modules.transactions import (
    record_transaction,
    get_program_summary
)


# ==================================================
# KONFIGURASI APLIKASI
# ==================================================

st.set_page_config(
    page_title="DonasiChain",
    page_icon="🔗",
    layout="wide"
)



st.markdown("""
<style>

/* ===== GLOBAL ===== */

[data-testid="stAppViewContainer"] {
    background: #F4F7FB;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* ===== SIDEBAR ===== */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #142B45 0%,
        #1B405C 100%
    );
}

[data-testid="stSidebar"] * {
    color: #F1F5F9 !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B9C9D8 !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15);
}

/* Sidebar navigation */

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.05);
    padding: 9px 12px;
    border-radius: 9px;
    margin-bottom: 5px;
    transition: 0.2s;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.13);
}

/* ===== HEADER ===== */

.hero {
    background: linear-gradient(
        120deg,
        #142B45,
        #117C78
    );
    padding: 27px 30px;
    border-radius: 17px;
    margin-bottom: 25px;
    box-shadow: 0 5px 18px rgba(20,43,69,0.12);
}

.hero .eyebrow {
    color: #BCE9DF;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 5px;
}

.hero h1 {
    color: white;
    font-size: 32px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #D9EFEB;
    margin: 6px 0 0 0;
    font-size: 15px;
}

/* ===== DASHBOARD METRICS ===== */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 15px;
    padding: 19px;
    min-height: 115px;
    box-shadow: 0 3px 12px rgba(20,43,69,0.045);
}

div[data-testid="stMetricLabel"] p {
    color: #64748B;
    font-size: 13px;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #142B45;
    font-weight: 750;
}

/* ===== BUTTONS ===== */

.stButton > button,
div[data-testid="stFormSubmitButton"] button {
    background: #117C78;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 650;
    min-height: 42px;
    transition: 0.2s;
}

.stButton > button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: #0D625F;
    color: white;
    border: none;
}

/* ===== INPUTS ===== */

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea {
    border-radius: 8px;
}

/* ===== CONTAINERS ===== */

[data-testid="stExpander"] {
    background: white;
    border: 1px solid #E3EAF1;
    border-radius: 12px;
}

div[data-testid="stAlert"] {
    border-radius: 11px;
}

/* ===== TABLES ===== */

[data-testid="stDataFrame"] {
    border: 1px solid #E3EAF1;
    border-radius: 11px;
    overflow: hidden;
}

/* ===== SECTION HEADINGS ===== */

h2, h3 {
    color: #142B45;
    font-weight: 700;
}

hr {
    border-color: #E2E8F0;
}



/* ===== KARTU NOMINAL PROGRAM DONASI ===== */
.program-stat-card {
    background: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 15px;
    padding: 20px 16px;
    min-width: 0;
    min-height: 125px;
    box-shadow: 0 3px 12px rgba(20,43,69,0.045);
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 12px;
    overflow: hidden;
}

.program-stat-label {
    color: #64748B;
    font-size: 14px;
    font-weight: 600;
}

.program-stat-value {
    color: #142B45;
    font-size: clamp(18px, 1.7vw, 27px);
    font-weight: 800;
    line-height: 1.3;
    letter-spacing: -0.5px;
    overflow-wrap: anywhere;
    word-break: normal;
}



/* ===== DASHBOARD SUMMARY CARDS ===== */
.dashboard-stat-card {
    background: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 16px;
    padding: 19px 18px;
    min-width: 0;
    min-height: 128px;
    box-shadow: 0 5px 18px rgba(20,43,69,0.055);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 15px;
    overflow: visible;
}

.dashboard-stat-label {
    color: #64748B;
    font-size: 13px;
    font-weight: 650;
    letter-spacing: .2px;
}

.dashboard-stat-value {
    color: #142B45;
    font-size: clamp(17px, 1.45vw, 24px);
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: -0.35px;
    white-space: normal;
    overflow-wrap: anywhere;
    word-break: normal;
}

.dashboard-stat-note {
    color: #94A3B8;
    font-size: 11px;
    line-height: 1.35;
}

/* ===== MODERN SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102A43 0%, #173B56 58%, #1B4B61 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.35rem;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 5px 20px 5px;
    border-bottom: 1px solid rgba(226,239,248,0.15);
    margin-bottom: 18px;
}

.sidebar-brand-mark {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    background: linear-gradient(135deg, #1BA69A, #2DD4BF);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 850;
    box-shadow: 0 6px 16px rgba(20,184,166,0.22);
}

.sidebar-brand-title {
    color: #FFFFFF;
    font-size: 21px;
    font-weight: 800;
    line-height: 1.15;
}

.sidebar-brand-subtitle {
    color: #AFC6D7;
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 1.35px;
    margin-top: 4px;
}

.sidebar-section-label {
    color: #91B3C8;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.7px;
    text-transform: uppercase;
    margin: 17px 0 9px 3px;
}

.sidebar-user-card {
    background: rgba(255,255,255,0.075);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 13px;
    padding: 12px 13px;
    margin: 8px 0 15px 0;
}

.sidebar-user-name {
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 750;
}

.sidebar-user-role {
    color: #AFC6D7;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 4px;
}

/* Navigation buttons: no old radio circles */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    width: 100%;
    min-height: 43px;
    display: flex;
    justify-content: flex-start;
    align-items: center;
    text-align: left;
    padding: 0.65rem 0.9rem;
    margin: 3px 0;
    border-radius: 11px;
    border: 1px solid rgba(226,239,248,0.07);
    background: rgba(255,255,255,0.045);
    color: #DCEAF3;
    font-weight: 620;
    font-size: 13px;
    transition: background .18s ease, border .18s ease, transform .18s ease;
}

[data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
    background: rgba(255,255,255,0.12);
    border-color: rgba(148,210,210,0.28);
    color: #FFFFFF;
    transform: translateX(2px);
}

[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(105deg, #0F8D83, #13A89A);
    border: 1px solid rgba(135,239,224,0.34);
    color: #FFFFFF;
    box-shadow: 0 5px 13px rgba(8,145,132,0.20);
}

[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"]:hover,
[data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(105deg, #0D7D75, #0F958B);
    color: #FFFFFF;
}

/* Mode selector buttons */
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stButton"] > button {
    justify-content: center;
    padding-left: .45rem;
    padding-right: .45rem;
}

/* Sidebar captions and dividers */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B7CAD8;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(226,239,248,0.14);
}

/* Main content responsiveness */
@media (max-width: 900px) {
    .dashboard-stat-card {
        min-height: 112px;
        padding: 16px 14px;
    }
    .dashboard-stat-value {
        font-size: clamp(16px, 2.2vw, 21px);
    }
}




/* ===== FINANCE COMPARISON CHART ===== */
.finance-chart-card {
    background: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 14px;
    padding: 20px 20px 17px 20px;
    box-shadow: 0 3px 12px rgba(20,43,69,0.045);
}
.finance-chart-row + .finance-chart-row {
    margin-top: 23px;
}
.finance-chart-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 9px;
}
.finance-chart-label {
    color: #334155;
    font-size: 13px;
    font-weight: 700;
}
.finance-chart-amount {
    color: #142B45;
    font-size: 14px;
    font-weight: 800;
    white-space: nowrap;
}
.finance-chart-track {
    width: 100%;
    height: 19px;
    background: #EDF2F7;
    border-radius: 999px;
    overflow: hidden;
}
.finance-chart-fill {
    height: 100%;
    min-width: 0;
    border-radius: 999px;
    transition: width .25s ease;
}
.donation-history-panel {
    background: #FFFFFF;
    border: 1px solid #E3EAF1;
    border-radius: 14px;
    padding: 18px;
    margin-top: 24px;
}

/* ===== SEPARATED DONATION / DISBURSEMENT PAGES ===== */
.tx-page-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    padding: 22px 24px;
    margin: 8px 0 22px 0;
    border-radius: 16px;
    border: 1px solid transparent;
}
.tx-page-banner.donation-banner {
    background: linear-gradient(112deg, #E7F7EF 0%, #F8FCF9 100%);
    border-color: #C8E9D7;
}
.tx-page-banner.disbursement-banner {
    background: linear-gradient(112deg, #FFF3DE 0%, #FFFCF6 100%);
    border-color: #F0D9AE;
}
.tx-banner-kicker {
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 1.5px;
    margin-bottom: 6px;
}
.donation-banner .tx-banner-kicker { color: #087F5B; }
.disbursement-banner .tx-banner-kicker { color: #9A6818; }
.tx-banner-title {
    color: #142B45;
    font-size: 25px;
    font-weight: 850;
    line-height: 1.2;
    margin: 0 0 6px 0;
}
.tx-banner-description {
    color: #53677B;
    font-size: 13px;
    line-height: 1.55;
    margin: 0;
    max-width: 720px;
}
.tx-banner-chip {
    flex-shrink: 0;
    padding: 8px 12px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 850;
    letter-spacing: .45px;
    white-space: nowrap;
}
.donation-banner .tx-banner-chip {
    color: #087F5B;
    background: #D4F1E2;
}
.disbursement-banner .tx-banner-chip {
    color: #94600F;
    background: #FBE8C1;
}
.tx-section-title {
    color: #142B45;
    font-size: 17px;
    font-weight: 800;
    margin: 0 0 4px 0;
}
.tx-section-caption {
    color: #718096;
    font-size: 12px;
    line-height: 1.45;
    margin: 0 0 12px 0;
}
.tx-panel-heading {
    padding: 3px 0 13px 0;
    margin-bottom: 8px;
    border-bottom: 1px solid #E8EEF3;
}
.tx-panel-heading.donation-heading { border-bottom: 2px solid #CBEBDD; }
.tx-panel-heading.disbursement-heading { border-bottom: 2px solid #F2DEB7; }
.tx-panel-label {
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 1.35px;
    margin-bottom: 5px;
}
.donation-heading .tx-panel-label { color: #087F5B; }
.disbursement-heading .tx-panel-label { color: #A66A12; }
.tx-balance-card {
    background: #FFF8EA;
    border: 1px solid #F1D9A9;
    border-left: 5px solid #D69A32;
    border-radius: 13px;
    padding: 15px 18px;
    margin: 12px 0 20px 0;
}
.tx-balance-label {
    color: #8B641E;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .55px;
}
.tx-balance-value {
    color: #80520C;
    font-size: clamp(22px, 2vw, 30px);
    font-weight: 850;
    line-height: 1.25;
    margin-top: 4px;
    overflow-wrap: anywhere;
}
.tx-help-note {
    border-radius: 10px;
    padding: 10px 13px;
    background: #F4F7FA;
    color: #5D7082;
    font-size: 12px;
    line-height: 1.5;
    margin: 12px 0 15px 0;
}
.tx-empty-space { height: 8px; }
@media (max-width: 700px) {
    .tx-page-banner {
        align-items: flex-start;
        flex-direction: column;
        padding: 18px;
    }
    .tx-banner-title { font-size: 22px; }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# INISIALISASI DATABASE DAN GENESIS BLOCK
# ==================================================

initialize_database()

if not load_blocks():
    initial_blockchain = Blockchain()
    save_block(initial_blockchain.get_chain()[0])


# ==================================================
# FUNGSI BANTUAN
# ==================================================

def rupiah(amount):
    """Mengubah angka menjadi format Rupiah."""

    return "Rp" + f"{amount:,.0f}".replace(",", ".")



def render_dashboard_card(label, value, note=""):
    """Menampilkan kartu ringkasan tanpa pemotongan angka."""
    st.markdown(
        f"""
        <div class="dashboard-stat-card">
            <div class="dashboard-stat-label">{label}</div>
            <div class="dashboard-stat-value">{value}</div>
            <div class="dashboard-stat-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_current_chain():
    """Memuat blockchain dari database."""

    chain_data = load_blocks()

    blockchain = Blockchain()
    blockchain.chain = chain_data

    return blockchain


def get_program_name(program_id, programs):
    for program in programs:
        if program["program_id"] == program_id:
            return program["program_name"]

    return program_id



def render_finance_comparison_chart(items):
    """Menampilkan perbandingan nominal dengan komponen bawaan Streamlit."""
    normalized_items = []
    for label, value in items:
        try:
            numeric_value = max(int(value or 0), 0)
        except (TypeError, ValueError):
            numeric_value = 0
        normalized_items.append((str(label), numeric_value))

    max_value = max((value for _, value in normalized_items), default=0)

    with st.container(border=True):
        if not normalized_items:
            st.info("Belum ada data keuangan untuk ditampilkan.")
            return

        for label, value in normalized_items:
            label_col, amount_col = st.columns([1.4, 1])
            with label_col:
                st.markdown(f"**{label}**")
            with amount_col:
                st.markdown(f"**{rupiah(value)}**")

            progress_value = (value / max_value) if max_value > 0 else 0.0
            st.progress(progress_value)


def calculate_dashboard():
    """Menghitung ringkasan seluruh transaksi."""

    chain = load_blocks()

    donations = sum(
        block["transaction"]["amount"]
        for block in chain
        if block["transaction"]["transaction_type"] == "DONATION"
    )

    disbursements = sum(
        block["transaction"]["amount"]
        for block in chain
        if block["transaction"]["transaction_type"] == "DISBURSEMENT"
    )

    return {
        "donations": donations,
        "disbursements": disbursements,
        "balance": donations - disbursements,
        "transactions": sum(
            1
            for block in chain
            if block["transaction"]["transaction_type"]
            in {"DONATION", "DISBURSEMENT"}
        ),
        "blocks": len(chain)
    }


# ==================================================
# TAMPILAN HEADER
# ==================================================


def show_header():

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">
            BLOCKCHAIN-POWERED DONATION PLATFORM
        </div>
        <h1>DonasiChain</h1>
        <p>
            Transparent Donation Management System
            | Secure Transaction Records
        </p>
    </div>
    """, unsafe_allow_html=True)


    st.divider()


# ==================================================
# DASHBOARD
# ==================================================


def dashboard_page():

    show_header()

    summary = calculate_dashboard()
    programs = get_programs()
    chain = load_blocks()

    # ==========================================
    # JUDUL DASHBOARD
    # ==========================================

    st.subheader("Ringkasan Dashboard")

    st.caption(
        "Pantau penerimaan donasi, penyaluran bantuan, "
        "dan integritas transaksi secara transparan."
    )

    # ==========================================
    # KARTU STATISTIK
    # ==========================================

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        render_dashboard_card(
            "TOTAL DONASI",
            rupiah(summary["donations"]),
            "Dana yang sudah diterima"
        )

    with col2:
        render_dashboard_card(
            "TOTAL PENYALURAN",
            rupiah(summary["disbursements"]),
            "Dana yang sudah disalurkan"
        )

    with col3:
        render_dashboard_card(
            "SALDO TERSEDIA",
            rupiah(summary["balance"]),
            "Dana yang belum disalurkan"
        )

    with col4:
        render_dashboard_card(
            "TOTAL TRANSAKSI",
            f'{summary["transactions"]:,}'.replace(",", "."),
            "Donasi dan penyaluran tercatat"
        )

    st.divider()

    # ==========================================
    # GRAFIK PERBANDINGAN
    # ==========================================

    st.subheader("Analisis Keuangan")

    left, right = st.columns(2)

    with left:

        st.markdown("**Perbandingan Penerimaan dan Penyaluran**")

        render_finance_comparison_chart([
            ("Donasi Masuk", summary["donations"]),
            ("Penyaluran Dana", summary["disbursements"])
        ])

        st.caption(
            "Panjang batang menunjukkan perbandingan dana masuk dan dana yang sudah disalurkan."
        )

    with right:

        st.markdown("**Ringkasan Saldo**")

        total_donation = summary["donations"]

        if total_donation > 0:

            donation_percentage = (
                summary["disbursements"] / total_donation
            ) * 100

            remaining_percentage = (
                summary["balance"] / total_donation
            ) * 100

            st.metric(
                "Persentase Dana Disalurkan",
                f"{donation_percentage:.1f}%"
            )

            st.progress(
                min(donation_percentage / 100, 1.0)
            )

            st.metric(
                "Persentase Saldo Tersisa",
                f"{remaining_percentage:.1f}%"
            )

            st.progress(
                min(remaining_percentage / 100, 1.0)
            )

        else:

            st.info(
                "Belum terdapat penerimaan donasi untuk dihitung."
            )

    st.divider()

    # ==========================================
    # RINGKASAN PROGRAM
    # ==========================================

    st.subheader("Program Donasi")

    if not programs:

        st.info(
            "Belum ada program donasi. "
            "Admin dapat membuat program melalui menu Program Donasi."
        )

    else:

        program_chart = []

        for program in programs:

            result = get_program_summary(
                program["program_id"]
            )

            program_chart.append({
                "Program": program["program_name"],
                "Donasi": result["total_donation"],
                "Penyaluran": result["total_disbursement"]
            })

        st.markdown("**Perbandingan Dana Setiap Program**")

        for item in program_chart:
            st.markdown(
                f"**{html.escape(item['Program'])}**"
            )
            render_finance_comparison_chart([
                ("Donasi Masuk", item["Donasi"]),
                ("Penyaluran Dana", item["Penyaluran"])
            ])

        st.markdown("**Progres Pengumpulan Dana**")

        for program in programs:

            result = get_program_summary(
                program["program_id"]
            )

            target = program["target_amount"]

            percentage = min(
                result["total_donation"] / target,
                1.0
            )

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(
                        f"**{program['program_name']}**"
                    )

                    st.caption(program["program_id"])

                with col2:

                    st.markdown(
                        f"**{percentage * 100:.1f}%**"
                    )

                st.progress(percentage)

                col1, col2, col3 = st.columns(3)

                col1.caption(
                    "Target"
                )

                col1.write(
                    rupiah(target)
                )

                col2.caption(
                    "Terkumpul"
                )

                col2.write(
                    rupiah(result["total_donation"])
                )

                col3.caption(
                    "Saldo"
                )

                col3.write(
                    rupiah(result["balance"])
                )

    st.divider()

    # ==========================================
    # STATUS BLOCKCHAIN
    # ==========================================

    st.subheader("Status Blockchain")

    blockchain = get_current_chain()

    valid, message = blockchain.validate_chain()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Jumlah Blok",
        len(chain)
    )

    col2.metric(
        "Jumlah Transaksi",
        summary["transactions"]
    )

    col3.metric(
        "Status Integritas",
        "VALID" if valid else "INVALID"
    )

    if valid:

        st.success(
            "Blockchain dalam kondisi valid. " + message
        )

    else:

        st.error(
            "Pemeriksaan blockchain menemukan ketidaksesuaian. "
            + message
        )

    # ==========================================
    # AKTIVITAS TERBARU
    # ==========================================

    st.divider()

    st.subheader("Aktivitas Transaksi Terbaru")

    recent_rows = []

    for block in reversed(chain):

        transaction = block["transaction"]

        if transaction["transaction_type"] not in {
            "DONATION",
            "DISBURSEMENT"
        }:
            continue

        recent_rows.append({
            "Tanggal": str(block["timestamp"])[:10],
            "Jenis": (
                "Donasi"
                if transaction["transaction_type"] == "DONATION"
                else "Penyaluran"
            ),
            "Program": get_program_name(
                transaction["program_id"],
                programs
            ),
            "Nominal": rupiah(transaction["amount"]),
            "Pihak": transaction["counterparty_alias"],
            "Block": block["block_index"]
        })

        if len(recent_rows) == 8:
            break

    if recent_rows:

        recent_df = pd.DataFrame(recent_rows)

        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Belum ada aktivitas transaksi yang tercatat."
        )

    st.divider()

    st.caption(
        "DonasiChain | Transparent Donation Management System "
        "| Blockchain SHA-256"
    )



# ==================================================
# MANAJEMEN PROGRAM DONASI
# ==================================================

def programs_page(user):

    show_header()

    st.subheader("Program Donasi")
    st.caption("Informasi program penggalangan dana dan perkembangan donasi.")

    # ==========================================
    # FORMULIR TAMBAH PROGRAM
    # ==========================================

    if user and user["role"] == "ADMIN":

        form_version = st.session_state.get("program_form_version", 0)
        flash = st.session_state.pop("program_flash", None)

        if flash:
            st.success(flash)

        with st.expander("Tambah Program Donasi", expanded=False):

            with st.form(f"create_program_form_{form_version}"):

                program_name = st.text_input(
                    "Nama Program",
                    placeholder="Contoh: Bantuan Korban Bencana"
                )

                description = st.text_area(
                    "Deskripsi Program",
                    placeholder="Jelaskan tujuan dan sasaran program donasi."
                )

                target_amount = st.number_input(
                    "Target Dana (Rupiah)",
                    min_value=1,
                    value=10000000,
                    step=100000
                )

                start_date = st.date_input(
                    "Tanggal Mulai",
                    value=date.today()
                )

                use_end_date = st.checkbox("Gunakan tanggal berakhir")
                end_date = None

                if use_end_date:
                    end_date = st.date_input(
                        "Tanggal Berakhir",
                        value=date.today()
                    )

                submitted = st.form_submit_button(
                    "Simpan Program",
                    use_container_width=True
                )

            if submitted:
                try:
                    if not program_name.strip():
                        raise ValueError("Nama program wajib diisi.")

                    if end_date and end_date < start_date:
                        raise ValueError(
                            "Tanggal berakhir tidak boleh lebih awal dari tanggal mulai."
                        )

                    program_id = create_program(
                        program_name=program_name,
                        description=description,
                        target_amount=int(target_amount),
                        start_date=start_date.isoformat(),
                        end_date=end_date.isoformat() if end_date else None
                    )

                    st.session_state["program_form_version"] = form_version + 1
                    st.session_state["program_flash"] = (
                        f"Program berhasil dibuat. ID: {program_id}"
                    )
                    st.rerun()

                except Exception as error:
                    st.error(str(error))

    # ==========================================
    # DAFTAR PROGRAM
    # ==========================================

    programs = get_programs()

    if not programs:
        st.info("Belum ada program donasi.")
        return

    for program in programs:

        result = get_program_summary(program["program_id"])
        target = program["target_amount"]
        donation_total = result["total_donation"]
        disbursement_total = result["total_disbursement"]
        balance = result["balance"]
        percentage = min(donation_total / target, 1.0) if target > 0 else 0

        with st.container(border=True):

            st.markdown(f"### {program['program_name']}")

            if program.get("description"):
                st.write(program["description"])

            st.caption(f"ID Program: {program['program_id']}")

            col1, col2, col3 = st.columns(3, gap="medium")

            with col1:
                st.markdown(
                    f'<div class="program-stat-card"><div class="program-stat-label">Target Dana</div><div class="program-stat-value">{rupiah(target)}</div></div>',
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown(
                    f'<div class="program-stat-card"><div class="program-stat-label">Dana Terkumpul</div><div class="program-stat-value">{rupiah(donation_total)}</div></div>',
                    unsafe_allow_html=True
                )

            with col3:
                st.markdown(
                    f'<div class="program-stat-card"><div class="program-stat-label">Saldo Tersedia</div><div class="program-stat-value">{rupiah(balance)}</div></div>',
                    unsafe_allow_html=True
                )

            st.markdown("**Progres Pengumpulan Dana**")
            st.progress(percentage)

            detail_col1, detail_col2, detail_col3 = st.columns(3)
            detail_col1.caption(f"Terkumpul: {percentage * 100:.1f}%")
            detail_col2.caption(f"Penyaluran: {rupiah(disbursement_total)}")
            detail_col3.caption(f"Status: {program['status']}")


# ==================================================
# PENCATATAN DONASI
# ==================================================


def donation_page(user):

    show_header()

    st.markdown("""
    <div class="tx-page-banner donation-banner">
        <div>
            <div class="tx-banner-kicker">INCOMING FUNDS · DONATION</div>
            <div class="tx-banner-title">Penerimaan Donasi</div>
            <p class="tx-banner-description">
                Pilih program bencana atau bantuan untuk mencatat donasi.
                Riwayat di bawah formulir akan menampilkan donatur program yang dipilih.
            </p>
        </div>
        <div class="tx-banner-chip">ADMIN · DANA MASUK</div>
    </div>
    """, unsafe_allow_html=True)

    flash = st.session_state.pop("donation_flash", None)
    if flash:
        st.success(flash)

    # Form pencatatan hanya menggunakan program yang masih aktif.
    programs = [p for p in get_programs() if p["status"] == "ACTIVE"]

    if not programs:
        st.warning("Belum tersedia program aktif untuk menerima donasi.")
        return

    program_options = {
        f"{p['program_name']} ({p['program_id']})": p["program_id"]
        for p in programs
    }

    version = st.session_state.get("donation_form_version", 0)
    key_state = f"donation_idempotency_{user['user_id']}_{version}"
    if key_state not in st.session_state:
        st.session_state[key_state] = uuid.uuid4().hex
    submission_key = st.session_state[key_state]

    st.markdown(
        '<div class="tx-section-title">Pilih Program Donasi</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="tx-section-caption">Pilih program yang menerima dana. Formulir dan riwayat donasi akan mengikuti pilihan ini.</div>',
        unsafe_allow_html=True
    )

    selected_program = st.selectbox(
        "Program Donasi",
        list(program_options.keys()),
        key="donation_program_selection",
        label_visibility="collapsed"
    )
    program_id = program_options[selected_program]
    program_name = get_program_name(program_id, programs)

    st.markdown('<div class="tx-empty-space"></div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(f"""
        <div class="tx-panel-heading donation-heading">
            <div class="tx-panel-label">DONATION ENTRY</div>
            <div class="tx-section-title">Detail Penerimaan Donasi</div>
            <div class="tx-section-caption">
                Program: <b>{html.escape(program_name)}</b>. Lengkapi nominal dan informasi pendukung transaksi.
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form(f"donation_form_{version}"):
            amount = st.number_input(
                "Nominal Donasi (Rupiah)",
                min_value=0,
                value=0,
                step=10000,
                key=f"donation_amount_{version}"
            )

            alias = st.text_input(
                "Nama Samaran Donatur",
                placeholder="Contoh: Donatur-001",
                key=f"donation_alias_{version}"
            )

            description = st.text_area(
                "Keterangan Donasi",
                placeholder="Contoh: Donasi untuk bantuan kebutuhan pokok.",
                key=f"donation_description_{version}",
                height=100
            )

            st.markdown(
                '<div class="tx-help-note">Catat hanya dana yang benar-benar sudah diterima dan dikonfirmasi. Gunakan nama samaran, bukan data pribadi atau nomor rekening.</div>',
                unsafe_allow_html=True
            )

            submitted = st.form_submit_button(
                "＋  Simpan Donasi",
                use_container_width=True,
                type="primary"
            )

    if submitted:
        try:
            if amount <= 0:
                raise ValueError("Nominal donasi harus lebih dari nol.")

            block = record_transaction(
                {
                    "program_id": program_id,
                    "actor_id": user["user_id"],
                    "actor_role": user["role"],
                    "transaction_type": "DONATION",
                    "amount": int(amount),
                    "counterparty_alias": alias or "Donatur-Umum",
                    "description": description
                },
                idempotency_key=submission_key
            )

            st.session_state["donation_form_version"] = version + 1
            st.session_state["donation_flash"] = (
                "Donasi berhasil dicatat. ID transaksi: "
                f"{block['transaction']['transaction_id']}"
            )
            st.rerun()

        except Exception as error:
            st.error(str(error))

    # Riwayat hanya menampilkan donatur dari program yang sedang dipilih.
    st.divider()
    st.subheader(f"Riwayat Donasi Masuk — {program_name}")
    st.caption(
        "Daftar berikut hanya berisi donasi yang tercatat untuk program ini. "
        "Ganti pilihan program di atas untuk melihat daftar donatur program lain."
    )

    chain = load_blocks()
    donation_rows = []
    for block in chain:
        transaction = block["transaction"]
        if (
            transaction.get("transaction_type") == "DONATION"
            and transaction.get("program_id") == program_id
        ):
            donation_rows.append({
                "Tanggal": str(block["timestamp"])[:10],
                "Nama Donatur": transaction.get("counterparty_alias") or "Donatur-Umum",
                "Nominal (Rupiah)": rupiah(transaction["amount"]),
                "Keterangan": transaction.get("description", ""),
                "Blok": block["block_index"],
                "_amount": transaction["amount"]
            })

    total_donation = sum(row["_amount"] for row in donation_rows)
    metric_col, count_col = st.columns(2)
    with metric_col:
        st.metric("Total Donasi Program", rupiah(total_donation))
    with count_col:
        st.metric("Jumlah Donatur / Transaksi", len(donation_rows))

    if donation_rows:
        table_rows = [
            {key: value for key, value in row.items() if key != "_amount"}
            for row in reversed(donation_rows)
        ]
        donation_df = pd.DataFrame(table_rows)
        st.dataframe(
            donation_df,
            use_container_width=True,
            hide_index=True,
            height=min(360, 90 + 38 * len(donation_df)),
            column_config={
                "Tanggal": st.column_config.TextColumn("Tanggal", width="small"),
                "Nama Donatur": st.column_config.TextColumn("Nama Donatur", width="medium"),
                "Nominal (Rupiah)": st.column_config.TextColumn("Nominal Donasi", width="medium"),
                "Keterangan": st.column_config.TextColumn("Keterangan", width="large"),
                "Blok": st.column_config.NumberColumn("Blok", format="%d", width="small")
            }
        )
    else:
        st.info(f"Belum ada donasi yang tercatat untuk program {program_name}.")


# ==================================================
# PENYALURAN DANA
# ==================================================


def disbursement_page(user):

    show_header()

    st.markdown("""
    <div class="tx-page-banner disbursement-banner">
        <div>
            <div class="tx-banner-kicker">OUTGOING FUNDS · DISBURSEMENT</div>
            <div class="tx-banner-title">Penyaluran Dana</div>
            <p class="tx-banner-description">
                Pilih program bantuan untuk mencatat penyaluran dana.
                Saldo dan riwayat di bawah formulir akan mengikuti program yang dipilih.
            </p>
        </div>
        <div class="tx-banner-chip">PETUGAS · DANA KELUAR</div>
    </div>
    """, unsafe_allow_html=True)

    flash = st.session_state.pop("disbursement_flash", None)
    if flash:
        st.success(flash)

    programs = [p for p in get_programs() if p["status"] == "ACTIVE"]
    if not programs:
        st.warning("Belum ada program aktif untuk penyaluran dana.")
        return

    program_options = {
        f"{p['program_name']} ({p['program_id']})": p["program_id"]
        for p in programs
    }

    version = st.session_state.get("disbursement_form_version", 0)
    key_state = f"disbursement_idempotency_{user['user_id']}_{version}"
    if key_state not in st.session_state:
        st.session_state[key_state] = uuid.uuid4().hex
    submission_key = st.session_state[key_state]

    st.markdown('<div class="tx-section-title">Pilih Program Penyaluran</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="tx-section-caption">Pilih program tujuan penyaluran. Saldo, formulir, dan riwayat penyaluran akan mengikuti pilihan ini.</div>',
        unsafe_allow_html=True
    )

    selected_program = st.selectbox(
        "Program Penyaluran",
        list(program_options.keys()),
        key="disbursement_program_selection",
        label_visibility="collapsed"
    )

    program_id = program_options[selected_program]
    program_name = get_program_name(program_id, programs)
    current_summary = get_program_summary(program_id)
    current_balance = current_summary["balance"]

    st.markdown(
        f"""
        <div class="tx-balance-card">
            <div class="tx-balance-label">SALDO TERSEDIA · {html.escape(program_name).upper()}</div>
            <div class="tx-balance-value">{rupiah(current_balance)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown(f"""
        <div class="tx-panel-heading disbursement-heading">
            <div class="tx-panel-label">FUND DISBURSEMENT</div>
            <div class="tx-section-title">Detail Penyaluran Dana</div>
            <div class="tx-section-caption">
                Program: <b>{html.escape(program_name)}</b>. Pastikan jumlah dana dan informasi penerima sudah benar.
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form(f"disbursement_form_{version}"):
            amount = st.number_input(
                "Nominal Penyaluran (Rupiah)",
                min_value=0,
                max_value=max(current_balance, 0),
                value=0,
                step=10000,
                key=f"disbursement_amount_{version}"
            )

            recipient = st.text_input(
                "Kode Samaran Penerima",
                placeholder="Contoh: Penerima-001",
                key=f"disbursement_recipient_{version}"
            )

            description = st.text_area(
                "Keterangan Penyaluran",
                placeholder="Contoh: Penyaluran bantuan kebutuhan pokok.",
                key=f"disbursement_description_{version}",
                height=100
            )

            st.markdown(
                '<div class="tx-help-note">Catat penyaluran setelah bantuan benar-benar diserahkan. Jangan memasukkan nama lengkap, alamat, atau informasi pribadi penerima.</div>',
                unsafe_allow_html=True
            )

            submitted = st.form_submit_button(
                "↗  Simpan Penyaluran",
                use_container_width=True,
                type="primary"
            )

    if submitted:
        try:
            if amount <= 0:
                raise ValueError("Nominal penyaluran harus lebih dari nol.")

            block = record_transaction(
                {
                    "program_id": program_id,
                    "actor_id": user["user_id"],
                    "actor_role": user["role"],
                    "transaction_type": "DISBURSEMENT",
                    "amount": int(amount),
                    "counterparty_alias": recipient or "Penerima-Umum",
                    "description": description
                },
                idempotency_key=submission_key
            )

            st.session_state["disbursement_form_version"] = version + 1
            st.session_state["disbursement_flash"] = (
                "Penyaluran berhasil dicatat. ID transaksi: "
                f"{block['transaction']['transaction_id']}"
            )
            st.rerun()

        except Exception as error:
            st.error(str(error))

    # Riwayat hanya menampilkan penyaluran dari program yang sedang dipilih.
    st.divider()
    st.subheader(f"Riwayat Penyaluran Dana — {program_name}")
    st.caption(
        "Daftar berikut hanya berisi penyaluran yang tercatat untuk program ini. "
        "Ganti pilihan program di atas untuk melihat riwayat program lain."
    )

    chain = load_blocks()
    disbursement_rows = []
    for block in chain:
        transaction = block["transaction"]
        if (
            transaction.get("transaction_type") == "DISBURSEMENT"
            and transaction.get("program_id") == program_id
        ):
            disbursement_rows.append({
                "Tanggal": str(block["timestamp"])[:10],
                "Penerima": transaction.get("counterparty_alias") or "Penerima-Umum",
                "Nominal (Rupiah)": rupiah(transaction["amount"]),
                "Keterangan": transaction.get("description", ""),
                "Blok": block["block_index"],
                "_amount": transaction["amount"]
            })

    total_disbursement = sum(row["_amount"] for row in disbursement_rows)
    metric_col, count_col = st.columns(2)
    with metric_col:
        st.metric("Total Penyaluran Program", rupiah(total_disbursement))
    with count_col:
        st.metric("Jumlah Transaksi Penyaluran", len(disbursement_rows))

    if disbursement_rows:
        table_rows = [
            {key: value for key, value in row.items() if key != "_amount"}
            for row in reversed(disbursement_rows)
        ]
        disbursement_df = pd.DataFrame(table_rows)
        st.dataframe(
            disbursement_df,
            use_container_width=True,
            hide_index=True,
            height=min(360, 90 + 38 * len(disbursement_df)),
            column_config={
                "Tanggal": st.column_config.TextColumn("Tanggal", width="small"),
                "Penerima": st.column_config.TextColumn("Kode Penerima", width="medium"),
                "Nominal (Rupiah)": st.column_config.TextColumn("Nominal Penyaluran", width="medium"),
                "Keterangan": st.column_config.TextColumn("Keterangan", width="large"),
                "Blok": st.column_config.NumberColumn("Blok", format="%d", width="small")
            }
        )
    else:
        st.info(f"Belum ada penyaluran yang tercatat untuk program {program_name}.")


# ==================================================
# RIWAYAT TRANSAKSI
# ==================================================


def history_page():

    show_header()

    st.subheader("Riwayat Transaksi")
    st.caption(
        "Lihat, saring, dan unduh catatan penerimaan serta penyaluran dana."
    )

    programs = get_programs()
    chain = load_blocks()

    options = {"Semua Program": None}
    for program in programs:
        label = f"{program['program_name']} ({program['program_id']})"
        options[label] = program["program_id"]

    selected = st.selectbox(
        "Filter Program",
        list(options.keys()),
        key="history_program_filter"
    )
    selected_id = options[selected]

    display_rows = []
    export_rows = []

    for block in chain:
        transaction = block["transaction"]
        transaction_type = transaction["transaction_type"]

        if transaction_type not in {"DONATION", "DISBURSEMENT"}:
            continue

        if selected_id and transaction["program_id"] != selected_id:
            continue

        type_label = "Donasi" if transaction_type == "DONATION" else "Penyaluran"
        program_name = get_program_name(transaction["program_id"], programs)
        transaction_date = str(block["timestamp"])[:10]

        display_rows.append({
            "Tanggal": transaction_date,
            "Jenis Transaksi": type_label,
            "Program": program_name,
            "Nominal": rupiah(transaction["amount"]),
            "Pihak": transaction["counterparty_alias"],
            "Keterangan": transaction["description"],
            "Block": block["block_index"]
        })

        # Data Excel tetap menyimpan nominal sebagai angka agar dapat dihitung di Excel.
        export_rows.append({
            "ID Transaksi": transaction["transaction_id"],
            "Tanggal": transaction_date,
            "Jenis Transaksi": type_label,
            "ID Program": transaction["program_id"],
            "Nama Program": program_name,
            "Nominal (Rupiah)": transaction["amount"],
            "Donatur / Penerima": transaction["counterparty_alias"],
            "Keterangan": transaction["description"],
            "Nomor Blok": block["block_index"],
            "Previous Hash": block["previous_hash"],
            "Current Hash": block["current_hash"]
        })

    st.markdown("#### Daftar Transaksi")

    if display_rows:
        st.dataframe(
            display_rows,
            use_container_width=True,
            hide_index=True,
            height=440,
            column_config={
                "Tanggal": st.column_config.TextColumn("Tanggal", width="small"),
                "Jenis Transaksi": st.column_config.TextColumn("Jenis Transaksi", width="medium"),
                "Program": st.column_config.TextColumn("Program Donasi", width="large"),
                "Nominal": st.column_config.TextColumn("Nominal (Rupiah)", width="medium"),
                "Pihak": st.column_config.TextColumn("Donatur / Penerima", width="medium"),
                "Keterangan": st.column_config.TextColumn("Keterangan", width="large"),
                "Block": st.column_config.NumberColumn("Blok", format="%d", width="small")
            }
        )

        st.divider()
        st.markdown("#### Unduh Laporan")
        st.caption(
            "File Excel mengikuti filter program yang sedang dipilih. "
            "Nominal disimpan sebagai angka agar bisa dijumlahkan atau diolah kembali di Excel."
        )

        try:
            output = BytesIO()
            export_df = pd.DataFrame(export_rows)

            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                export_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Riwayat Transaksi"
                )

                # Sheet ringkasan untuk rekap sederhana.
                total_donation = sum(
                    row["Nominal (Rupiah)"]
                    for row in export_rows
                    if row["Jenis Transaksi"] == "Donasi"
                )
                total_disbursement = sum(
                    row["Nominal (Rupiah)"]
                    for row in export_rows
                    if row["Jenis Transaksi"] == "Penyaluran"
                )

                summary_df = pd.DataFrame([
                    {"Keterangan": "Filter Program", "Nilai": selected},
                    {"Keterangan": "Jumlah Transaksi", "Nilai": len(export_rows)},
                    {"Keterangan": "Total Donasi (Rupiah)", "Nilai": total_donation},
                    {"Keterangan": "Total Penyaluran (Rupiah)", "Nilai": total_disbursement},
                    {"Keterangan": "Saldo Bersih (Rupiah)", "Nilai": total_donation - total_disbursement}
                ])
                summary_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Ringkasan"
                )

                from openpyxl.styles import Font, PatternFill, Alignment
                from openpyxl.utils import get_column_letter

                for worksheet in writer.book.worksheets:
                    worksheet.freeze_panes = "A2"
                    worksheet.auto_filter.ref = worksheet.dimensions
                    for cell in worksheet[1]:
                        cell.fill = PatternFill(
                            fill_type="solid",
                            fgColor="142B45"
                        )
                        cell.font = Font(
                            color="FFFFFF",
                            bold=True
                        )
                        cell.alignment = Alignment(
                            horizontal="center",
                            vertical="center",
                            wrap_text=True
                        )
                    worksheet.row_dimensions[1].height = 30
                    for column_cells in worksheet.columns:
                        max_length = 0
                        column_index = column_cells[0].column
                        for cell in column_cells:
                            value = "" if cell.value is None else str(cell.value)
                            max_length = max(max_length, len(value))
                            cell.alignment = Alignment(
                                vertical="top",
                                wrap_text=True
                            )
                        worksheet.column_dimensions[
                            get_column_letter(column_index)
                        ].width = min(max(max_length + 3, 14), 48)

                    # Kolom nominal di sheet transaksi memakai format angka Rupiah.
                    if worksheet.title == "Riwayat Transaksi":
                        header_map = {
                            cell.value: cell.column
                            for cell in worksheet[1]
                        }
                        amount_col = header_map.get("Nominal (Rupiah)")
                        if amount_col:
                            for row_num in range(2, worksheet.max_row + 1):
                                worksheet.cell(row_num, amount_col).number_format = '"Rp" #,##0'

                    if worksheet.title == "Ringkasan":
                        for row_num in range(2, worksheet.max_row + 1):
                            label = worksheet.cell(row_num, 1).value
                            if label and "(Rupiah)" in label:
                                worksheet.cell(row_num, 2).number_format = '"Rp" #,##0'

            output.seek(0)
            file_suffix = date.today().strftime("%Y%m%d")
            st.download_button(
                label="Unduh Riwayat Transaksi (Excel)",
                data=output.getvalue(),
                file_name=f"DonasiChain_Riwayat_Transaksi_{file_suffix}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                type="primary"
            )

        except ImportError:
            st.error(
                "Fitur Excel memerlukan library openpyxl. "
                "Jalankan: pip install openpyxl"
            )
        except Exception as error:
            st.error(f"Laporan Excel gagal dibuat: {error}")

    else:
        st.info("Belum ada transaksi untuk filter yang dipilih.")


# ==================================================
# BLOCKCHAIN EXPLORER
# ==================================================

def blockchain_explorer_page():

    show_header()

    st.subheader("Blockchain Explorer")

    chain = load_blocks()

    st.write(
        f"Total blok dalam blockchain: **{len(chain)}**"
    )

    for block in reversed(chain):

        transaction = block["transaction"]

        title = (
            f"Block #{block['block_index']} — "
            f"{transaction['transaction_type']}"
        )

        with st.expander(title):

            st.write(
                "**Block Index:**",
                block["block_index"]
            )

            st.write(
                "**Tanggal:**",
                str(block["timestamp"])[:10]
            )

            public_transaction = {
                key: value
                for key, value in transaction.items()
                if key != "actor_id"
            }

            st.write("**Transaction Data:**")

            st.json(public_transaction)

            st.write("**Previous Hash:**")

            st.code(block["previous_hash"])

            st.write("**Current Hash:**")

            st.code(block["current_hash"])


# ==================================================
# VERIFIKASI BLOCKCHAIN
# ==================================================


def verification_page():

    show_header()

    st.subheader("Verifikasi Blockchain")

    blockchain = get_current_chain()

    # Pemeriksaan blockchain
    chain_status, chain_message = blockchain.validate_chain()

    # Pemeriksaan penyimpanan SQLite
    audit_status, audit_message = audit_block_storage()

    # Ringkasan hasil
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Jumlah Blok",
        len(blockchain.chain)
    )

    col2.metric(
        "Validasi Hash",
        "VALID" if chain_status else "INVALID"
    )

    col3.metric(
        "Audit Database",
        "VALID" if audit_status else "INVALID"
    )

    st.divider()

    st.markdown("### Hasil Pemeriksaan")

    if chain_status:
        st.success(
            "Validasi blockchain berhasil. " + chain_message
        )
    else:
        st.error(
            "Validasi blockchain gagal. " + chain_message
        )

    if audit_status:
        st.success(
            "Audit database berhasil. " + audit_message
        )
    else:
        st.error(
            "Audit database gagal. " + audit_message
        )

    st.divider()

    st.markdown("### Simulasi Manipulasi Data")

    st.write(
        "Simulasi ini mengubah salinan transaksi di memori "
        "untuk menunjukkan kemampuan blockchain dalam "
        "mendeteksi perubahan data."
    )

    st.caption(
        "Data database utama tidak akan diubah."
    )

    if st.button(
        "Jalankan Simulasi Manipulasi",
        use_container_width=True
    ):

        test_chain = deepcopy(blockchain.chain)

        target_block = next(
            (
                block for block in test_chain
                if block["transaction"]["transaction_type"]
                in {"DONATION", "DISBURSEMENT"}
            ),
            None
        )

        if target_block is None:

            st.info(
                "Belum tersedia transaksi untuk disimulasikan."
            )

        else:

            target_block["transaction"]["amount"] += 1

            test_blockchain = Blockchain()
            test_blockchain.chain = test_chain

            test_status, test_message = (
                test_blockchain.validate_chain()
            )

            if not test_status:

                st.error(
                    "Manipulasi data berhasil dideteksi!"
                )

                st.write(test_message)

            else:

                st.warning(
                    "Perubahan belum berhasil dideteksi."
                )


# ==================================================
# MANAJEMEN PENGGUNA
# ==================================================


def users_page():

    show_header()

    st.subheader("Manajemen Pengguna")

    st.caption(
        "Admin dapat membuat dan melihat akun petugas "
        "yang bertanggung jawab mencatat penyaluran dana."
    )

    flash = st.session_state.pop("petugas_flash", None)

    if flash:
        st.success(flash)

    version = st.session_state.get(
        "petugas_form_version", 0
    )

    with st.form(f"create_petugas_form_{version}"):

        full_name = st.text_input(
            "Nama Petugas",
            placeholder="Masukkan nama lengkap",
            key=f"petugas_name_{version}"
        )

        username = st.text_input(
            "Username",
            placeholder="Buat username",
            key=f"petugas_username_{version}"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimal 8 karakter",
            key=f"petugas_password_{version}"
        )

        confirm_password = st.text_input(
            "Konfirmasi Password",
            type="password",
            placeholder="Ulangi password",
            key=f"petugas_confirm_{version}"
        )

        submitted = st.form_submit_button(
            "Buat Akun Petugas",
            use_container_width=True
        )

    if submitted:

        try:

            if password != confirm_password:
                raise ValueError(
                    "Konfirmasi password tidak sesuai."
                )

            user_id = create_user(
                full_name=full_name,
                username=username,
                password=password,
                role="PETUGAS"
            )

            st.session_state["petugas_form_version"] = version + 1

            st.session_state["petugas_flash"] = (
                f"Akun petugas berhasil dibuat. ID: {user_id}"
            )

            st.rerun()

        except Exception as error:
            st.error(str(error))

    st.divider()

    st.subheader("Daftar Pengguna")

    users = get_users()

    if users:

        st.dataframe(
            users,
            use_container_width=True,
            hide_index=True,
            height=350,
            column_config={
                "user_id": st.column_config.TextColumn(
                    "ID Pengguna",
                    width="medium"
                ),
                "full_name": st.column_config.TextColumn(
                    "Nama Lengkap",
                    width="large"
                ),
                "username": st.column_config.TextColumn(
                    "Username",
                    width="medium"
                ),
                "role": st.column_config.TextColumn(
                    "Hak Akses",
                    width="medium"
                )
            }
        )

    else:
        st.info("Belum ada pengguna terdaftar.")



# ==================================================
# SETUP ADMIN PERTAMA
# ==================================================

def setup_admin_page():

    show_header()

    st.subheader("Pengaturan Awal DonasiChain")

    st.info(
        "Belum ada akun pengelola. Buat akun Admin pertama "
        "untuk mulai menggunakan aplikasi."
    )

    with st.form("initial_admin_form"):

        full_name = st.text_input("Nama Admin")

        username = st.text_input("Username Admin")

        password = st.text_input(
            "Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Konfirmasi Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Buat Akun Admin",
            use_container_width=True
        )

        if submitted:

            try:

                if password != confirm_password:
                    raise ValueError(
                        "Konfirmasi password tidak sesuai."
                    )

                user_id = create_user(
                    full_name=full_name,
                    username=username,
                    password=password,
                    role="ADMIN"
                )

                st.session_state.setup_message = (
                    f"Akun Admin berhasil dibuat dengan ID {user_id}. "
                    "Silakan masuk menggunakan akun tersebut."
                )

                st.rerun()

            except Exception as error:
                st.error(str(error))


# ==================================================
# LOGIN
# ==================================================

def login_page():

    show_header()

    if "setup_message" in st.session_state:
        st.success(st.session_state.pop("setup_message"))

    st.subheader("Login Pengelola")

    with st.form("login_form"):

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Masuk",
            use_container_width=True
        )

        if submitted:

            user = authenticate_user(
                username,
                password
            )

            if user:

                st.session_state.user = user

                st.success("Login berhasil.")

                st.rerun()

            else:

                st.error(
                    "Username atau password salah."
                )


# ==================================================
# PENGATURAN SESSION
# ==================================================

if "user" not in st.session_state:
    st.session_state.user = None


# ==================================================
# SIDEBAR NAVIGASI MODERN
# ==================================================

if "access_mode" not in st.session_state:
    st.session_state.access_mode = "Publik"

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Dashboard"


def sidebar_navigation_button(page_name, icon, key):
    """Tombol navigasi dengan penanda halaman aktif."""
    is_active = st.session_state.selected_page == page_name
    clicked = st.sidebar.button(
        f"{icon}   {page_name}",
        key=f"sidebar_nav_{key}",
        use_container_width=True,
        type="primary" if is_active else "secondary"
    )
    if clicked:
        st.session_state.selected_page = page_name
        st.rerun()


st.sidebar.markdown("""
<div class="sidebar-brand">
    <div class="sidebar-brand-mark">D</div>
    <div>
        <div class="sidebar-brand-title">DonasiChain</div>
        <div class="sidebar-brand-subtitle">TRANSPARENT DONATION LEDGER</div>
    </div>
</div>
""", unsafe_allow_html=True)


if st.session_state.user:

    user = st.session_state.user

    st.sidebar.markdown(f"""
    <div class="sidebar-user-card">
        <div class="sidebar-user-name">{user['full_name']}</div>
        <div class="sidebar-user-role">{user['role']} ACCOUNT</div>
    </div>
    """, unsafe_allow_html=True)

    if user["role"] == "ADMIN":
        pages = [
            ("Dashboard", "▦"),
            ("Program Donasi", "◇"),
            ("Catat Donasi", "+"),
            ("Riwayat Transaksi", "↻"),
            ("Blockchain Explorer", "▤"),
            ("Verifikasi Blockchain", "✓"),
            ("Manajemen Pengguna", "♙")
        ]
    else:
        pages = [
            ("Dashboard", "▦"),
            ("Program Donasi", "◇"),
            ("Penyaluran Dana", "↗"),
            ("Riwayat Transaksi", "↻"),
            ("Blockchain Explorer", "▤"),
            ("Verifikasi Blockchain", "✓")
        ]

    available_pages = [item[0] for item in pages]
    if st.session_state.selected_page not in available_pages:
        st.session_state.selected_page = "Dashboard"

    st.sidebar.markdown(
        '<div class="sidebar-section-label">Workspace</div>',
        unsafe_allow_html=True
    )

    for page_name, icon in pages:
        safe_key = page_name.lower().replace(" ", "_")
        sidebar_navigation_button(page_name, icon, safe_key)

    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    if st.sidebar.button(
        "↪   Keluar dari Akun",
        key="sidebar_logout",
        use_container_width=True,
        type="secondary"
    ):
        st.session_state.user = None
        st.session_state.access_mode = "Publik"
        st.session_state.selected_page = "Dashboard"
        st.rerun()

    selected_page = st.session_state.selected_page

else:

    st.sidebar.markdown(
        '<div class="sidebar-section-label">Mode Akses</div>',
        unsafe_allow_html=True
    )

    mode_col1, mode_col2 = st.sidebar.columns(2)

    with mode_col1:
        if st.button(
            "Publik",
            key="sidebar_mode_public",
            use_container_width=True,
            type="primary" if st.session_state.access_mode == "Publik" else "secondary"
        ):
            st.session_state.access_mode = "Publik"
            st.session_state.selected_page = "Dashboard"
            st.rerun()

    with mode_col2:
        if st.button(
            "Pengelola",
            key="sidebar_mode_manager",
            use_container_width=True,
            type="primary" if st.session_state.access_mode == "Pengelola" else "secondary"
        ):
            st.session_state.access_mode = "Pengelola"
            st.rerun()

    if st.session_state.access_mode == "Pengelola":
        if get_user_count() == 0:
            setup_admin_page()
        else:
            login_page()
        st.stop()

    pages = [
        ("Dashboard", "▦"),
        ("Program Donasi", "◇"),
        ("Riwayat Transaksi", "↻"),
        ("Blockchain Explorer", "▤"),
        ("Verifikasi Blockchain", "✓")
    ]

    available_pages = [item[0] for item in pages]
    if st.session_state.selected_page not in available_pages:
        st.session_state.selected_page = "Dashboard"

    st.sidebar.markdown(
        '<div class="sidebar-section-label">Explore</div>',
        unsafe_allow_html=True
    )

    for page_name, icon in pages:
        safe_key = page_name.lower().replace(" ", "_")
        sidebar_navigation_button(page_name, icon, safe_key)

    selected_page = st.session_state.selected_page
    user = None


# ==================================================
# ROUTING HALAMAN
# ==================================================

if selected_page == "Dashboard":

    dashboard_page()

elif selected_page == "Program Donasi":

    programs_page(user)

elif selected_page == "Catat Donasi":

    donation_page(user)

elif selected_page == "Penyaluran Dana":

    disbursement_page(user)

elif selected_page == "Riwayat Transaksi":

    history_page()

elif selected_page == "Blockchain Explorer":

    blockchain_explorer_page()

elif selected_page == "Verifikasi Blockchain":

    verification_page()

elif selected_page == "Manajemen Pengguna":

    users_page()
