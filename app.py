import os
from dotenv import load_dotenv

# Load environment variables FIRST before any other imports
load_dotenv()

import streamlit as st
import time
from datetime import datetime
import plotly.graph_objects as go
from pipelines.krea import run_product_analysis, run_krea_listing, generate_ad_images
from services.db import init_db, save_listing, get_all_listings, image_b64_to_bytes

# Initialize database
init_db()

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Krea — AI Product Listing Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS STYLING ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
:root {
    --primary: #f97316;
    --primary-dark: #ea580c;
    --text-dark: #1f2937;
    --text-light: #6b7280;
    --text-lighter: #9ca3af;
    --bg-white: #ffffff;
    --bg-light: #f9fafb;
    --border-grey: #e5e7eb;
}

* {
    color: var(--text-dark) !important;
}

html, body, .main {
    background-color: var(--bg-white) !important;
    color: var(--text-dark) !important;
}

.stApp {
    background-color: var(--bg-white) !important;
}

h1, h2, h3, h4, h5, h6 {
    color: var(--text-dark) !important;
}

p {
    color: var(--text-dark) !important;
}

.header-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.5rem 2rem;
    border-bottom: 1px solid var(--border-grey);
    background-color: var(--bg-light);
    position: sticky;
    top: 0;
    z-index: 999;
    margin: -2rem -2rem 2rem -2rem;
}

.header-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--primary) !important;
}

.header-nav button {
    border: none;
    background: #ffffff !important;
    color: var(--text-dark) !important;
    cursor: pointer;
    padding: 0.5rem 1rem;
    border-radius: 0.5rem;
    transition: all 0.2s;
    font-weight: 500;
}

.header-nav button:hover {
    background-color: var(--border-grey) !important;
    color: var(--primary) !important;
}

.btn-primary {
    background-color: var(--primary) !important;
    color: white !important;
    padding: 0.75rem 2rem;
    border: none !important;
    border-radius: 0.5rem;
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.2s;
    font-weight: 600;
}

.btn-primary:hover:not(:disabled) {
    background-color: var(--primary-dark) !important;
    transform: translateY(-2px);
}

.btn-primary:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

[data-testid="stButton"] button {
    background-color: #ffffff !important;
    color: #1f2937 !important;
    border: 2px solid #f97316 !important;
    border-radius: 0.5rem !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}

[data-testid="stButton"] button:hover {
    background-color: #fef3c7 !important;
    color: #1f2937 !important;
    transform: translateY(-2px) !important;
}

[data-testid="stButton"] button:active {
    transform: translateY(0) !important;
}

.input-section {
    background-color: var(--bg-light);
    border: 1px solid var(--border-grey);
    border-radius: 0.75rem;
    padding: 2rem;
    margin-bottom: 1.5rem;
}

.upload-area {
    border: 2px dashed var(--primary);
    border-radius: 0.75rem;
    padding: 2rem;
    text-align: center;
    background-color: var(--bg-white);
    margin-bottom: 1.5rem;
}

.image-preview {
    border: 1px solid var(--border-grey);
    border-radius: 0.75rem;
    overflow: hidden;
    margin-bottom: 1.5rem;
}

.image-preview img {
    width: 100%;
    height: auto;
    display: block;
}

.config-label {
    font-weight: 600;
    color: var(--text-dark) !important;
    margin-bottom: 0.75rem;
    font-size: 0.95rem;
}

.metric-box {
    background-color: var(--bg-light);
    border: 1px solid var(--border-grey);
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
}

.metric-label {
    font-size: 0.85rem;
    color: var(--text-light) !important;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
}

.metric-value {
    font-size: 1.5rem;
    color: var(--text-dark) !important;
    font-weight: 700;
}

.price-box {
    background-color: var(--bg-light);
    border-left: 4px solid var(--primary);
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
}

.result-card {
    background-color: var(--bg-light);
    border: 1px solid var(--border-grey);
    border-radius: 0.75rem;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
}

.result-card h3 {
    margin-top: 0;
    color: var(--text-dark) !important;
}

.saved-badge {
    display: inline-block;
    background-color: var(--primary);
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 0.5rem;
    font-size: 0.9rem;
    font-weight: 600;
    margin-bottom: 1rem;
}

.progress-step {
    display: flex;
    align-items: center;
    padding: 0.75rem;
    margin-bottom: 0.5rem;
    border-radius: 0.5rem;
    background-color: var(--bg-light);
    border-left: 4px solid var(--border-grey);
    color: var(--text-dark) !important;
}

.progress-step.active {
    border-left-color: var(--primary);
    background-color: rgba(249, 115, 22, 0.05);
}

.progress-step.completed {
    border-left-color: #10b981;
}

.history-card {
    border: 1px solid var(--border-grey);
    border-radius: 0.75rem;
    overflow: hidden;
    background-color: var(--bg-white);
    transition: all 0.2s;
}

.history-card:hover {
    border-color: var(--primary);
    transform: translateY(-4px);
    box-shadow: 0 4px 12px rgba(249, 115, 22, 0.1);
}

.history-card-image {
    width: 100%;
    height: 200px;
    object-fit: cover;
}

.history-card-content {
    padding: 1rem;
}

.history-card-title {
    font-weight: 600;
    color: var(--text-dark) !important;
    margin-bottom: 0.5rem;
}

.history-card-price {
    color: var(--primary) !important;
    font-weight: 600;
    font-size: 1.1rem;
}

.chart-container {
    background-color: var(--bg-light);
    border: 1px solid var(--border-grey);
    border-radius: 0.75rem;
    padding: 1.5rem;
    margin-bottom: 1.5rem;
}

[data-testid="stFileUploader"] button {
    background-color: var(--primary) !important;
    color: white !important;
    border: none !important;
    border-radius: 0.5rem !important;
    padding: 0.75rem 2rem !important;
    font-weight: 600 !important;
    cursor: pointer !important;
}

[data-testid="stFileUploader"] button:hover {
    background-color: var(--primary-dark) !important;
}

[data-testid="stFileUploader"] {
    color: var(--text-dark) !important;
}

.stTabs [role="tablist"] button {
    font-weight: 600;
    color: var(--text-light) !important;
}

.stTabs [role="tablist"] button[aria-selected="true"] {
    color: var(--primary) !important;
    border-bottom-color: var(--primary) !important;
}

.stRadio [role="radiogroup"] {
    color: var(--text-dark) !important;
}

.stRadio label {
    color: var(--text-dark) !important;
}

.stNumberInput label {
    color: var(--text-dark) !important;
}

.stSlider label {
    color: var(--text-dark) !important;
}

.stExpanderHeader {
    color: var(--text-dark) !important;
}

.stMarkdown {
    color: var(--text-dark) !important;
}

.stInfo, .stWarning, .stError, .stSuccess {
    color: var(--text-dark) !important;
}

input, textarea, select {
    color: var(--text-dark) !important;
    background-color: var(--bg-white) !important;
    border: 1px solid var(--border-grey) !important;
}

input::placeholder {
    color: var(--text-lighter) !important;
}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ────────────────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "home"

if "generation_prompts" not in st.session_state:
    st.session_state.generation_prompts = None

if "selected_image" not in st.session_state:
    st.session_state.selected_image = None

if "image_filename" not in st.session_state:
    st.session_state.image_filename = None

if "current_result" not in st.session_state:
    st.session_state.current_result = None


def get_image_type(filename: str) -> str:
    """Get image type from filename extension."""
    ext = filename.lower().split(".")[-1]
    return "jpeg" if ext in ["jpg", "jpeg"] else ext


def create_pricing_chart(listing):
    """Create pricing comparison chart."""
    fig = go.Figure(data=[
        go.Bar(
            x=["Min", "Suggested", "Max"],
            y=[
                listing.get("min_price", 0),
                listing.get("suggested_price", 0),
                listing.get("max_price", 0),
            ],
            marker_color=["#ef4444", "#f97316", "#10b981"],
            text=[f"₹{v:,}" for v in [
                listing.get("min_price", 0),
                listing.get("suggested_price", 0),
                listing.get("max_price", 0),
            ]],
            textposition="outside",
        )
    ])
    fig.update_layout(
        title="Price Strategy",
        yaxis_title="Price (₹)",
        showlegend=False,
        height=400,
        template="plotly_white",
        paper_bgcolor="#ffffff",
        font=dict(color="#1f2937"),
    )
    return fig


def create_competitor_chart(listing):
    """Create competitor pricing chart."""
    competitors = listing.get("competitors", [])
    if not competitors:
        return None

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Low", x=[c.get("platform") for c in competitors],
        y=[c.get("price_low", 0) for c in competitors], marker_color="#fca5a5",
    ))
    fig.add_trace(go.Bar(
        name="High", x=[c.get("platform") for c in competitors],
        y=[c.get("price_high", 0) for c in competitors], marker_color="#10b981",
    ))
    fig.update_layout(
        title="Competitor Pricing",
        yaxis_title="Price (₹)",
        barmode="group",
        height=400,
        template="plotly_white",
        paper_bgcolor="#ffffff",
        font=dict(color="#1f2937"),
    )
    return fig


# ── HEADER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-container" style="display: flex; justify-content: space-between; align-items: center;">
    <div>
        <div style="font-size: 1.5rem; font-weight: 700; color: var(--primary);">✦ Krea</div>
        <div style="font-size: 0.9rem; color: var(--text-light);">AI-Powered Product Listing Assistant for Indian Small Businesses</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<style>
[data-testid="stButton"] button {
    font-size: 0.85rem !important;
    padding: 0.35rem 0.75rem !important;
    white-space: nowrap !important;
}
</style>
""", unsafe_allow_html=True)

col_nav, col_empty = st.columns([2.2, 0.8])

with col_nav:
    col_home, col_input, col_history = st.columns(3, gap="small")
    with col_home:
        if st.button("Home", use_container_width=True, key="btn_home"):
            st.session_state.page = "home"
            st.rerun()
    with col_input:
        if st.button("Create Listing", use_container_width=True, key="btn_input"):
            st.session_state.page = "creation_input"
            st.rerun()
    with col_history:
        if st.button("History", use_container_width=True, key="btn_history"):
            st.session_state.page = "history"
            st.rerun()

# ── HOME PAGE ───────────────────────────────────────────────────────────────────
if st.session_state.page == "home":
    st.markdown("""
    <style>
    .home-hero {
        text-align: center;
        padding: 2rem 2rem 1rem 2rem;
    }

    .cta-container {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        z-index: 100;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
    .hero-banner {
        background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
        padding: 1.5rem 2rem;
        border-radius: 0.75rem;
        position: relative;
        overflow: hidden;
        margin-bottom: 1.5rem;
    }

    .hero-banner::before {
        content: '';
        position: absolute;
        top: 0;
        right: 0;
        width: 50%;
        height: 100%;
        background-image: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><defs><pattern id="dots" x="0" y="0" width="40" height="40" patternUnits="userSpaceOnUse"><circle cx="20" cy="20" r="2" fill="rgba(255,255,255,0.1)"/></pattern></defs><rect width="400" height="300" fill="url(%23dots)"/></svg>');
        opacity: 0.5;
    }

    .hero-content {
        position: relative;
        z-index: 1;
        max-width: 700px;
    }
    </style>

    <div class="hero-banner">
        <div class="hero-content">
            <p style="font-size: 1rem; color: #ffffff; line-height: 1.5; font-weight: 500; margin: 0;">
                Transform your product photos into professional, market-ready listings in minutes. Get AI-powered pricing strategies, compelling descriptions, Instagram captions, and stunning advertisement images.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="small")

    with col1:
        st.markdown("""
        **How It Works**

        1. 📸 Upload product photo
        2. ⚙️ Set business details
        3. ✨ AI generates listing
        4. 💾 Save to history
        """)

    with col2:
        st.markdown("""
        **What You Get**

        ✓ Smart pricing strategy
        ✓ Professional descriptions
        ✓ Instagram captions
        ✓ AI ad images
        ✓ Market analysis
        """)

    col_empty, col_cta = st.columns([2, 1])

    with col_cta:
        if st.button("✦ Start Creating", use_container_width=True):
            st.session_state.page = "create"
            st.rerun()


# ── CREATE PAGE ──────────────────────────────────────────────────────────────
elif st.session_state.page == "creation_input":
    st.markdown("""
    <style>
    .compact-input {
        margin-bottom: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)

    if st.session_state.current_result:
        # Results View
        tab1, tab2, tab3 = st.tabs(["📊 Analysis", "💰 Pricing", "🎨 Listing"])

        result = st.session_state.current_result
        analysis = result["analysis"]
        listing = result["listing"]

        with tab1:
            st.markdown("### Product Analysis")
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### Overview")
                st.markdown(f"**Type:** {analysis.get('product_type')}")
                st.markdown(f"**Material:** {analysis.get('material')}")
                st.markdown(f"**Style:** {analysis.get('style')}")
                st.markdown(f"**Audience:** {analysis.get('target_audience')}")

            with col2:
                st.markdown("#### Features")
                for feature in analysis.get("key_features", []):
                    st.markdown(f"✓ {feature}")

        with tab2:
            st.markdown("### Pricing & Strategy")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f'<div class="metric-box"><div class="metric-label">Min Price</div><div class="metric-value">₹{listing.get("min_price"):,}</div></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-box"><div class="metric-label">Suggested</div><div class="metric-value">₹{listing.get("suggested_price"):,}</div></div>', unsafe_allow_html=True)
            with col3:
                st.markdown(f'<div class="metric-box"><div class="metric-label">Max Price</div><div class="metric-value">₹{listing.get("max_price"):,}</div></div>', unsafe_allow_html=True)

            st.plotly_chart(create_pricing_chart(listing), use_container_width=True)

            st.markdown("#### Why This Price?")
            st.markdown(listing.get("pricing_reasoning", ""))

            st.markdown("#### Market Opportunity")
            st.markdown(listing.get("market_gap", ""))

            if listing.get("competitors"):
                chart = create_competitor_chart(listing)
                if chart:
                    st.plotly_chart(chart, use_container_width=True)

        with tab3:
            st.markdown("### Your Listing Content")
            st.markdown('<div class="saved-badge">✅ Saved to History</div>', unsafe_allow_html=True)

            listing_col1, listing_col2 = st.columns(2)

            with listing_col1:
                st.markdown("#### Description")
                st.markdown(listing.get("product_description", ""))

                st.markdown("#### Instagram Caption")
                st.markdown(f"> {listing.get('instagram_caption', '')}")

                st.markdown("#### Hashtags")
                hashtags = listing.get("hashtags", [])
                if isinstance(hashtags, str):
                    hashtags = [h.strip() for h in hashtags.split(",")]
                st.markdown(" ".join([f"#{h}" for h in hashtags]))

            with listing_col2:
                st.markdown("#### Advertisement Images (4 Views)")
                if result.get("image_urls"):
                    try:
                        # Display 4 images in a 2x2 grid
                        img_cols = st.columns(2, gap="small")
                        image_urls = result["image_urls"]
                        for i, url in enumerate(image_urls):
                            col_idx = i % 2
                            with img_cols[col_idx]:
                                st.image(url, width=300, caption=f"View {i+1}")
                    except Exception as e:
                        st.info(f"Images generating... ({e})")
                else:
                    st.info("Images generating...")

        st.markdown("---")
        if st.button("✦ Create New Listing", use_container_width=True):
            st.session_state.current_result = None
            st.session_state.selected_image = None
            st.session_state.image_filename = None
            st.rerun()

    else:
        # Input View - Compact
        col1, col2 = st.columns([0.8, 1.2], gap="small")

        with col1:
            st.markdown("**Upload**")
            uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=False, label_visibility="collapsed")

            if uploaded_file:
                st.session_state.selected_image = uploaded_file.getvalue()
                st.session_state.image_filename = uploaded_file.name
                st.image(st.session_state.selected_image, width=600)
                st.caption(f"✓ {uploaded_file.name}")

        with col2:
            st.markdown("**Configure**")

            st.markdown("_Time (hrs)_")
            time_hours = st.radio("", ["0.5", "1", "2", "4", "8", "16+"], horizontal=True, label_visibility="collapsed")

            st.markdown("_Effort_")
            effort_level = st.radio("", ["Minimal", "Low", "Medium", "High", "Very High"], horizontal=True, label_visibility="collapsed")

            st.markdown("_Cost (₹)_")
            material_cost = st.number_input("", min_value=0, max_value=100000, step=50, label_visibility="collapsed")

            st.markdown("_Margin (%)_")
            profit_margin = st.slider("", min_value=0, max_value=300, value=50, step=10, label_visibility="collapsed")

            st.markdown("_Style_")
            writing_style = st.radio("", ["Luxury", "Minimal", "Playful", "Professional", "Warm"], horizontal=True, label_visibility="collapsed")

        if st.button("✦ Generate Listing", use_container_width=True, disabled=st.session_state.selected_image is None):
            progress_container = st.container()
            status_container = st.container()
            result_container = st.container()

            start_time = time.time()

            try:
                # Step 1: Analyze Product Image
                with progress_container:
                    st.markdown("### Generation Progress")
                    progress1 = st.progress(0)
                    status1 = st.empty()

                status1.markdown("**Step 1: 📸 Analyzing Product Image...**")
                progress1.progress(25)

                image_type = get_image_type(st.session_state.image_filename)
                analysis = run_product_analysis(st.session_state.selected_image, image_type)
                analysis_dict = analysis.model_dump()

                status1.markdown("**Step 1: ✓ Product Analysis Complete**")
                progress1.progress(25)

                # Step 2: Generate Listing Content
                with progress_container:
                    status2 = st.empty()

                status2.markdown("**Step 2: 📝 Building Listing Content...**")
                progress1.progress(50)

                listing = run_krea_listing(
                    analysis,
                    time_hours,
                    effort_level,
                    material_cost,
                    profit_margin,
                    writing_style
                )
                listing_dict = listing.model_dump()

                status2.markdown("**Step 2: ✓ Listing Content Ready**")
                progress1.progress(50)

                # Step 3: Generate Advertisement Image
                with progress_container:
                    status3 = st.empty()

                status3.markdown("**Step 3: 🎨 Generating Advertisement Images (4 views)...**")
                progress1.progress(75)

                image_urls = generate_ad_images(listing)

                status3.markdown("**Step 3: ✓ Images Generated**")
                progress1.progress(75)

                # Step 4: Save to Database
                with progress_container:
                    status4 = st.empty()

                status4.markdown("**Step 4: 💾 Saving to History...**")
                progress1.progress(90)

                save_listing(
                    analysis_dict,
                    listing_dict,
                    st.session_state.selected_image,
                    generated_image_urls=image_urls
                )

                status4.markdown("**Step 4: ✓ Saved Successfully**")
                progress1.progress(100)

                # Calculate execution time
                end_time = time.time()
                execution_time = end_time - start_time

                # Store result in session
                st.session_state.current_result = {
                    "analysis": analysis_dict,
                    "listing": listing_dict,
                    "image_urls": image_urls,
                    "execution_time": execution_time
                }

                # Show success with execution time
                with result_container:
                    st.success(f"✅ Listing generated successfully in {execution_time:.1f}s")

                # Clear progress containers and navigate to output
                time.sleep(1)
                progress_container.empty()
                status_container.empty()
                result_container.empty()
                st.session_state.page = "creation_output"
                st.rerun()

            except Exception as e:
                # Calculate execution time
                end_time = time.time()
                execution_time = end_time - start_time
                error_message = str(e)

                # Save failure to database for history
                try:
                    failed_result = {
                        "product_type": "Error",
                        "material": "N/A",
                        "style": writing_style,
                        "target_audience": "N/A",
                        "key_features": ["Generation failed"],
                        "suggested_price": 0,
                        "min_price": 0,
                        "max_price": 0,
                        "pricing_reasoning": f"Generation failed: {error_message}",
                        "market_gap": "N/A",
                        "product_description": f"❌ Failed after {execution_time:.1f}s\n\nError: {error_message}",
                        "instagram_caption": "Error - generation failed",
                        "hashtags": ["error", "failed"],
                        "image_prompt": "Error"
                    }

                    save_listing(
                        {
                            "product_type": "Error",
                            "material": "N/A",
                            "style": writing_style,
                            "target_audience": "N/A",
                            "key_features": []
                        },
                        failed_result,
                        st.session_state.selected_image,
                        generated_image_url=None
                    )
                except:
                    pass

                # Show error with execution time and reason
                progress_container.empty()
                status_container.empty()

                with result_container:
                    st.error(f"❌ Generation failed after {execution_time:.1f}s")
                    st.error(f"**Reason:** {error_message}")


# ── HISTORY PAGE ─────────────────────────────────────────────────────────────
elif st.session_state.page == "history":
    st.markdown("## Listing History")

    listings = get_all_listings()

    if not listings:
        st.info("No listings yet. Go to Create to generate your first listing!")
    else:
        st.markdown(f"**Total: {len(listings)} listings**")

        # Create table data
        table_data = []
        for idx, listing in enumerate(listings):
            created_at = listing.get('created_at', 'N/A')
            date_str = created_at[:10] if created_at != 'N/A' else 'N/A'
            time_str = created_at[11:16] if len(created_at) > 11 else ''

            table_data.append({
                "Date": date_str,
                "Time": time_str,
                "Product": listing.get('product_type', 'N/A'),
                "Price": f"₹{listing.get('suggested_price', 0):,.0f}" if listing.get('suggested_price') else 'N/A',
                "Material": listing.get('material', 'N/A'),
                "Style": listing.get('style', 'N/A'),
                "Audience": listing.get('target_audience', 'N/A'),
                "Description": listing.get('product_description', '')[:50] + '...' if listing.get('product_description') else 'N/A'
            })

        # Display as table
        import pandas as pd
        df = pd.DataFrame(table_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Show detailed view in expandable sections below table
        st.markdown("---")
        st.markdown("### Detailed View")

        for listing in listings:
            images = listing.get("images", [])
            uploaded_img = next((img for img in images if img["image_type"] == "uploaded"), None)
            generated_img = next((img for img in images if img["image_type"] == "generated"), None)

            with st.expander(f"📦 {listing.get('product_type')} — ₹{listing.get('suggested_price', 'N/A'):,}"):
                # User Inputs & Generated Output in columns
                col1, col2 = st.columns(2, gap="small")

                with col1:
                    st.markdown("**User Input**")
                    st.caption(f"📸 Uploaded image")
                    if uploaded_img:
                        try:
                            img_bytes = image_b64_to_bytes(uploaded_img["image_data_b64"])
                            st.image(img_bytes, width=600, caption="Uploaded Product")
                        except:
                            pass

                with col2:
                    st.markdown("**Generated Output**")
                    if generated_img:
                        try:
                            img_bytes = image_b64_to_bytes(generated_img["image_data_b64"])
                            st.image(img_bytes, width=600, caption="Ad Image")
                        except:
                            pass

                st.markdown("---")

                col_user, col_output = st.columns(2, gap="small")

                with col_user:
                    st.markdown("**User Selections**")
                    st.text(f"• Type: {listing.get('product_type')}")
                    st.text(f"• Material: {listing.get('material')}")
                    st.text(f"• Style: {listing.get('style')}")
                    st.text(f"• Audience: {listing.get('target_audience')}")

                with col_output:
                    st.markdown("**Generated Output**")
                    st.text(f"Min: ₹{listing.get('min_price'):,}")
                    st.text(f"Suggested: ₹{listing.get('suggested_price'):,}")
                    st.text(f"Max: ₹{listing.get('max_price'):,}")
                    st.text(f"Desc: {listing.get('product_description', '')[:40]}...")

                st.markdown("---")
                st.markdown(f"**Created:** {listing.get('created_at', 'N/A')}")

