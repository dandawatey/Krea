import streamlit as st
import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from dotenv import load_dotenv

from pipelines.krea import run_product_analysis, run_krea_listing, generate_ad_image

load_dotenv()

# ── Initialise session state ──────────────────────────────────────────────────
if "krea_history" not in st.session_state:
    st.session_state["krea_history"] = []
if "page" not in st.session_state:
    st.session_state["page"] = "create"
if "theme" not in st.session_state:
    st.session_state["theme"] = "light"
if "active_output_tab" not in st.session_state:
    st.session_state["active_output_tab"] = 0
if "current_result" not in st.session_state:
    st.session_state["current_result"] = None

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Krea — AI Product Listing",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Determine theme ──────────────────────────────────────────────────────────
is_dark = st.session_state["theme"] == "light"

# ── WCAG-compliant color system with dark/light mode ───────────────────────
theme_override = ""
if is_dark:
    theme_override = """
    <style>
    :root {
        --bg: #121212;
        --bg-secondary: #1E1E1E;
        --bg-card: #242424;
        --bg-accent: #2A1F1A;
        --text-primary: #F5F5F5;
        --text-secondary: #CCCCCC;
        --text-muted: #999999;
        --orange: #FF8C42;
        --orange-accent: #FF9A6B;
        --border: #3A2810;
        --btn-hover: #D46028;
        --shadow: 0 2px 16px rgba(0,0,0,0.5);
    }
    .stApp {
        background-color: #121212;
    }
    </style>
    """

# ── Main CSS stylesheet ──────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── CSS Variables (Light Mode by default) ── */
:root {
    --bg: #FFFFFF;
    --bg-secondary: #FFF8F4;
    --bg-card: #FFFFFF;
    --bg-accent: #FFF3ED;
    --text-primary: #111111;
    --text-secondary: #444444;
    --text-muted: #666666;
    --orange: #FF6B35;
    --orange-accent: #C44B1A;
    --border: #E8D5C8;
    --border-strong: #C89070;
    --btn-bg: #C0521A;
    --btn-text: #FFFFFF;
    --btn-hover: #A34016;
    --shadow: 0 2px 12px rgba(0,0,0,0.08);
}

/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Page background ── */
.stApp {
    background-color: var(--bg);
    color: var(--text-primary);
}

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background-color: var(--bg-secondary);
    border-right: 2px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: var(--text-primary);
}

/* ── Sidebar brand header ── */
.sidebar-header {
    font-size: 2rem;
    font-weight: 800;
    color: var(--orange);
    text-align: center;
    padding: 1.2rem 0 0.8rem 0;
    border-bottom: 2px solid var(--border);
    margin-bottom: 1rem;
    letter-spacing: -0.5px;
}

/* ── Sidebar section label ── */
.sidebar-section-label {
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 1rem;
    margin-bottom: 0.5rem;
    padding: 0 0.5rem;
}

/* ── Nav buttons ── */
.nav-buttons {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
}

.nav-button {
    flex: 1;
    padding: 0.6rem;
    border-radius: 10px;
    border: 2px solid var(--border);
    background: var(--bg-card);
    color: var(--text-primary);
    cursor: pointer;
    font-weight: 600;
    font-size: 1.3rem;
    transition: all 0.15s ease;
    text-align: center;
}

.nav-button:hover {
    border-color: var(--orange);
    color: var(--orange);
}

.nav-button.active {
    background: var(--orange);
    border-color: var(--orange);
    color: white;
}

/* ── Divider ── */
.sidebar-divider {
    border: none;
    border-top: 1.5px solid var(--border);
    margin: 1rem 0;
}

/* ── Button styling (primary) ── */
.stButton > button {
    background: linear-gradient(135deg, var(--btn-bg), #D4581E);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1.8rem;
    font-weight: 600;
    font-size: 1rem;
    letter-spacing: 0.3px;
    transition: all 0.2s ease;
    box-shadow: var(--shadow);
    width: 100%;
}

.stButton > button:hover {
    background: var(--btn-hover);
    transform: translateY(-1px);
}

/* ── Radio / checkbox ── */
.stRadio > div {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 0.5rem;
}

.stRadio > div > label {
    background: var(--bg-card);
    border: 2px solid var(--border);
    border-radius: 20px;
    padding: 0.4rem 1rem;
    cursor: pointer;
    font-weight: 500;
    color: var(--text-primary);
    transition: all 0.15s ease;
}

.stRadio > div > label:hover {
    border-color: var(--orange);
    color: var(--orange);
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed var(--orange);
    border-radius: 16px;
    padding: 1rem;
    background: var(--bg-accent);
}

/* ── Text input / number input ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div > select {
    background-color: var(--bg-card);
    color: var(--text-primary);
    border: 2px solid var(--border);
    border-radius: 8px;
}

.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stSelectbox > div > div > select:focus {
    border-color: var(--orange);
}

/* ── Slider ── */
.stSlider > div > div {
    color: var(--text-primary);
}

/* ── Tabs ── */
[data-baseweb="tab-list"] {
    border-bottom: 2px solid var(--border);
}

[data-baseweb="tab"] {
    color: var(--text-secondary);
    font-weight: 500;
}

[aria-selected="true"] {
    color: var(--orange);
    border-bottom: 3px solid var(--orange);
}

/* ── Section header (black text, orange left border) ── */
.section-header {
    color: var(--text-primary);
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
    padding-left: 0.8rem;
    border-left: 4px solid var(--orange);
}

/* ── Card styling ── */
.krea-card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    border-left: 5px solid var(--orange);
    box-shadow: var(--shadow);
    margin-bottom: 1.2rem;
    color: var(--text-primary);
}

/* ── Price badge ── */
.price-badge {
    display: inline-block;
    background: linear-gradient(135deg, var(--btn-bg), #D4581E);
    color: white;
    border-radius: 14px;
    padding: 0.5rem 1.4rem;
    font-size: 1.8rem;
    font-weight: 700;
    margin: 0.5rem 0;
    box-shadow: var(--shadow);
}

/* ── Feature pill ── */
.feature-pill {
    display: inline-block;
    background: var(--bg-accent);
    border: 1.5px solid var(--border);
    color: var(--orange);
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.85rem;
    font-weight: 500;
    margin: 0.2rem 0.2rem;
}

/* ── Metric box ── */
.metric-box {
    background: var(--bg-accent);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 0.8rem 1rem;
    text-align: center;
}

.metric-label {
    font-size: 0.75rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.metric-value {
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--text-primary);
}

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1.5px solid var(--border);
    border-radius: 12px;
    background: var(--bg-card);
}

/* ── Markdown text ── */
.stMarkdown {
    color: var(--text-primary);
}

/* ── Link color ── */
a {
    color: var(--orange-accent);
}
</style>
""", unsafe_allow_html=True)

st.markdown(theme_override, unsafe_allow_html=True)


# ── Helper: competitor pricing chart ──────────────────────────────────────────
def render_pricing_chart(competitors, suggested_price, is_dark=False):
    platforms = [c.platform for c in competitors]
    lows = [c.price_low for c in competitors]
    highs = [c.price_high for c in competitors]
    ranges = [h - l for l, h in zip(lows, highs)]

    fig, ax = plt.subplots(figsize=(7, len(platforms) * 0.85 + 1))
    bg_color = "#1E1E1E" if is_dark else "#FFF8F4"
    text_color = "#F5F5F5" if is_dark else "#111111"
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    y_pos = np.arange(len(platforms))
    bar_color = "#FF9A6B" if is_dark else "#FFD4C2"
    bars = ax.barh(y_pos, ranges, left=lows, color=bar_color, edgecolor="#FF6B35", linewidth=1.2, height=0.55)

    ax.axvline(x=suggested_price, color="#FF6B35", linewidth=2.5, linestyle="--")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(platforms, fontsize=9, color=text_color)
    ax.set_xlabel("Price (₹)", fontsize=9, color=text_color)
    ax.tick_params(colors=text_color)
    for spine in ax.spines.values():
        spine.set_edgecolor("#FF6B35" if is_dark else "#FFE8DC")

    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# ── LEFT SIDEBAR: Navigation + Input Form
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown('<div class="sidebar-header">✦ Krea</div>', unsafe_allow_html=True)

    # Navigation buttons
    st.markdown('<div class="sidebar-section-label">Navigation</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📸", key="nav_create", use_container_width=True, help="Create Listing"):
            st.session_state["page"] = "create"

    with col2:
        if st.button("🕒", key="nav_history", use_container_width=True, help="History"):
            st.session_state["page"] = "history"

    with col3:
        if st.button("ℹ️", key="nav_about", use_container_width=True, help="How to Use"):
            st.session_state["page"] = "about"

    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)

    # Input form (only on Create page)
    if st.session_state["page"] == "create":
        st.markdown('<div class="sidebar-section-label">Product Setup</div>', unsafe_allow_html=True)

        # Image upload
        uploaded_file = st.file_uploader(
            "📸 Upload product photo",
            type=["jpg", "jpeg", "png", "webp"],
            help="Clear photo, clean background preferred",
            label_visibility="collapsed",
        )

        if uploaded_file:
            st.image(uploaded_file, caption="Your product", width=260)

        st.markdown("---")

        # Time input
        st.markdown("**⏱ Time spent**")
        time_hours = st.radio(
            "",
            options=["< 1 hr", "1–2 hrs", "2–4 hrs", "4–8 hrs", "8–16 hrs", "16+ hrs"],
            key="time_hours",
            label_visibility="collapsed",
            horizontal=False,
        )

        # Effort input
        st.markdown("**💪 Effort level**")
        effort_level = st.radio(
            "",
            options=["Easy", "Medium", "Hard"],
            key="effort_level",
            label_visibility="collapsed",
            horizontal=False,
        )

        # Cost input
        material_cost = st.number_input(
            "💰 Material cost (₹)",
            min_value=0,
            max_value=100000,
            value=200,
            step=50,
        )

        # Profit margin
        profit_margin = st.slider(
            "📈 Profit margin (%)",
            min_value=10,
            max_value=300,
            value=60,
            step=10,
        )

        # Writing style
        st.markdown("**✍️ Writing style**")
        writing_style = st.radio(
            "",
            options=["Luxury", "Minimal", "Playful", "Professional", "Warm"],
            key="writing_style",
            label_visibility="collapsed",
            horizontal=False,
        )

        st.markdown("---")

        # Generate button
        generate_clicked = st.button("✦ Generate Listing", use_container_width=True, type="primary")

        if generate_clicked:
            if not uploaded_file:
                st.warning("Please upload a product photo first.")
            elif not os.environ.get("OPENAI_API_KEY"):
                st.error("OpenAI API key missing in .env")
            else:
                image_bytes = uploaded_file.read()
                ext = uploaded_file.name.split(".")[-1].lower()
                image_type = "jpeg" if ext in ("jpg", "jpeg") else ext

                analysis = None
                listing = None
                image_url = None

                with st.spinner("🔍 Analyzing your product..."):
                    try:
                        analysis = run_product_analysis(image_bytes, image_type)
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
                        st.stop()

                with st.spinner("💡 Building your listing..."):
                    try:
                        listing = run_krea_listing(
                            analysis,
                            time_hours=time_hours,
                            effort_level=effort_level,
                            material_cost=material_cost,
                            profit_margin=profit_margin,
                            writing_style=writing_style,
                        )
                    except Exception as e:
                        st.error(f"Listing generation failed: {e}")
                        st.stop()

                with st.spinner("🎨 Generating ad image..."):
                    try:
                        image_url = generate_ad_image(listing)
                    except Exception as e:
                        st.warning(f"Image generation failed (listing is complete): {e}")

                # Save result
                st.session_state["current_result"] = {
                    "analysis": analysis,
                    "listing": listing,
                    "image_url": image_url,
                }

                # Save to history
                st.session_state["krea_history"].append({
                    "product_type": analysis.product_type,
                    "analysis": analysis,
                    "listing": listing,
                    "image_url": image_url,
                })

                # Switch to Results tab
                st.session_state["active_output_tab"] = 1
                st.success("✓ Listing generated!")
                st.rerun()

    # Theme toggle
    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section-label">Theme</div>', unsafe_allow_html=True)

    theme_col1, theme_col2 = st.columns(2)
    with theme_col1:
        if st.button("☀️ Light", key="theme_light", use_container_width=True):
            st.session_state["theme"] = "light"
            st.rerun()

    with theme_col2:
        if st.button("🌙 Dark", key="theme_dark", use_container_width=True):
            st.session_state["theme"] = "dark"
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# ── RIGHT SIDE: Main Content Area with Tabs
# ══════════════════════════════════════════════════════════════════════════════

if st.session_state["page"] == "create":
    # Create page with tabs for output
    st.markdown("""
    <div style="text-align:center; padding: 1.5rem 0;">
        <div style="font-size:2.2rem; font-weight:800; letter-spacing:-1px; color:#FF6B35;">
            Create Your Listing ✦
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Tabs for output
    if st.session_state["current_result"]:
        result = st.session_state["current_result"]
        analysis = result["analysis"]
        listing = result["listing"]
        image_url = result.get("image_url")

        tab1, tab2, tab3, tab4 = st.tabs(["📊 Analysis", "💰 Pricing", "📝 Content", "🖼️ Ad Image"])

        # ── TAB 1: Product Analysis ──
        with tab1:
            st.markdown('<div class="section-header">Product Intelligence</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Type:** {analysis.product_type}")
                st.markdown(f"**Material:** {analysis.material}")
                st.markdown(f"**Style:** {analysis.style}")

            with col_b:
                st.markdown("**Target Audience:**")
                st.info(analysis.target_audience)

            st.markdown("**Key Features:**")
            features_html = " ".join([f'<span class="feature-pill">✦ {f}</span>' for f in analysis.key_features])
            st.markdown(features_html, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── TAB 2: Pricing ──
        with tab2:
            st.markdown('<div class="section-header">Pricing Recommendation</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)

            st.markdown(f'<div class="price-badge">₹{listing.suggested_price:,}</div>', unsafe_allow_html=True)

            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Min</div>
                    <div class="metric-value">₹{listing.min_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m2:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Suggested</div>
                    <div class="metric-value" style="color:#FF6B35;">₹{listing.suggested_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m3:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Max</div>
                    <div class="metric-value">₹{listing.max_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("**Competitor Pricing**")
            if listing.competitors:
                fig = render_pricing_chart(listing.competitors, listing.suggested_price, is_dark)
                st.pyplot(fig)
                plt.close(fig)

                with st.expander("📌 Competitor References"):
                    for c in listing.competitors:
                        st.markdown(f"- **{c.platform}** — ₹{c.price_low:,}–₹{c.price_high:,}")

            with st.expander("🤔 Why this price?"):
                st.write(listing.pricing_reasoning)

            st.markdown('<div class="section-header">Market Opportunity</div>', unsafe_allow_html=True)
            st.success(listing.market_gap)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── TAB 3: Content ──
        with tab3:
            st.markdown('<div class="section-header">Product Description</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)
            st.code(listing.product_description, language="")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="section-header">Instagram Caption</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)
            st.code(listing.instagram_caption, language="")

            hashtag_text = "  ".join([f"#{h}" for h in listing.hashtags])
            st.markdown("**Hashtags:**")
            st.code(hashtag_text, language="")
            st.markdown('</div>', unsafe_allow_html=True)

        # ── TAB 4: Ad Image ──
        with tab4:
            if image_url:
                st.markdown('<div class="section-header">AI-Generated Ad Image</div>', unsafe_allow_html=True)
                st.markdown('<div class="krea-card">', unsafe_allow_html=True)
                st.image(image_url, use_container_width=True)
                st.caption(f"*Prompt: {listing.image_prompt[:100]}...*")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Image generation skipped or failed. All other outputs are ready to use.")

    else:
        st.info("📝 Fill out the form on the left and click 'Generate Listing' to see results here.")


elif st.session_state["page"] == "history":
    # History page
    st.markdown("""
    <div style="text-align:center; padding: 1.5rem 0;">
        <div style="font-size:2.2rem; font-weight:800; letter-spacing:-1px; color:#FF6B35;">
            Listing History 🕒
        </div>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.get("krea_history", [])

    if not history:
        st.info("No listings created yet. Go to Create Listing to get started!")
    else:
        for i, entry in enumerate(reversed(history), 1):
            a = entry["analysis"]
            l = entry["listing"]
            url = entry.get("image_url")
            idx = len(history) - i + 1

            st.markdown(f'<div class="krea-card">', unsafe_allow_html=True)
            st.markdown(f"### #{idx} — {a.product_type}")

            col_h1, col_h2 = st.columns([1, 2])
            with col_h1:
                if url:
                    st.image(url, width=160)
                else:
                    st.info("No image")

            with col_h2:
                st.markdown(f"**Suggested Price:** ₹{l.suggested_price:,}")
                st.markdown(f"**Target Audience:** {a.target_audience}")
                st.markdown(f"**Style:** {a.style}")
                st.markdown(f"**Description:** {l.product_description[:150]}...")

            st.markdown('</div>', unsafe_allow_html=True)


elif st.session_state["page"] == "about":
    # How to Use page
    st.markdown("""
    <div style="text-align:center; padding: 1.5rem 0;">
        <div style="font-size:2.2rem; font-weight:800; letter-spacing:-1px; color:#FF6B35;">
            How to Use Krea ℹ️
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="krea-card">', unsafe_allow_html=True)
    st.markdown("""
## Welcome to Krea

Krea is an AI-powered assistant that turns your handmade or artisan products into professional, ready-to-sell listings in minutes.

### 🎯 What Krea Does

- **Analyzes your product** from a photo using computer vision
- **Recommends a fair price** based on materials, effort, and market research
- **Identifies market opportunities** for your product
- **Generates compelling descriptions** for e-commerce platforms
- **Creates Instagram-ready captions** with relevant hashtags
- **Generates advertisement images** using AI

### 📋 How It Works

1. **Upload your product photo** on the left sidebar
2. **Fill in product details**: time spent, effort level, material cost, profit margin, writing style
3. **Click "Generate Listing"** and Krea analyzes your product in real-time
4. **View results in tabs**: Product analysis, pricing with competitors, descriptions, and AI-generated ad image
5. **Copy and use** across Etsy, Meesho, Instagram, or any platform

### 💡 Tips for Best Results

- Use clear, well-lit product photos
- Be honest about time and materials spent
- Choose a writing style that matches your brand
- The suggested price is a starting point — adjust based on your market

### 🌙 Dark/Light Mode

Toggle between themes in the sidebar to choose what's comfortable for you.

### ❓ Questions?

Krea uses AI to analyze your products. All results are suggestions. Always review and adjust based on your local market and competition.
    """)
    st.markdown('</div>', unsafe_allow_html=True)
