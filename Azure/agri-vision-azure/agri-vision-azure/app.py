"""AgriVision Azure — AI-Based Crop Disease Identification & Advisory System."""

from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import pandas as pd
import requests
import streamlit as st

from config import SAMPLES_DIR, get_config
from knowledge.disease_catalog import CROP_GROUPS, DISEASE_CATALOG
from knowledge.translations import t
from ml.sample_generator import SAMPLE_SPECS, ensure_sample_images
from services.database_service import AdvisoryDatabaseService
from services.demo_seed import seed_initial_demo_data
from services.inference_service import AnalysisOutput, DiseaseInferenceService
from services.storage_service import LeafStorageService
from utils.report_builder import build_pdf_advisory_report


st.set_page_config(
    page_title="AgriVision Azure | Crop Disease AI Advisory",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .hero-banner {
        background: linear-gradient(135deg, #0F5132 0%, #1B7A43 55%, #2E9B5B 100%);
        padding: 1.5rem 1.8rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(15, 81, 50, 0.16);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.35);
        padding: 0.22rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        margin-bottom: 0.55rem;
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0.1rem 0 0.35rem 0;
        line-height: 1.2;
    }
    .hero-desc {
        font-size: 0.96rem;
        opacity: 0.94;
        margin: 0;
        max-width: 820px;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #D9E8DD;
        border-left: 5px solid #1B7A43;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 2px 10px rgba(23, 42, 30, 0.04);
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #4D6B57;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #133A22;
        margin-top: 0.2rem;
    }
    .result-card {
        background: #FFFFFF;
        border: 1px solid #D2E4D7;
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 4px 16px rgba(23, 42, 30, 0.06);
        margin-bottom: 1rem;
    }
    .advisory-box {
        background: #FFFFFF;
        border: 1px solid #DCE8DF;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        height: 100%;
    }
    .pill-healthy {
        display: inline-block;
        background: #D1F2DF;
        color: #0D5C31;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.84rem;
    }
    .pill-disease {
        display: inline-block;
        background: #FDE8E4;
        color: #9E2A1C;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.84rem;
    }
    .pill-uncertain {
        display: inline-block;
        background: #FEF3C7;
        color: #92400E;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.84rem;
    }
    .azure-card {
        background: #FFFFFF;
        border: 1px solid #D5E3EE;
        border-top: 4px solid #0078D4;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 2px 8px rgba(0, 120, 212, 0.06);
    }
    .small-muted {
        color: #5C7264;
        font-size: 0.84rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def init_services() -> tuple[AdvisoryDatabaseService, LeafStorageService, DiseaseInferenceService]:
    config = get_config()
    db = AdvisoryDatabaseService(config)
    storage = LeafStorageService(config)
    inference = DiseaseInferenceService(config)
    seed_initial_demo_data(db, storage, inference)
    return db, storage, inference


config = get_config()
db, storage, inference_service = init_services()
ensure_sample_images(SAMPLES_DIR)


def _init_session_state() -> None:
    if "lang" not in st.session_state:
        st.session_state["lang"] = "en"
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "user_role" not in st.session_state:
        st.session_state["user_role"] = "farmer"
    if "confirm_logout" not in st.session_state:
        st.session_state["confirm_logout"] = False
    if "maximize_view" not in st.session_state:
        st.session_state["maximize_view"] = True
    if "font_scale" not in st.session_state:
        st.session_state["font_scale"] = 1.0
    if "farmer" not in st.session_state:
        st.session_state["farmer"] = {
            "farmer_id": "FRM-101",
            "full_name": "Ramesh Gowda",
            "village": "Mandya",
            "district": "Mandya",
            "preferred_crop": "Tomato",
        }
    if "last_analysis" not in st.session_state:
        st.session_state["last_analysis"] = None


_init_session_state()

st.markdown(
    f"""
    <style>
        html, body, [class*="css"] {{
            font-size: {st.session_state['font_scale']:.2f}rem !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def _render_login_page() -> None:
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-badge">☁️ Microsoft Azure AI + Streamlit · Secure Portal</div>
            <div class="hero-title">AgriVision Azure — Sign In</div>
            <p class="hero-desc">Sign in as a <b>Farmer</b> to scan crop leaves and view advisories, or as a <b>Pathologist (Admin)</b> to manage disease records and expert reviews.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, center_col, _ = st.columns([1, 1.6, 1])
    with center_col:
        tab_farmer, tab_pathologist = st.tabs(["🌾 Farmer Login", "🔬 Pathologist (Admin) Login"])
        with tab_farmer:
            farmers = db.list_farmers()
            farmer_ids = [f["farmer_id"] for f in farmers] + ["+ Register New Farmer"]
            picked = st.selectbox("Select Farmer ID", farmer_ids)
            if picked != "+ Register New Farmer":
                matched = next(f for f in farmers if f["farmer_id"] == picked)
                st.caption(f"Name: **{matched['full_name']}** · Village: **{matched['village']}**")
                pin = st.text_input("PIN (Demo: 1234)", value="1234", type="password", key="farmer_pin")
                if st.button("Sign In as Farmer", type="primary", use_container_width=True):
                    if pin.strip():
                        st.session_state["farmer"] = matched
                        st.session_state["user_role"] = "farmer"
                        st.session_state["authenticated"] = True
                        st.session_state["confirm_logout"] = False
                        st.rerun()
            else:
                with st.form("register_farmer_login"):
                    new_fid = st.text_input("New Farmer ID", value="FRM-104")
                    new_name = st.text_input("Full Name", value="")
                    new_village = st.text_input("Village / Taluk", value="Mysuru")
                    new_district = st.text_input("District", value="Mysuru")
                    new_crop = st.selectbox("Primary Crop", list(CROP_GROUPS.keys()))
                    new_pin = st.text_input("Create PIN", value="1234", type="password")
                    if st.form_submit_button("Register & Sign In", type="primary", use_container_width=True):
                        profile = db.authenticate_or_register_farmer(
                            farmer_id=new_fid,
                            full_name=new_name or "Farmer User",
                            village=new_village,
                            district=new_district,
                            preferred_crop=new_crop,
                            pin=new_pin or "1234",
                        )
                        st.session_state["farmer"] = profile
                        st.session_state["user_role"] = "farmer"
                        st.session_state["authenticated"] = True
                        st.session_state["confirm_logout"] = False
                        st.rerun()

        with tab_pathologist:
            st.caption("Pathologist (Admin) accounts can register new crop diseases and review expert tickets.")
            path_name = st.text_input("Pathologist Name", value="Dr. Kavitha Rao (Plant Pathologist)")
            path_pin = st.text_input("Admin Passcode (Demo: admin123)", value="admin123", type="password", key="path_pin")
            if st.button("Sign In as Pathologist (Admin)", type="primary", use_container_width=True):
                if path_pin == "admin123":
                    st.session_state["farmer"] = {
                        "farmer_id": "PATH-01",
                        "full_name": path_name.strip() or "Dr. Kavitha Rao",
                        "village": "KVK Research Station",
                        "district": "Bengaluru",
                        "preferred_crop": "Tomato",
                    }
                    st.session_state["user_role"] = "pathologist"
                    st.session_state["authenticated"] = True
                    st.session_state["confirm_logout"] = False
                    st.rerun()
                else:
                    st.error("Invalid Pathologist passcode. Use 'admin123' for demo.")


if not st.session_state["authenticated"]:
    _render_login_page()
    st.stop()

# ---------------------------------------------------------------------------
# Sidebar: Language, Navigation, Farmer Profile & Cloud Status
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🌱 AgriVision Azure")
    lang_choice = st.radio(
        t(st.session_state["lang"], "language_label"),
        options=["en", "kn"],
        format_func=lambda x: "English" if x == "en" else "ಕನ್ನಡ (Kannada)",
        horizontal=True,
        key="lang_selector",
    )
    st.session_state["lang"] = lang_choice
    lang = lang_choice

    st.divider()
    nav_options = [
        ("diagnose", t(lang, "nav_diagnose")),
        ("history", t(lang, "nav_history")),
        ("dashboard", t(lang, "nav_dashboard")),
        ("expert", t(lang, "nav_expert")),
        ("azure", t(lang, "nav_azure")),
    ]
    selected_page = st.radio(
        t(lang, "nav_title"),
        options=[code for code, _ in nav_options],
        format_func=lambda code: dict(nav_options)[code],
    )

    st.divider()
    st.subheader(t(lang, "farmer_profile"))
    farmers = db.list_farmers()
    farmer_ids = [f["farmer_id"] for f in farmers] + ["+ New Farmer"]
    current_fid = st.session_state["farmer"]["farmer_id"]
    default_idx = farmer_ids.index(current_fid) if current_fid in farmer_ids else 0
    picked_id = st.selectbox(t(lang, "select_farmer"), farmer_ids, index=default_idx)

    if picked_id != "+ New Farmer":
        matched = next((f for f in farmers if f["farmer_id"] == picked_id), None)
        if matched and matched["farmer_id"] != st.session_state["farmer"]["farmer_id"]:
            st.session_state["farmer"] = matched
    else:
        with st.form("new_farmer_form"):
            new_fid = st.text_input(t(lang, "farmer_id_label"), value="FRM-104")
            new_name = st.text_input(t(lang, "farmer_name_label"), value="")
            new_village = st.text_input(t(lang, "village_label"), value="Mysuru")
            new_district = st.text_input(t(lang, "district_label"), value="Mysuru")
            new_crop = st.selectbox("Primary Crop", list(CROP_GROUPS.keys()))
            if st.form_submit_button(t(lang, "signin_btn"), use_container_width=True):
                profile = db.authenticate_or_register_farmer(
                    farmer_id=new_fid,
                    full_name=new_name or "Farmer User",
                    village=new_village,
                    district=new_district,
                    preferred_crop=new_crop,
                )
                st.session_state["farmer"] = profile
                st.success(f"Saved profile: {profile['farmer_id']}")
                st.rerun()

    active_farmer = st.session_state["farmer"]
    role_badge = "🔬 Pathologist (Admin)" if st.session_state["user_role"] == "pathologist" else "🌾 Farmer"
    st.info(
        f"**{role_badge}**\n\n{active_farmer['full_name']} (`{active_farmer['farmer_id']}`) · {active_farmer['village']}"
    )

    if not st.session_state["confirm_logout"]:
        if st.button(f"🚪 {t(lang, 'logout_btn')}", use_container_width=True):
            st.session_state["confirm_logout"] = True
            st.rerun()
    else:
        st.warning(t(lang, "logout_confirm"))
        c_out1, c_out2 = st.columns(2)
        if c_out1.button(t(lang, "confirm_btn"), type="primary", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["confirm_logout"] = False
            st.session_state["last_analysis"] = None
            st.rerun()
        if c_out2.button(t(lang, "cancel_btn"), use_container_width=True):
            st.session_state["confirm_logout"] = False
            st.rerun()

    st.divider()
    st.caption(t(lang, "cloud_status"))
    statuses = config.service_status()
    for svc_name, meta in statuses.items():
        dot = "🟢" if meta["configured"] else "🟡"
        st.caption(f"{dot} **{svc_name}**: {meta['backend']}")


# ---------------------------------------------------------------------------
# Hero Header
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-badge">☁️ {t(lang, 'hero_badge')} · Tomato · Potato · Corn (12 Classes)</div>
        <div class="hero-title">{t(lang, 'app_title')} — {t(lang, 'app_subtitle')}</div>
        <p class="hero-desc">{t(lang, 'hero_desc')}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def _render_diagnosis_page() -> None:
    hdr_col, min_col, max_col = st.columns([6, 0.6, 0.6])
    hdr_col.subheader(t(lang, "step1_header"))
    if min_col.button("−", help="Decrease font size & minimize", use_container_width=True):
        st.session_state["font_scale"] = max(0.85, round(st.session_state["font_scale"] - 0.10, 2))
        st.session_state["maximize_view"] = False
        st.rerun()
    if max_col.button("+", help="Increase font size & maximize", use_container_width=True):
        st.session_state["font_scale"] = min(1.45, round(st.session_state["font_scale"] + 0.10, 2))
        st.session_state["maximize_view"] = True
        st.rerun()

    col_left, col_right = st.columns([1.05, 1.35], gap="large")

    with col_left:
        crop_options = [t(lang, "crop_auto")] + list(CROP_GROUPS.keys())
        crop_selection = st.selectbox(t(lang, "crop_hint_label"), crop_options)
        crop_hint = None if crop_selection == t(lang, "crop_auto") else crop_selection

        input_source = st.radio(
            t(lang, "input_source"),
            ["upload", "url", "sample"],
            format_func=lambda k: t(lang, f"src_{k}"),
            horizontal=True,
        )

        image_bytes: bytes | None = None
        image_ext = "png"
        image_caption = ""

        if input_source == "upload":
            uploaded_file = st.file_uploader(
                t(lang, "upload_label"),
                type=["jpg", "jpeg", "png", "webp"],
            )
            if uploaded_file is not None:
                image_bytes = uploaded_file.getvalue()
                image_ext = Path(uploaded_file.name).suffix.lstrip(".") or "png"
                image_caption = uploaded_file.name
        elif input_source == "url":
            image_url = st.text_input(
                t(lang, "url_label"),
                placeholder="https://example.com/tomato-leaf.jpg",
            )
            if image_url.strip():
                try:
                    resp = requests.get(image_url.strip(), timeout=10)
                    resp.raise_for_status()
                    ctype = resp.headers.get("Content-Type", "")
                    if "image" not in ctype and not image_url.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                        st.error("The provided URL does not appear to point to an image.")
                    else:
                        image_bytes = resp.content
                        image_ext = "jpg"
                        image_caption = "Image from URL"
                except Exception as exc:
                    st.error(f"Could not fetch image from URL: {exc}")
        else:
            sample_choices = [s["label"] for s in SAMPLE_SPECS]
            selected_sample_label = st.selectbox(t(lang, "sample_label"), sample_choices)
            spec = next(s for s in SAMPLE_SPECS if s["label"] == selected_sample_label)
            sample_path = SAMPLES_DIR / spec["filename"]
            image_bytes = sample_path.read_bytes()
            image_ext = "png"
            image_caption = spec["label"]

        if image_bytes is not None:
            st.image(image_bytes, caption=image_caption, use_container_width=True)

        farmer_notes = st.text_area(
            t(lang, "notes_label"),
            placeholder=t(lang, "notes_placeholder"),
            height=80,
        )

        if image_bytes is not None:
            st.image(image_bytes, caption=image_caption, use_container_width=True)

        analyze_clicked = st.button(
            f"🔍 {t(lang, 'analyze_btn')}",
            type="primary",
            use_container_width=True,
            disabled=image_bytes is None,
        )

        if analyze_clicked and image_bytes is not None:
            with st.spinner("Running preprocessing, leaf segmentation, and AI classification..."):
                output: AnalysisOutput = inference_service.analyze(image_bytes, crop_hint=crop_hint)
                stored = storage.save_image(
                    image_bytes=image_bytes,
                    farmer_id=active_farmer["farmer_id"],
                    crop_hint=output.top_prediction.crop_name,
                    extension=image_ext,
                )
                quality_summary = (
                    "Suitable"
                    if output.preprocessed.quality.is_suitable
                    else " | ".join(output.preprocessed.quality.warnings)
                )
                record_id = db.save_analysis_record(
                    farmer_id=active_farmer["farmer_id"],
                    farmer_name=active_farmer["full_name"],
                    crop_name=output.top_prediction.crop_name,
                    disease_key=output.top_prediction.class_key,
                    disease_name=output.top_prediction.disease_name,
                    confidence=output.top_prediction.confidence,
                    status=output.status_code,
                    inference_source=output.inference_source,
                    blob_name=stored.blob_name,
                    local_image_path=stored.local_path,
                    cloud_image_url=stored.cloud_url,
                    top_predictions=[
                        {
                            "class_key": p.class_key,
                            "crop_name": p.crop_name,
                            "disease_name": p.disease_name,
                            "confidence": p.confidence,
                        }
                        for p in output.top_predictions
                    ],
                    quality_notes=quality_summary,
                    farmer_notes=farmer_notes,
                    is_demo=False,
                )
                st.session_state["last_analysis"] = {
                    "record_id": record_id,
                    "output": output,
                    "storage": stored,
                    "farmer_notes": farmer_notes,
                }
                st.success(f"Analysis saved (Record #{record_id}) via {stored.storage_backend}")

    with col_right:
        last = st.session_state.get("last_analysis")
        if last is None:
            st.markdown(
                """
                <div class="result-card">
                    <h4>🌿 Ready for Leaf Screening</h4>
                    <p class="small-muted">
                        Upload a photograph of a Tomato, Potato, or Corn leaf on the left—or pick one of the built-in sample leaves—and click <b>Analyze Leaf & Save Report</b>.
                    </p>
                    <ul>
                        <li><b>Step 1:</b> Automatic image quality & leaf-coverage check</li>
                        <li><b>Step 2:</b> 224×224 normalization & lesion highlight segmentation</li>
                        <li><b>Step 3:</b> 12-class AI disease classification (Azure ML / Local Vision)</li>
                        <li><b>Step 4:</b> Bilingual English & Kannada preventive advisory</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        output: AnalysisOutput = last["output"]
        top = output.top_prediction
        info = DISEASE_CATALOG[top.class_key]
        conf_pct = top.confidence * 100.0

        st.subheader(t(lang, "prediction_title"))

        if output.status_code == "healthy":
            pill_html = f'<span class="pill-healthy">✅ {t(lang, "status_healthy")}</span>'
        elif output.status_code == "uncertain":
            pill_html = f'<span class="pill-uncertain">⚠️ {t(lang, "status_uncertain")}</span>'
        else:
            pill_html = f'<span class="pill-disease">🔬 {t(lang, "status_detected")}</span>'

        crop_display = info.crop_kn if lang == "kn" else info.crop_en
        disease_display = info.disease_kn if lang == "kn" else info.disease_en
        pathogen_display = info.pathogen_type_kn if lang == "kn" else info.pathogen_type_en

        st.markdown(
            f"""
            <div class="result-card">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <div>{pill_html}</div>
                    <div class="small-muted"><b>{t(lang, 'source_label')}:</b> {output.inference_source}</div>
                </div>
                <h2 style="margin:0.65rem 0 0.2rem 0; color:#133A22;">{disease_display}</h2>
                <div class="small-muted" style="font-size:0.95rem;">
                    <b>{t(lang, 'crop_label')}:</b> {crop_display} &nbsp;|&nbsp;
                    <b>Pathogen:</b> {pathogen_display} (<i>{info.causal_agent}</i>) &nbsp;|&nbsp;
                    <b>Risk:</b> {info.severity_risk}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3 = st.columns(3)
        m1.metric(t(lang, "confidence_label"), f"{conf_pct:.1f}%")
        m2.metric(t(lang, "leaf_area"), f"{output.preprocessed.quality.plant_coverage * 100:.0f}%")
        m3.metric(t(lang, "resolution"), f"{output.preprocessed.quality.width}×{output.preprocessed.quality.height}")

        if output.confidence_band == "high":
            st.success(t(lang, "conf_high_msg"))
        elif output.confidence_band == "moderate":
            st.warning(t(lang, "conf_med_msg"))
        else:
            st.error(t(lang, "conf_low_msg"))

        if not output.preprocessed.quality.is_suitable:
            for warn in output.preprocessed.quality.warnings:
                st.warning(f"📷 {warn}")

        # Preprocessing & Lesion Highlight Visuals
        with st.expander(f"🧪 {t(lang, 'preprocessing_title')}", expanded=st.session_state["maximize_view"]):
            p1, p2, p3 = st.columns(3)
            p1.image(output.preprocessed.original_rgb, caption=t(lang, "orig_input"), use_container_width=True)
            p2.image(output.preprocessed.resized_rgb, caption=t(lang, "resized_input"), use_container_width=True)
            p3.image(output.preprocessed.lesion_overlay_rgb, caption=t(lang, "lesion_mask"), use_container_width=True)

            prob_df = pd.DataFrame(
                [
                    {
                        "Condition": f"{p.crop_name} — {p.disease_name}",
                        "Confidence (%)": round(p.confidence * 100.0, 2),
                    }
                    for p in output.top_predictions
                ]
            )
            chart = (
                alt.Chart(prob_df)
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, color="#1B7A43")
                .encode(
                    x=alt.X("Confidence (%):Q", scale=alt.Scale(domain=[0, 100])),
                    y=alt.Y("Condition:N", sort="-x", title=""),
                    tooltip=["Condition", "Confidence (%)"],
                )
                .properties(height=130, title=t(lang, "top_probs_title"))
            )
            st.altair_chart(chart, use_container_width=True)

        # Symptoms, Preventive Guidance, Field Sanitation
        st.markdown("---")
        a1, a2, a3 = st.columns(3, gap="medium")
        symptoms = info.symptoms_kn if lang == "kn" else info.symptoms_en
        prevention = info.prevention_kn if lang == "kn" else info.prevention_en
        sanitation = info.sanitation_kn if lang == "kn" else info.sanitation_en
        caution = info.caution_kn if lang == "kn" else info.caution_en

        with a1:
            st.markdown(f"#### 🔍 {t(lang, 'symptoms_title')}")
            for item in symptoms:
                st.markdown(f"- {item}")

        with a2:
            st.markdown(f"#### 🛡️ {t(lang, 'prevention_title')}")
            for item in prevention:
                st.markdown(f"- {item}")

        with a3:
            st.markdown(f"#### 🧹 {t(lang, 'sanitation_title')}")
            for item in sanitation:
                st.markdown(f"- {item}")

        st.info(f"**{t(lang, 'disclaimer_title')}:** {caution}")

        pdf_bytes = build_pdf_advisory_report(
            farmer_id=active_farmer["farmer_id"],
            farmer_name=active_farmer["full_name"],
            village=active_farmer["village"],
            class_key=top.class_key,
            confidence=top.confidence,
            status_code=output.status_code,
            inference_source=output.inference_source,
            farmer_notes=last.get("farmer_notes", ""),
        )
        st.download_button(
            label=f"📄 {t(lang, 'download_pdf')}",
            data=pdf_bytes,
            file_name=f"agrivision_report_{last['record_id']}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

        # Expert Consultation Escalation
        with st.expander(f"👨‍🌾 {t(lang, 'ask_expert_header')}"):
            with st.form("expert_escalate_form"):
                question = st.text_area(
                    t(lang, "expert_question_label"),
                    value=last.get("farmer_notes", "")
                    or f"Please confirm {info.disease_en} on my {info.crop_en} crop and suggest next steps.",
                )
                urgency = st.selectbox(t(lang, "urgency_label"), ["Normal", "High", "Urgent"])
                if st.form_submit_button(t(lang, "submit_expert_btn"), type="primary"):
                    db.create_expert_consultation(
                        analysis_id=last["record_id"],
                        farmer_id=active_farmer["farmer_id"],
                        farmer_name=active_farmer["full_name"],
                        village=active_farmer["village"],
                        crop_name=info.crop_en,
                        predicted_disease=info.disease_en,
                        confidence=top.confidence,
                        farmer_question=question,
                        urgency=urgency,
                    )
                    st.success(t(lang, "expert_submitted"))


def _render_history_page() -> None:
    st.subheader(t(lang, "history_title"))
    col_f1, col_f2 = st.columns([1, 1])
    only_active = col_f1.checkbox(t(lang, "filter_farmer_only"), value=False)
    crop_filter = col_f2.selectbox("Filter by Crop", ["All Crops"] + list(CROP_GROUPS.keys()))

    df = db.get_history(farmer_id=active_farmer["farmer_id"] if only_active else None)
    if crop_filter != "All Crops" and not df.empty:
        df = df[df["crop_name"] == crop_filter]

    if df.empty:
        st.info("No saved leaf analyses found for this filter yet. Run a scan in Leaf Diagnosis!")
        return

    display_df = df[["id", "created_at", "farmer_id", "farmer_name", "crop_name", "disease_name", "confidence", "status", "inference_source"]].copy()
    display_df["confidence"] = (display_df["confidence"] * 100).round(1).astype(str) + "%"
    display_df["created_at"] = display_df["created_at"].str.slice(0, 19).str.replace("T", " ")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader(f"🆚 {t(lang, 'compare_title')}")
    if len(df) < 2:
        st.info("At least 2 saved leaf records are needed for side-by-side comparison.")
        return

    options = df["id"].tolist()
    label_map = {
        int(row["id"]): f"#{row['id']} · {row['farmer_name']} · {row['crop_name']} — {row['disease_name']} ({row['confidence']*100:.0f}%) [{row['created_at'][:10]}]"
        for _, row in df.iterrows()
    }

    c_sel1, c_sel2 = st.columns(2)
    left_id = c_sel1.selectbox(t(lang, "compare_before"), options, index=min(1, len(options) - 1), format_func=lambda i: label_map[int(i)])
    right_id = c_sel2.selectbox(t(lang, "compare_after"), options, index=0, format_func=lambda i: label_map[int(i)])

    row_left = df[df["id"] == left_id].iloc[0]
    row_right = df[df["id"] == right_id].iloc[0]

    cmp1, cmp2 = st.columns(2, gap="large")
    for col, title, row in [
        (cmp1, t(lang, "compare_before"), row_left),
        (cmp2, t(lang, "compare_after"), row_right),
    ]:
        with col:
            st.markdown(f"#### {title}")
            img_bytes = storage.load_image_bytes(row["blob_name"], row["local_image_path"])
            if img_bytes:
                st.image(img_bytes, use_container_width=True)
            st.markdown(
                f"""
                - **Crop:** {row['crop_name']}
                - **Condition:** {row['disease_name']}
                - **Confidence:** {row['confidence'] * 100:.1f}%
                - **Status:** `{row['status']}`
                - **Timestamp:** {row['created_at'][:19].replace('T', ' ')}
                - **Notes:** {row['farmer_notes'] or '—'}
                """
            )


def _render_dashboard_page() -> None:
    st.subheader(t(lang, "dashboard_title"))
    df = db.get_history(limit=500)
    consult_df = db.get_expert_consultations()

    total_scans = len(df)
    healthy_count = int((df["status"] == "healthy").sum()) if not df.empty else 0
    disease_count = total_scans - healthy_count
    pending_count = int((consult_df["review_status"] == "Pending Review").sum()) if not consult_df.empty else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-card"><div class="kpi-label">{t(lang, "total_scans")}</div><div class="kpi-value">{total_scans}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-card"><div class="kpi-label">{t(lang, "diseases_flagged")}</div><div class="kpi-value">{disease_count}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-card"><div class="kpi-label">{t(lang, "healthy_leaves")}</div><div class="kpi-value">{healthy_count}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-card"><div class="kpi-label">{t(lang, "pending_experts")}</div><div class="kpi-value">{pending_count}</div></div>', unsafe_allow_html=True)

    if df.empty:
        st.info("No scan records yet.")
        return

    st.markdown("<br>", unsafe_allow_html=True)
    ch1, ch2 = st.columns(2, gap="large")

    with ch1:
        freq = df.groupby(["crop_name", "disease_name"], as_index=False).size().rename(columns={"size": "Scans"})
        bar = (
            alt.Chart(freq)
            .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
            .encode(
                x=alt.X("Scans:Q", title="Number of Scans"),
                y=alt.Y("disease_name:N", sort="-x", title="Detected Condition"),
                color=alt.Color("crop_name:N", title="Crop", scale=alt.Scale(scheme="tableau10")),
                tooltip=["crop_name", "disease_name", "Scans"],
            )
            .properties(height=300, title="Crop-Wise Disease Frequency")
        )
        st.altair_chart(bar, use_container_width=True)

    with ch2:
        crop_counts = df.groupby(["crop_name", "status"], as_index=False).size().rename(columns={"size": "Scans"})
        stacked = (
            alt.Chart(crop_counts)
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("crop_name:N", title="Crop"),
                y=alt.Y("Scans:Q", title="Total Scans"),
                color=alt.Color(
                    "status:N",
                    title="Status",
                    scale=alt.Scale(
                        domain=["healthy", "detected", "uncertain"],
                        range=["#1B7A43", "#D9483B", "#E09F1F"],
                    ),
                ),
                tooltip=["crop_name", "status", "Scans"],
            )
            .properties(height=300, title="Health vs. Disease Distribution by Crop")
        )
        st.altair_chart(stacked, use_container_width=True)

    st.download_button(
        f"⬇️ {t(lang, 'export_csv')}",
        data=df.to_csv(index=False),
        file_name="agrivision_analytics_export.csv",
        mime="text/csv",
    )

    st.markdown("---")
    st.subheader(f"🔬 {t(lang, 'pathologist_registry')}")
    if st.session_state["user_role"] != "pathologist":
        st.info("Sign in as **Pathologist (Admin)** (passcode `admin123`) to register new crop diseases.")
    else:
        with st.form("add_new_disease_form"):
            d1, d2 = st.columns(2)
            c_crop = d1.text_input("Crop Name", placeholder="e.g., Tomato, Chilli, Rice")
            c_disease = d2.text_input("New Disease Name", placeholder="e.g., Septoria Leaf Spot")
            c_pathogen = d1.selectbox("Pathogen Type", ["Fungal infection", "Bacterial infection", "Viral infection", "Nutritional / Abiotic"])
            c_agent = d2.text_input("Causal Agent", placeholder="e.g., Septoria lycopersici")
            c_severity = st.selectbox("Severity Risk", ["Low", "Moderate", "Moderate to High", "High (Urgent attention)"])
            c_symptoms = st.text_area("Observed Symptoms", placeholder="Describe visible spots, halos, or lesions...")
            c_prevention = st.text_area("Preventive & Management Practices", placeholder="Recommended cultural & preventive steps...")
            c_sanitation = st.text_area("Field Sanitation", placeholder="Debris removal, tool disinfection, crop rotation...")
            if st.form_submit_button("Register New Disease", type="primary"):
                if not c_crop.strip() or not c_disease.strip():
                    st.error("Crop Name and Disease Name are required.")
                else:
                    new_id = db.add_custom_disease(
                        crop_name=c_crop,
                        disease_name=c_disease,
                        pathogen_type=c_pathogen,
                        causal_agent=c_agent or "Under investigation",
                        severity_risk=c_severity,
                        symptoms=c_symptoms or "Pending pathologist notes",
                        prevention=c_prevention or "Consult local extension officer",
                        sanitation=c_sanitation or "Remove infected foliage",
                        added_by=active_farmer["full_name"],
                    )
                    st.success(f"Registered new disease #{new_id}: {c_crop} — {c_disease}")

    custom_df = db.list_custom_diseases()
    if not custom_df.empty:
        st.markdown("#### Registered Custom Diseases")
        st.dataframe(custom_df[["id", "crop_name", "disease_name", "pathogen_type", "causal_agent", "severity_risk", "added_by"]], use_container_width=True, hide_index=True)


def _render_expert_page() -> None:
    st.subheader(f"👨‍🌾 {t(lang, 'expert_portal_title')}")
    consult_df = db.get_expert_consultations()
    history_df = db.get_history(limit=500)

    if consult_df.empty:
        st.info("No expert consultation requests have been submitted yet.")
        return

    status_filter = st.radio("Filter Tickets", ["All", "Pending Review", "Reviewed"], horizontal=True)
    if status_filter != "All":
        consult_df = consult_df[consult_df["review_status"] == status_filter]

    for _, ticket in consult_df.iterrows():
        badge = "🟡 Pending Review" if ticket["review_status"] == "Pending Review" else "🟢 Reviewed"
        with st.expander(
            f"Ticket #{ticket['id']} · {badge} · {ticket['crop_name']} ({ticket['predicted_disease']}) — {ticket['farmer_name']} ({ticket['village']})",
            expanded=(ticket["review_status"] == "Pending Review"),
        ):
            e1, e2 = st.columns([1, 1.8], gap="medium")
            matched_scan = history_df[history_df["id"] == ticket["analysis_id"]]
            with e1:
                if not matched_scan.empty:
                    scan = matched_scan.iloc[0]
                    img_bytes = storage.load_image_bytes(scan["blob_name"], scan["local_image_path"])
                    if img_bytes:
                        st.image(img_bytes, caption=f"Scan #{scan['id']} ({scan['confidence']*100:.0f}%)", use_container_width=True)
            with e2:
                st.markdown(
                    f"""
                    - **Farmer:** {ticket['farmer_name']} (`{ticket['farmer_id']}`) · {ticket['village']}
                    - **AI Prediction:** {ticket['predicted_disease']} ({ticket['confidence'] * 100:.1f}%)
                    - **Urgency:** `{ticket['urgency']}`
                    - **Farmer Question:** {ticket['farmer_question']}
                    """
                )
                with st.form(f"review_form_{ticket['id']}"):
                    new_status = st.selectbox(
                        "Review Status",
                        ["Pending Review", "Reviewed"],
                        index=0 if ticket["review_status"] == "Pending Review" else 1,
                    )
                    expert_reply = st.text_area(
                        "Agricultural Extension Officer Guidance",
                        value=ticket["expert_notes"] or "",
                        placeholder="Enter field verification advice, cultural practices, or KVK escalation notes...",
                    )
                    if st.form_submit_button("Save Expert Review"):
                        db.update_expert_consultation(int(ticket["id"]), new_status, expert_reply)
                        st.success("Consultation updated!")
                        st.rerun()


def _render_azure_page() -> None:
    st.subheader(f"☁️ {t(lang, 'azure_page_title')}")

    st.markdown(
        """
        This application is engineered for **Microsoft Azure** with automatic **Local Fallback Mode** so every module
        can be demonstrated offline on any laptop and switched seamlessly to Azure Cloud via `.env` or Azure App Service settings.
        """
    )

    c1, c2 = st.columns(2, gap="medium")
    svc_map = config.service_status()
    items = list(svc_map.items())
    for idx, (svc_name, meta) in enumerate(items):
        target_col = c1 if idx % 2 == 0 else c2
        state_badge = "🟢 Connected / Configured" if meta["configured"] else "🟡 Local Fallback Active"
        target_col.markdown(
            f"""
            <div class="azure-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <b>{svc_name}</b>
                    <span>{state_badge}</span>
                </div>
                <div style="margin-top:0.4rem;"><b>Active Backend:</b> {meta['backend']}</div>
                <div class="small-muted" style="margin-top:0.25rem;">{meta['detail']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 🔄 End-to-End Cloud Data Flow")
    st.graphviz_chart(
        """
        digraph G {
            rankdir=LR;
            node [shape=box, style="rounded,filled", fontname="Sans", fontsize=11];
            Farmer [label="Farmer / Extension User\\n(Web Browser)", fillcolor="#E8F5E9", color="#1B7A43"];
            AppSvc [label="Azure App Service\\n(Python + Streamlit)", fillcolor="#E3F2FD", color="#0078D4"];
            KeyVault [label="Azure Key Vault\\n(Managed Identity)", fillcolor="#FFF8E1", color="#D97706"];
            AML [label="Azure Machine Learning\\n(MobileNetV2 Endpoint)", fillcolor="#E3F2FD", color="#0078D4"];
            Blob [label="Azure Blob Storage\\n(leaf-images)", fillcolor="#E3F2FD", color="#0078D4"];
            SQL [label="Azure SQL Database\\n(History & Consultations)", fillcolor="#E3F2FD", color="#0078D4"];

            Farmer -> AppSvc [label="1. Leaf Photo"];
            AppSvc -> KeyVault [label="Secrets"];
            AppSvc -> AML [label="2. 224x224 Base64"];
            AML -> AppSvc [label="3. Disease + Score"];
            AppSvc -> Blob [label="4. Store Photo"];
            AppSvc -> SQL [label="5. Save Record"];
            AppSvc -> Farmer [label="6. Bilingual Advisory"];
        }
        """
    )

    st.markdown("### 🎓 Technical Architecture Notes (For Professor Viva)")
    st.markdown(
        """
        1. **Why Custom Model on Azure ML instead of Standard Azure AI Vision or Custom Vision?**
           - Standard Azure AI Vision only returns generic labels (`plant`, `leaf`) and cannot classify crop diseases like *Early Blight* vs. *Late Blight*.
           - **Azure Custom Vision** is scheduled for retirement on **September 25, 2028**, so Microsoft's current guidance recommends **Azure Machine Learning** (custom MobileNetV2 / AutoML for Images).
        2. **Model Training Pipeline (`azure_ml/train_mobilenetv2.py`)**:
           - Transfer learning with **MobileNetV2** trained on the **PlantVillage** dataset filtered to 12 classes across **Tomato, Potato, and Corn (Maize)** with data augmentation and class-weighted loss.
        3. **Deployment Artifacts Included**:
           - `azure_ml/score.py` & `azure_ml/deploy_to_azure_ml.py` for Azure ML Managed Online Endpoint.
           - `startup.sh`, `Dockerfile`, and `docs/AZURE_DEPLOYMENT_GUIDE.md` for Azure App Service deployment.
        """
    )


if selected_page == "diagnose":
    _render_diagnosis_page()
elif selected_page == "history":
    _render_history_page()
elif selected_page == "dashboard":
    _render_dashboard_page()
elif selected_page == "expert":
    _render_expert_page()
elif selected_page == "azure":
    _render_azure_page()
