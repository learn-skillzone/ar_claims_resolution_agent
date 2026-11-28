from datetime import datetime
import streamlit as st
from db.repository import load_claims_df
from ui.supplier_dispute import render_supplier_dispute_screen


def _is_current_month(iso_ts: str | None) -> bool:
    if not iso_ts:
        return False
    try:
        dt = datetime.fromisoformat(str(iso_ts))
        now = datetime.now()
        return dt.year == now.year and dt.month == now.month
    except ValueError:
        return str(iso_ts)[:7] == datetime.now().strftime("%Y-%m")


def render_supplier_portal() -> None:
    supplier_id = st.session_state.user_id
    supplier_name = st.session_state.user_name

    status_map = {
        "AUTO_APPROVED": "✅ Approved for Full Payment",
        "APPROVED_WITH_ADJUSTMENT": "⚖️ Partially Approved (Adjusted)",
        "DISCREPANCY_REVIEW": "⏳ Under AR Review (Adjustment Pending)",
        "DISPUTED_BY_SUPPLIER": "📩 Counter-Proof Under Review",
        "REJECTED": "❌ Rejected",
    }

    selected_claim_id = st.session_state.get("sup_selected_claim_id")
    if selected_claim_id:
        render_supplier_dispute_screen(
            claim_id=selected_claim_id,
            supplier_id=supplier_id,
            supplier_name=supplier_name,
            status_map=status_map,
        )
        return

    hdr_col, scope_col = st.columns([3, 1.2])
    with hdr_col:
        st.header(f"Supplier Dashboard — {supplier_name} (`{supplier_id}`)")
        st.caption(
            "Track monthly invoice processing, approvals, and open disputes, or click any dispute to investigate."
        )
    with scope_col:
        st.write("")
        kpi_scope = st.radio(
            "KPI Period:",
            ["This Month", "All Time"],
            horizontal=True,
            key="sup_kpi_scope",
        )

    df_all_claims = load_claims_df()
    supplier_claims = df_all_claims[df_all_claims["supplier_id"] == supplier_id].copy()

    if supplier_claims.empty:
        st.info(f"No invoices found for **{supplier_name}** (`{supplier_id}`).")
        return

    if kpi_scope == "This Month":
        metrics_df = supplier_claims[
            supplier_claims["created_at"].apply(_is_current_month)
        ].copy()
        period_label = datetime.now().strftime("%B %Y")
    else:
        metrics_df = supplier_claims.copy()
        period_label = "All Time"

    approved_statuses = {"AUTO_APPROVED", "APPROVED_WITH_ADJUSTMENT"}
    dispute_statuses = {"DISCREPANCY_REVIEW", "DISPUTED_BY_SUPPLIER"}

    processed_count = len(metrics_df)
    approved_count = int(metrics_df["status"].isin(approved_statuses).sum())
    in_dispute_count = int(metrics_df["status"].isin(dispute_statuses).sum())
    rejected_count = int((metrics_df["status"] == "REJECTED").sum())
    discrepancy_sum = float(
        (metrics_df["total_claimed_amount"] - metrics_df["total_approved_amount"])
        .clip(lower=0.0)
        .sum()
    )

    st.caption(f"Showing summary metrics for: **{period_label}**")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Invoices Processed", processed_count)
    k2.metric("Approved", approved_count)
    k3.metric("In Dispute", in_dispute_count)
    k4.metric("Rejected", rejected_count)
    k5.metric("Discrepancy Value", f"${discrepancy_sum:,.2f}")

    st.divider()

    discrepant_statuses = [
        "DISCREPANCY_REVIEW",
        "APPROVED_WITH_ADJUSTMENT",
        "DISPUTED_BY_SUPPLIER",
        "REJECTED",
    ]
    discrepant_claims = supplier_claims[
        (supplier_claims["total_claimed_amount"] > supplier_claims["total_approved_amount"])
        | (supplier_claims["status"].isin(dispute_statuses))
        | (supplier_claims["status"] == "REJECTED")
    ].copy()

    st.subheader(f"Discrepant & Actionable Invoices ({len(discrepant_claims)})")
    if discrepant_claims.empty:
        st.success(
            f"No discrepant invoices found for **{supplier_name}** (`{supplier_id}`). "
            "All your processed invoices are currently in good standing."
        )
    else:
        discrepant_claims["discrepancy_amount"] = (
            discrepant_claims["total_claimed_amount"]
            - discrepant_claims["total_approved_amount"]
        )
        discrepant_claims["friendly_status"] = discrepant_claims["status"].map(
            lambda s: status_map.get(s, s)
        )

        h_cols = st.columns([1.4, 1.2, 1.1, 1.1, 1.1, 1.8, 1.4])
        headers = [
            "Invoice #",
            "PO Ref",
            "Billed",
            "Approved",
            "Discrepancy",
            "Status",
            "Dispute Action",
        ]
        for col_box, title in zip(h_cols, headers):
            col_box.markdown(f"**{title}**")

        st.markdown("---")

        for _, row in discrepant_claims.iterrows():
            cid = row["claim_id"]
            r_cols = st.columns([1.4, 1.2, 1.1, 1.1, 1.1, 1.8, 1.4])
            r_cols[0].write(f"**{row['invoice_number']}**")
            r_cols[1].write(row["po_number"])
            r_cols[2].write(f"${float(row['total_claimed_amount']):,.2f}")
            r_cols[3].write(f"${float(row['total_approved_amount']):,.2f}")
            r_cols[4].write(f"${float(row['discrepancy_amount']):,.2f}")
            r_cols[5].write(row["friendly_status"])

            if r_cols[6].button(
                "🔍 Open Dispute →",
                key=f"sup_open_dispute_{cid}",
                type="primary",
                use_container_width=True,
            ):
                st.session_state.sup_selected_claim_id = cid
                st.rerun()

    st.divider()
    ledger_hdr, ledger_filter_col = st.columns([2.2, 2.3])
    with ledger_hdr:
        st.subheader("All Submitted Invoices")
    with ledger_filter_col:
        status_filter = st.radio(
            "Filter by Status:",
            ["All", "Disputed", "Approved", "Rejected"],
            horizontal=True,
            key="sup_ledger_status_filter",
        )

    filtered_claims = supplier_claims.copy()
    if status_filter == "Disputed":
        filtered_claims = filtered_claims[
            filtered_claims["status"].isin(dispute_statuses)
        ]
    elif status_filter == "Approved":
        filtered_claims = filtered_claims[
            filtered_claims["status"].isin(approved_statuses)
        ]
    elif status_filter == "Rejected":
        filtered_claims = filtered_claims[filtered_claims["status"] == "REJECTED"]

    if filtered_claims.empty:
        st.info(f"No submitted invoices match the **{status_filter}** filter.")
    else:
        ledger_df = filtered_claims[
            [
                "invoice_number",
                "po_number",
                "total_claimed_amount",
                "total_approved_amount",
                "status",
                "created_at",
            ]
        ].copy()
        ledger_df["status"] = ledger_df["status"].map(lambda s: status_map.get(s, s))
        ledger_df.columns = [
            "Invoice Number",
            "PO Reference",
            "Billed Amount ($)",
            "Approved Amount ($)",
            "Status",
            "Submitted Date",
        ]
        st.dataframe(ledger_df, use_container_width=True, hide_index=True)