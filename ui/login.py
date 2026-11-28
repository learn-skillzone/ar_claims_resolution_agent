import os
import streamlit as st
from db.repository import load_suppliers_map

LOGIN_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    code, pre, .mono-pill {
        font-family: 'JetBrains Mono', monospace !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 15%, rgba(13, 148, 136, 0.11), transparent 36%),
            radial-gradient(circle at 88% 82%, rgba(245, 158, 11, 0.10), transparent 38%),
            linear-gradient(180deg, #f8fafc 0%, #eef2f6 100%);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.2rem;
        max-width: 1200px;
    }

    .top-microbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(15, 23, 42, 0.1);
        border-radius: 14px;
        padding: 0.65rem 1.15rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.06);
    }

    .brand-mark {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        font-weight: 700;
        font-size: 0.98rem;
        color: #0f172a;
    }

    .brand-dot {
        width: 10px;
        height: 10px;
        border-radius: 999px;
        background: linear-gradient(135deg, #14b8a6, #f59e0b);
        box-shadow: 0 0 0 4px rgba(20, 184, 166, 0.18);
    }

    .status-chips {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }

    .chip-teal {
        background: rgba(13, 148, 136, 0.12);
        color: #0f766e;
        border: 1px solid rgba(13, 148, 136, 0.25);
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
    }

    .chip-amber {
        background: rgba(245, 158, 11, 0.14);
        color: #b45309;
        border: 1px solid rgba(245, 158, 11, 0.28);
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
    }

    .hero-card {
        background:
            radial-gradient(circle at 85% 15%, rgba(20, 184, 166, 0.24), transparent 45%),
            radial-gradient(circle at 15% 90%, rgba(245, 158, 11, 0.16), transparent 45%),
            linear-gradient(155deg, #070d19 0%, #0f172a 52%, #112a46 100%);
        color: #f8fafc;
        padding: 2.2rem 2.1rem;
        border-radius: 20px;
        box-shadow: 0 24px 44px -14px rgba(15, 23, 42, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.09);
    }

    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(20, 184, 166, 0.16);
        color: #5eead4;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        padding: 0.34rem 0.8rem;
        border-radius: 999px;
        border: 1px solid rgba(94, 234, 212, 0.3);
        margin-bottom: 1rem;
    }

    .hero-title {
        font-size: 1.95rem;
        font-weight: 800;
        line-height: 1.18;
        letter-spacing: -0.02em;
        margin-bottom: 0.75rem;
        color: #ffffff;
    }

    .hero-title span {
        background: linear-gradient(90deg, #5eead4, #fcd34d);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
        font-size: 0.94rem;
        line-height: 1.58;
        color: #cbd5e1;
        margin-bottom: 1.4rem;
    }

    .pipeline-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.55rem;
        margin-bottom: 1.45rem;
    }

    .pipe-step {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 12px;
        padding: 0.65rem 0.7rem;
        transition: transform 0.18s ease, border-color 0.18s ease;
    }

    .pipe-step:hover {
        transform: translateY(-2px);
        border-color: rgba(94, 234, 212, 0.45);
    }

    .pipe-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        color: #5eead4;
        font-weight: 600;
        margin-bottom: 0.15rem;
    }

    .pipe-name {
        font-size: 0.78rem;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.25;
    }

    .pipe-tag {
        font-size: 0.68rem;
        color: #94a3b8;
        margin-top: 0.2rem;
    }

    .feature-item {
        display: flex;
        align-items: flex-start;
        gap: 0.85rem;
        margin-bottom: 0.9rem;
        background: rgba(255, 255, 255, 0.045);
        padding: 0.8rem 0.95rem;
        border-radius: 13px;
        border: 1px solid rgba(255, 255, 255, 0.07);
        transition: all 0.18s ease;
    }

    .feature-item:hover {
        background: rgba(255, 255, 255, 0.08);
        border-color: rgba(252, 211, 77, 0.35);
        transform: translateX(3px);
    }

    .feature-icon {
        font-size: 1.15rem;
        line-height: 1.25;
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 0.42rem 0.52rem;
    }

    .feature-title {
        font-weight: 700;
        font-size: 0.9rem;
        color: #f8fafc;
        margin-bottom: 0.12rem;
    }

    .feature-desc {
        font-size: 0.8rem;
        color: #94a3b8;
        line-height: 1.4;
    }

    .hero-footer {
        margin-top: 1.25rem;
        padding-top: 0.9rem;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
        font-size: 0.78rem;
        color: #94a3b8;
        display: flex;
        justify-content: space-between;
        gap: 0.5rem;
        flex-wrap: wrap;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 18px !important;
        box-shadow: 0 18px 36px -14px rgba(15, 23, 42, 0.14) !important;
    }

    .login-card-top {
        height: 5px;
        background: linear-gradient(90deg, #0d9488 0%, #0284c7 55%, #f59e0b 100%);
        border-radius: 999px;
        margin-bottom: 1.05rem;
    }

    .login-header h2 {
        margin: 0;
        font-size: 1.6rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #0f172a !important;
    }

    .login-sub {
        color: #475569 !important;
        font-size: 0.9rem;
        margin-top: 0.25rem;
        margin-bottom: 1rem;
    }

    .persona-panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-bottom: none;
        border-radius: 12px 12px 0 0;
        padding: 0.55rem 0.85rem;
        margin-top: 0.25rem;
    }

    .persona-panel-title {
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #0f172a !important;
    }

    .persona-active-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        color: #0f766e !important;
        background: #ccfbf1;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        border: 1px solid #5eead4;
    }

    .persona-active-tag.supplier {
        color: #b45309 !important;
        background: #fef3c7;
        border-color: #fcd34d;
    }

    div[data-testid="stWidgetLabel"] label,
    div[data-testid="stWidgetLabel"] p,
    .stRadio > label,
    .stRadio > label p,
    .stSelectbox > label,
    .stSelectbox > label p,
    .stTextInput > label,
    .stTextInput > label p {
        color: #0f172a !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        opacity: 1 !important;
    }

    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex;
        gap: 0.6rem;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-top: none;
        border-radius: 0 0 12px 12px;
        padding: 0.65rem 0.75rem;
    }

    div[data-testid="stRadio"] div[role="radiogroup"] label {
        flex: 1;
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 10px !important;
        padding: 0.55rem 0.75rem !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: all 0.15s ease !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
        border-color: #0d9488 !important;
        background: #f0fdfa !important;
    }

    div[data-testid="stRadio"] div[role="radiogroup"] label p,
    div[data-testid="stRadio"] div[role="radiogroup"] label span {
        color: #0f172a !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        opacity: 1 !important;
    }

    .role-context-box {
        background: #f0fdfa;
        border: 1px solid #99f6e4;
        border-left: 4px solid #0d9488;
        padding: 0.78rem 0.95rem;
        border-radius: 10px;
        margin: 0.75rem 0 1rem 0;
        font-size: 0.85rem;
        color: #1e293b !important;
        line-height: 1.48;
    }

    .role-context-box strong {
        color: #0f172a !important;
    }

    .role-context-box.supplier-mode {
        background: #fffbeb;
        border-color: #fde68a;
        border-left-color: #d97706;
    }

    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #0f172a 0%, #0f766e 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 11px !important;
        padding: 0.65rem 1rem !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        box-shadow: 0 10px 20px -8px rgba(15, 118, 110, 0.55) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }

    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 14px 24px -8px rgba(15, 118, 110, 0.68) !important;
    }
</style>
"""

AGENT_PROFILES = {
    "AR-AGENT-01": "AR Claims Specialist",
    "AR-AGENT-02": "Senior Dispute Analyst",
    "AR-LEAD-01": "AR Operations Lead",
}


def render_login_screen() -> None:
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)

    is_mock = os.getenv("USE_MOCK_LLM", "true").strip().lower() == "true"
    engine_badge = (
        "Offline Mock Engine"
        if is_mock
        else f"Live LLM · {os.getenv('LLM_MODEL', 'gpt-4o-mini')}"
    )

    st.markdown(
        f"""
        <div class="top-microbar">
            <div class="brand-mark">
                <span class="brand-dot"></span>
                <span>AR Claims AI Studio</span>
            </div>
            <div class="status-chips">
                <span class="chip-teal">{engine_badge}</span>
                <span class="chip-amber">Interactive Sandbox</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_hero, _, right_login = st.columns([1.24, 0.06, 1])

    with left_hero:
        st.markdown(
            """
            <div class="hero-card">
                <div class="hero-badge">✦ Multi-Agent AR Reconciliation</div>
                <div class="hero-title">Turn Invoice Variances Into <span>Clear Resolutions</span></div>
                <div class="hero-subtitle">
                    Automate 3-way ERP matching across invoices, purchase orders, and warehouse receipts—backed by contract clause retrieval, AI dispute Q&amp;A, and an auditable resolution trail.
                </div>
                <div class="pipeline-strip">
                    <div class="pipe-step">
                        <div class="pipe-num">01 · INGEST</div>
                        <div class="pipe-name">Doc &amp; OCR</div>
                        <div class="pipe-tag">XML · EDI · PDF · PNG</div>
                    </div>
                    <div class="pipe-step">
                        <div class="pipe-num">02 · MATCH</div>
                        <div class="pipe-name">3-Way ERP</div>
                        <div class="pipe-tag">PO · GRN · Price</div>
                    </div>
                    <div class="pipe-step">
                        <div class="pipe-num">03 · POLICY</div>
                        <div class="pipe-name">Contract RAG</div>
                        <div class="pipe-tag">ChromaDB Clauses</div>
                    </div>
                    <div class="pipe-step">
                        <div class="pipe-num">04 · RESOLVE</div>
                        <div class="pipe-name">AI &amp; Audit</div>
                        <div class="pipe-tag">Q&amp;A · Thread · HITL</div>
                    </div>
                </div>
                <div class="feature-item">
                    <div class="feature-icon">⚡</div>
                    <div>
                        <div class="feature-title">Straight-Through Processing &amp; 3-Way Match</div>
                        <div class="feature-desc">Auto-approves clean invoices and isolates quantity, pricing, or SKU variances against ERP records.</div>
                    </div>
                </div>
                <div class="feature-item">
                    <div class="feature-icon">⚖️</div>
                    <div>
                        <div class="feature-title">Contract-Grounded Adjustment Explanations</div>
                        <div class="feature-desc">Retrieves relevant supplier agreement terms and drafts plain-language notices for analyst sign-off.</div>
                    </div>
                </div>
                <div class="feature-item">
                    <div class="feature-icon">🤖</div>
                    <div>
                        <div class="feature-title">Tier-1 AI Dispute Assistant + Claim Audit Thread</div>
                        <div class="feature-desc">Answers supplier line-item questions on demand and logs counter-proof and AR replies per claim.</div>
                    </div>
                </div>
                <div class="hero-footer">
                    <span>🔒 Role-Based Access Control</span>
                    <span>📄 Audit-Ready Evidence Trail</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_login:
        with st.container(border=True):
            st.markdown(
                """
                <div class="login-card-top"></div>
                <div class="login-header">
                    <h2>Sign In to Workspace</h2>
                    <div class="login-sub">Choose your role to open the AR workbench or supplier portal.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            current_persona = st.session_state.get("login_persona_choice", "Claim Processing Agent")
            is_supplier_selected = current_persona == "Supplier"
            tag_class = "persona-active-tag supplier" if is_supplier_selected else "persona-active-tag"
            tag_label = "VENDOR VIEW" if is_supplier_selected else "INTERNAL AR"

            st.markdown(
                f"""
                <div class="persona-panel-header">
                    <span class="persona-panel-title">Workspace Persona</span>
                    <span class="{tag_class}">{tag_label}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            selected_role = st.radio(
                "Select Persona",
                ["Claim Processing Agent", "Supplier"],
                horizontal=True,
                key="login_persona_choice",
                label_visibility="collapsed",
            )

            if selected_role == "Claim Processing Agent":
                st.markdown(
                    '<div class="role-context-box"><strong>Claim Processing Agent:</strong> Monitor KPIs, upload and reconcile incoming invoices, review 3-way match evidence, reply on the claim audit thread, and approve or reject claims.</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="role-context-box supplier-mode"><strong>Supplier Portal:</strong> Track monthly invoice status, open disputed claims, chat with the AI Dispute Assistant, and upload supporting proof.</div>',
                    unsafe_allow_html=True,
                )

            with st.form("rbac_login_form", border=False):
                if selected_role == "Supplier":
                    suppliers_map = load_suppliers_map()
                    supplier_choices = [
                        f"{sid} — {sname}" for sid, sname in suppliers_map.items()
                    ]
                    chosen_supplier = st.selectbox("Supplier Organization", supplier_choices)
                    passcode = st.text_input(
                        "Portal Password",
                        type="password",
                        value="supplier123",
                        placeholder="Enter supplier password",
                    )
                else:
                    agent_choices = [
                        f"{aid} — {aname}" for aid, aname in AGENT_PROFILES.items()
                    ]
                    chosen_agent = st.selectbox("Claim Processing Agent", agent_choices)
                    passcode = st.text_input(
                        "Workspace Password",
                        type="password",
                        value="agent123",
                        placeholder="Enter agent password",
                    )

                st.write("")
                submitted = st.form_submit_button(
                    f"Enter {selected_role} Portal →",
                    type="primary",
                    use_container_width=True,
                )

                if submitted:
                    if not passcode.strip():
                        st.error("Please enter a password to continue.")
                    else:
                        st.session_state.authenticated = True
                        st.session_state.user_role = selected_role
                        if selected_role == "Supplier":
                            sid, sname = chosen_supplier.split(" — ", 1)
                            st.session_state.user_id = sid
                            st.session_state.user_name = sname
                        else:
                            aid, aname = chosen_agent.split(" — ", 1)
                            st.session_state.user_id = aid
                            st.session_state.user_name = aname
                        st.rerun()