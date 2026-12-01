import sys
from pathlib import Path

import streamlit as st
import pandas as pd

# Trouver la racine du projet
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Accéder au dossier src
sys.path.append(str(PROJECT_ROOT / "Src"))

from alert_manager import AlertManager


# Configuration de la page
st.set_page_config(
    page_title="CyberSOC AI Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ CyberSOC AI Dashboard")
st.caption("Network Threat Detection and Security Monitoring")

# Connexion à la base de données
db_path = PROJECT_ROOT / "Data" / "cybersoc_alerts.db"
alert_manager = AlertManager(db_path=db_path)


# Bouton d'actualisation
if st.button("🔄 Actualiser les alertes"):
    st.rerun()


# Récupérer les alertes
alerts = alert_manager.get_all_alerts()

if alerts:
    df = pd.DataFrame(alerts)

    # Convertir la date
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce", utc=True
    )

    # Métriques générales
    total_alerts = len(df)
    critical_alerts = (df["severity"] == "CRITICAL").sum()
    high_alerts = (df["severity"] == "HIGH").sum()
    investigating = (df["status"] == "INVESTIGATING").sum()

    st.subheader("Security Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Alerts", total_alerts)
    col2.metric("Critical Alerts", int(critical_alerts))
    col3.metric("High Alerts", int(high_alerts))
    col4.metric("Under Investigation", int(investigating))

    st.divider()

    # Graphique des types d'attaques
    st.subheader("Attack Distribution")

    attack_counts = df["attack_type"].value_counts()

    st.bar_chart(attack_counts)

    # Répartition des niveaux de gravité
    st.subheader("Severity Distribution")

    severity_counts = df["severity"].value_counts()

    st.bar_chart(severity_counts)

    st.divider()

    # Historique des alertes
    st.subheader("Alert History")

    # Filtres
    col1, col2 = st.columns(2)

    with col1:
        selected_severity = st.selectbox(
            "Filter by severity",
            ["ALL"] + sorted(df["severity"].dropna().unique().tolist())
        )

    with col2:
        selected_status = st.selectbox(
            "Filter by status",
            ["ALL"] + sorted(df["status"].dropna().unique().tolist())
        )

    filtered_df = df.copy()

    if selected_severity != "ALL":
        filtered_df = filtered_df[
            filtered_df["severity"] == selected_severity
        ]

    if selected_status != "ALL":
        filtered_df = filtered_df[
            filtered_df["status"] == selected_status
        ]

    display_columns = [
        "alert_id",
        "timestamp",
        "attack_type",
        "severity",
        "confidence",
        "status"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption(f"{len(filtered_df)} alert(s) displayed")

    st.divider()

    # Gestion du statut des alertes
    st.subheader("Alert Management")

    alert_options = {
        f"{row['attack_type']} | {row['severity']} | {row['alert_id'][:8]}":
        row["alert_id"]
        for _, row in df.iterrows()
    }

    selected_alert_label = st.selectbox(
        "Select an alert",
        list(alert_options.keys())
    )

    new_status = st.selectbox(
        "New status",
        ["NEW", "INVESTIGATING", "RESOLVED"]
    )

    if st.button("Update Alert Status"):
        selected_id = alert_options[selected_alert_label]

        success = alert_manager.update_status(
            selected_id,
            new_status
        )

        if success:
            st.success("Alert status updated successfully!")
            st.rerun()
        else:
            st.error("Alert not found.")

else:
    st.info(
        "No alerts available yet. "
        "Run the CyberSOC detection engine to generate alerts."
    )
