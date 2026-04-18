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
if "current_result" not in st.session_state:
    st.session_state["current_result"] = None

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Krea — AI Product Listing Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Determine theme ──────────────────────────────────────────────────────────
is_dark = st.session_state["theme"] == "dark"

# ── WCAG-compliant color system with dark/light mode ───────────────────────
theme_override = ""
if is_dark:
    theme_override = """
    <style>
    :root {
        --bg: #0F0F0F;
        --bg-secondary: #1A1A1A;
        --bg-card: #252525;
        --bg-accent: #2A1F1A;
        --text-primary: #F5F5F5;
        --text-secondary: #D0D0D0;
        --text-muted: #888888;
        --orange: #FF8C42;
        --orange-accent: #FF9A6B;
        --border: #333333;
        --btn-hover: #D46028;
        --shadow: 0 4px 20px rgba(0,0,0,0.6);
    }
    .stApp {
        background-color: #0F0F0F;
    }
    </style>
    """

# ── Professional CSS stylesheet ────────────────────────────────────────────
st.markdown("""
<style>
/* ── CSS Variables (Light Mode by default) ── */
:root {
    --bg: #FAFAFA;
    --bg-secondary: #F3F0ED;
    --bg-card: #FFFFFF;
    --bg-accent: #FFF8F4;
    --text-primary: #111111;
    --text-secondary: #444444;
    --text-muted: #777777;
    --orange: #FF6B35;
    --orange-accent: #C44B1A;
    --border: #E8E0D8;
    --border-strong: #D4C4B8;
    --btn-bg: #C0521A;
    --btn-text: #FFFFFF;
    --btn-hover: #A34016;
    --shadow: 0 2px 12px rgba(0,0,0,0.08);
    --shadow-lg: 0 8px 24px rgba(0,0,0,0.12);
}

/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ── Page background ── */
.stApp {
    background-color: var(--bg);
    color: var(--text-primary);
}

/* ── HEADER STYLING ── */
.header-container {
    background: linear-gradient(135deg, #FFFFFF, var(--bg-secondary));
    border-bottom: 2px solid var(--border);
    padding: 1.2rem 2rem;
    position: sticky;
    top: 0;
    z-index: 999;
    box-shadow: var(--shadow);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.header-brand {
    display: flex;
    align-items: center;
    gap: 1rem;
}

.header-logo {
    font-size: 1.8rem;
    font-weight: 800;
    color: var(--orange);
    letter-spacing: -0.5px;
}

.header-tagline {
    font-size: 0.85rem;
    color: var(--text-muted);
    font-weight: 500;
}

.header-nav {
    display: flex;
    gap: 2rem;
    align-items: center;
}

.header-nav-item {
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--text-secondary);
    cursor: pointer;
    padding: 0.5rem 1rem;
    border-radius: 8px;
    transition: all 0.2s ease;
    border: 2px solid transparent;
}

.header-nav-item:hover {
    color: var(--orange);
    background: var(--bg-accent);
}

.header-nav-item.active {
    color: var(--orange);
    border-bottom: 2px solid var(--orange);
}

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background-color: var(--bg-secondary);
    border-right: 1.5px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: var(--text-primary);
}

/* ── Sidebar section label ── */
.sidebar-section-label {
    font-size: 0.75rem;
    font-weight: 800;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 1.5rem;
    margin-bottom: 1rem;
    padding: 0 0.5rem;
}

.sidebar-divider {
    border: none;
    border-top: 1.5px solid var(--border);
    margin: 1.5rem 0;
    opacity: 0.6;
}

/* ── Button styling ── */
.stButton > button {
    background: linear-gradient(135deg, var(--btn-bg), #D4581E);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.75rem 1.8rem;
    font-weight: 700;
    font-size: 0.95rem;
    letter-spacing: 0.4px;
    transition: all 0.2s ease;
    box-shadow: var(--shadow);
    width: 100%;
    text-transform: uppercase;
}

.stButton > button:hover {
    background: var(--btn-hover);
    box-shadow: var(--shadow-lg);
    transform: translateY(-2px);
}

/* ── Radio / checkbox ── */
.stRadio > div {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 0.6rem;
}

.stRadio > div > label {
    background: var(--bg-card);
    border: 2px solid var(--border);
    border-radius: 10px;
    padding: 0.5rem 1.2rem;
    cursor: pointer;
    font-weight: 600;
    color: var(--text-primary);
    transition: all 0.15s ease;
    font-size: 0.9rem;
}

.stRadio > div > label:hover {
    border-color: var(--orange);
    color: var(--orange);
    background: var(--bg-accent);
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed var(--orange);
    border-radius: 12px;
    padding: 1.5rem;
    background: var(--bg-accent);
}

[data-testid="stFileUploader"] * {
    color: var(--text-primary) !important;
}

[data-testid="stFileUploader"] button {
    background: var(--btn-bg) !important;
    color: white !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    border: none !important;
    padding: 0.6rem 1.2rem !important;
}

[data-testid="stFileUploader"] button:hover {
    background: var(--btn-hover) !important;
}

/* ── Text input / number input ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div > select {
    background-color: var(--bg-card);
    color: var(--text-primary);
    border: 2px solid var(--border);
    border-radius: 8px;
    padding: 0.7rem;
    font-weight: 500;
}

.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stSelectbox > div > div > select:focus {
    border-color: var(--orange);
    box-shadow: 0 0 0 3px rgba(255, 107, 53, 0.1);
}

/* ── Slider ── */
.stSlider > div > div {
    color: var(--text-primary);
}

/* ── Tabs ── */
[data-baseweb="tab-list"] {
    border-bottom: 2px solid var(--border);
    gap: 1rem;
}

[data-baseweb="tab"] {
    color: var(--text-secondary);
    font-weight: 700;
    font-size: 0.95rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 1rem 1.5rem;
}

[aria-selected="true"] {
    color: var(--orange);
    border-bottom: 3px solid var(--orange);
}

/* ── Section header ── */
.section-header {
    color: var(--text-primary);
    font-size: 1rem;
    font-weight: 800;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-left: 0.8rem;
    border-left: 4px solid var(--orange);
}

/* ── Card styling ── */
.krea-card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.8rem;
    border-left: 5px solid var(--orange);
    box-shadow: var(--shadow);
    margin-bottom: 1.5rem;
    color: var(--text-primary);
    border: 1px solid var(--border);
}

/* ── Hero section ── */
.hero-section {
    text-align: center;
    padding: 2.5rem 2rem;
    background: linear-gradient(135deg, var(--bg-accent), var(--bg-secondary));
    border-radius: 16px;
    margin-bottom: 2rem;
    border: 1px solid var(--border);
}

.hero-title {
    font-size: 2.8rem;
    font-weight: 900;
    color: var(--orange);
    letter-spacing: -1px;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    font-size: 1.1rem;
    color: var(--text-secondary);
    font-weight: 500;
    margin-bottom: 1.5rem;
}

.hero-description {
    font-size: 0.95rem;
    color: var(--text-muted);
    line-height: 1.6;
    max-width: 600px;
    margin: 0 auto;
}

/* ── Price badge ── */
.price-badge {
    display: inline-block;
    background: linear-gradient(135deg, var(--btn-bg), #D4581E);
    color: white;
    border-radius: 12px;
    padding: 0.8rem 1.6rem;
    font-size: 2rem;
    font-weight: 900;
    margin: 1rem 0;
    box-shadow: var(--shadow-lg);
}

/* ── Feature pill ── */
.feature-pill {
    display: inline-block;
    background: var(--bg-accent);
    border: 1.5px solid var(--border);
    color: var(--orange);
    border-radius: 20px;
    padding: 0.4rem 1rem;
    font-size: 0.85rem;
    font-weight: 600;
    margin: 0.3rem 0.3rem;
}

/* ── Metric box ── */
.metric-box {
    background: var(--bg-accent);
    border: 1.5px solid var(--border);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    text-align: center;
    transition: all 0.2s ease;
}

.metric-box:hover {
    border-color: var(--orange);
    box-shadow: var(--shadow);
}

.metric-label {
    font-size: 0.7rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.6px;
    font-weight: 700;
    margin-bottom: 0.5rem;
}

.metric-value {
    font-size: 1.4rem;
    font-weight: 900;
    color: var(--text-primary);
}

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1.5px solid var(--border);
    border-radius: 10px;
    background: var(--bg-card);
}

/* ── Markdown text ── */
.stMarkdown {
    color: var(--text-primary);
}

/* ── Link color ── */
a {
    color: var(--orange-accent);
    font-weight: 600;
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

/* ── FOOTER STYLING ── */
.footer-container {
    background: var(--bg-secondary);
    border-top: 1.5px solid var(--border);
    padding: 2rem;
    margin-top: 3rem;
    color: var(--text-secondary);
    font-size: 0.9rem;
}

.footer-content {
    max-width: 1200px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2rem;
}

.footer-section h4 {
    color: var(--text-primary);
    font-weight: 700;
    margin-bottom: 1rem;
    font-size: 0.95rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.footer-section ul {
    list-style: none;
    padding: 0;
}

.footer-section li {
    margin-bottom: 0.5rem;
}

.footer-section a {
    color: var(--text-secondary);
    transition: color 0.2s ease;
}

.footer-section a:hover {
    color: var(--orange);
}

.footer-divider {
    border-top: 1px solid var(--border);
    margin-top: 2rem;
    padding-top: 1.5rem;
    text-align: center;
    color: var(--text-muted);
}

/* ── Input label styling ── */
.stTextInput > label,
.stNumberInput > label,
.stSlider > label {
    font-weight: 700;
    color: var(--text-primary);
    font-size: 0.95rem;
}

/* ── Success/Info/Warning styling ── */
.stSuccess {
    background-color: rgba(76, 175, 80, 0.1);
    border-left: 4px solid #4CAF50;
}

.stInfo {
    background-color: rgba(33, 150, 243, 0.1);
    border-left: 4px solid #2196F3;
}

.stWarning {
    background-color: rgba(255, 152, 0, 0.1);
    border-left: 4px solid #FF9800;
}

.stError {
    background-color: rgba(244, 67, 54, 0.1);
    border-left: 4px solid #F44336;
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

    fig, ax = plt.subplots(figsize=(8, len(platforms) * 0.9))
    bg_color = "#1A1A1A" if is_dark else "#FAFAFA"
    text_color = "#F5F5F5" if is_dark else "#111111"
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    y_pos = np.arange(len(platforms))
    bar_color = "#FF9A6B" if is_dark else "#FFD4C2"
    bars = ax.barh(y_pos, ranges, left=lows, color=bar_color, edgecolor="#FF6B35", linewidth=2, height=0.6)

    ax.axvline(x=suggested_price, color="#FF6B35", linewidth=3, linestyle="--", label=f"Your Price: ₹{suggested_price:,}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(platforms, fontsize=10, fontweight=600, color=text_color)
    ax.set_xlabel("Price (₹)", fontsize=10, fontweight=700, color=text_color)
    ax.tick_params(colors=text_color, labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor("#FF6B35")
        spine.set_linewidth(1.5)

    ax.legend(fontsize=9, loc="lower right", framealpha=0.95)
    plt.tight_layout()
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# ── TOP HEADER
# ══════════════════════════════════════════════════════════════════════════════

# Header with branding, navigation and theme toggle
st.markdown('<div class="header-container">', unsafe_allow_html=True)

col_brand, col_nav_buttons, col_theme = st.columns([2, 2.5, 0.5])

with col_brand:
    st.markdown("""
    <div class="header-brand">
        <div class="header-logo">✦ Krea</div>
        <div class="header-tagline">AI Product Listing Assistant</div>
    </div>
    """, unsafe_allow_html=True)

with col_nav_buttons:
    nav_col1, nav_col2, nav_col3 = st.columns(3)

    with nav_col1:
        if st.button("📸 Create", key="nav_create_btn", use_container_width=True):
            st.session_state["page"] = "create"
            st.rerun()

    with nav_col2:
        if st.button("🕒 History", key="nav_history_btn", use_container_width=True):
            st.session_state["page"] = "history"
            st.rerun()

    with nav_col3:
        if st.button("ℹ️ About", key="nav_about_btn", use_container_width=True):
            st.session_state["page"] = "about"
            st.rerun()

with col_theme:
    theme_col1, theme_col2 = st.columns(2)

    with theme_col1:
        if st.button("☀️", key="header_light", help="Light Mode", use_container_width=True):
            st.session_state["theme"] = "light"
            st.rerun()

    with theme_col2:
        if st.button("🌙", key="header_dark", help="Dark Mode", use_container_width=True):
            st.session_state["theme"] = "dark"
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# ── LEFT SIDEBAR: Input Form
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown('<div class="sidebar-section-label">Product Setup</div>', unsafe_allow_html=True)

    # Image upload (multiple files)
    uploaded_files = st.file_uploader(
        "📸 Upload Product Photos",
        type=["jpg", "jpeg", "png", "webp"],
        help="Upload one or more product photos",
        label_visibility="collapsed",
        accept_multiple_files=True,
    )

    # Display uploaded files
    if uploaded_files:
        st.markdown(f"**📁 {len(uploaded_files)} file(s) uploaded**")

        # Create tabs to view each file
        if len(uploaded_files) == 1:
            st.image(uploaded_files[0], caption="Your Product", use_container_width=True, width=260)
            selected_file_idx = 0
        else:
            # Let user select which file to process
            file_names = [f.name for f in uploaded_files]
            selected_name = st.selectbox(
                "Select file to process:",
                options=file_names,
                label_visibility="collapsed",
            )
            selected_file_idx = file_names.index(selected_name)

            # Show selected file preview
            st.image(uploaded_files[selected_file_idx], caption=f"Selected: {selected_name}", use_container_width=True, width=260)

        # Store selected file for processing
        uploaded_file = uploaded_files[selected_file_idx]
    else:
        uploaded_file = None
        selected_file_idx = 0

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    # Form inputs
    st.markdown("**⏱ How much time did you spend?**")
    time_hours = st.radio(
        "",
        options=["< 1 hour", "1–2 hours", "2–4 hours", "4–8 hours", "8–16 hours", "16+ hours"],
        key="time_hours",
        label_visibility="collapsed",
        horizontal=False,
    )

    st.markdown("**💪 Effort Level**")
    effort_level = st.radio(
        "",
        options=["Easy", "Medium", "Hard"],
        key="effort_level",
        label_visibility="collapsed",
        horizontal=False,
    )

    st.markdown("**💰 Material / Production Cost (₹)**")
    material_cost = st.number_input(
        "",
        min_value=0,
        max_value=100000,
        value=200,
        step=50,
        label_visibility="collapsed",
    )

    st.markdown("**📈 Desired Profit Margin (%)**")
    profit_margin = st.slider(
        "",
        min_value=10,
        max_value=300,
        value=60,
        step=10,
        label_visibility="collapsed",
    )

    st.markdown("**✍️ Writing Style for Captions**")
    writing_style = st.radio(
        "",
        options=["Luxury", "Minimal", "Playful", "Professional", "Warm"],
        key="writing_style",
        label_visibility="collapsed",
        horizontal=False,
    )

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    # Generate button
    generate_clicked = st.button("✦ Generate Listing", use_container_width=True, type="primary")

    if generate_clicked:
        if not uploaded_file:
            st.warning("📸 Please upload a product photo first")
        elif not os.environ.get("GEMINI_API_KEY"):
            st.error("🔑 API key not found. Check your .env file")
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
                    st.error(f"Analysis failed: {str(e)[:100]}")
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
                    st.error(f"Listing generation failed: {str(e)[:100]}")
                    st.stop()

            with st.spinner("🎨 Generating ad image..."):
                try:
                    image_url = generate_ad_image(listing)
                except Exception as e:
                    st.warning(f"Image generation skipped: {str(e)[:80]}")

            st.session_state["current_result"] = {
                "analysis": analysis,
                "listing": listing,
                "image_url": image_url,
            }

            st.session_state["krea_history"].append({
                "product_type": analysis.product_type,
                "analysis": analysis,
                "listing": listing,
                "image_url": image_url,
            })

            st.session_state["page"] = "create"
            st.success("✅ Listing generated successfully!")
            st.rerun()



# ══════════════════════════════════════════════════════════════════════════════
# ── MAIN CONTENT AREA (Right Side)
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("---")

# ── PAGES ────────────────────────────────────────────────────────────────────

if st.session_state["page"] == "create":
    # Hero section
    st.markdown("""
    <div class="hero-section">
        <div class="hero-title">✦ Create Your Listing</div>
        <div class="hero-subtitle">Turn Your Product Into a Ready-to-Sell Listing</div>
        <div class="hero-description">
            Fill out the form on the left and watch as AI analyzes your product,
            suggests pricing, and generates professional descriptions in seconds.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state["current_result"]:
        result = st.session_state["current_result"]
        analysis = result["analysis"]
        listing = result["listing"]
        image_url = result.get("image_url")

        # Tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Analysis", "💰 Pricing", "📝 Content", "🖼️ Ad Image"])

        with tab1:
            st.markdown('<div class="section-header">Product Intelligence</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Product Type:** {analysis.product_type}")
                st.markdown(f"**Material:** {analysis.material}")
                st.markdown(f"**Visual Style:** {analysis.style}")

            with col_b:
                st.markdown("**👥 Target Audience**")
                st.info(analysis.target_audience)

            st.markdown("**✨ Key Features**")
            features_html = " ".join([f'<span class="feature-pill">{f}</span>' for f in analysis.key_features])
            st.markdown(features_html, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab2:
            st.markdown('<div class="section-header">Pricing Recommendation</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)

            st.markdown(f'<div class="price-badge">₹{listing.suggested_price:,}</div>', unsafe_allow_html=True)

            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Minimum</div>
                    <div class="metric-value">₹{listing.min_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m2:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Recommended</div>
                    <div class="metric-value" style="color:#FF6B35;">₹{listing.suggested_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m3:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-label">Maximum</div>
                    <div class="metric-value">₹{listing.max_price:,}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("**📊 Competitor Price Comparison**")
            if listing.competitors:
                fig = render_pricing_chart(listing.competitors, listing.suggested_price, is_dark)
                st.pyplot(fig, use_container_width=True)
                plt.close(fig)

                with st.expander("📌 View Competitor References"):
                    for c in listing.competitors:
                        st.markdown(f"• **{c.platform}** — ₹{c.price_low:,} to ₹{c.price_high:,}")

            with st.expander("🤔 Why This Price? (Pricing Reasoning)"):
                st.write(listing.pricing_reasoning)

            st.markdown("**🎯 Market Opportunity**")
            st.success(listing.market_gap)
            st.markdown('</div>', unsafe_allow_html=True)

        with tab3:
            st.markdown('<div class="section-header">📄 Product Description</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)
            st.markdown("*Copy and paste on Etsy, Meesho, or any listing platform:*")
            st.code(listing.product_description, language="markdown")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="section-header">📱 Instagram Caption</div>', unsafe_allow_html=True)
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)
            st.code(listing.instagram_caption, language="markdown")

            hashtag_text = " ".join([f"#{h}" for h in listing.hashtags])
            st.markdown("**Hashtags (Ready to Copy):**")
            st.code(hashtag_text, language="text")
            st.markdown('</div>', unsafe_allow_html=True)

        with tab4:
            if image_url:
                st.markdown('<div class="section-header">🎨 AI-Generated Ad Image</div>', unsafe_allow_html=True)
                st.markdown('<div class="krea-card">', unsafe_allow_html=True)
                st.image(image_url, use_container_width=True)
                st.caption(f"*Generated using: {listing.image_prompt[:100]}...*")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("💡 Image generation was skipped. All other outputs are ready to use!")

    else:
        st.info("👈 Fill out the form on the left and click 'Generate Listing' to see your results here!")


elif st.session_state["page"] == "history":
    st.markdown("""
    <div class="hero-section">
        <div class="hero-title">📜 Listing History</div>
        <div class="hero-subtitle">Your Past Generations</div>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.get("krea_history", [])

    if not history:
        st.info("📝 No listings created yet. Start by creating one!")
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
                    st.image(url, use_container_width=True, width=160)
                else:
                    st.info("No image")

            with col_h2:
                st.markdown(f"**Suggested Price:** ₹{l.suggested_price:,}")
                st.markdown(f"**Target Audience:** {a.target_audience}")
                st.markdown(f"**Style:** {a.style}")
                st.markdown(f"**Description:** {l.product_description[:130]}...")

            st.markdown('</div>', unsafe_allow_html=True)


elif st.session_state["page"] == "about":
    st.markdown("""
    <div class="hero-section">
        <div class="hero-title">ℹ️ How Krea Works</div>
        <div class="hero-subtitle">Your AI Product Listing Assistant</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="krea-card">', unsafe_allow_html=True)
    st.markdown("""
## About Krea

Krea is an intelligent product listing assistant that uses AI to help small business owners and artisans turn their handmade products into professional, ready-to-sell listings in minutes.

### 🎯 What Krea Does

✓ **Analyzes Your Product** — Computer vision technology understands what you're selling
✓ **Suggests Pricing** — AI-powered pricing based on materials, effort, and market research
✓ **Identifies Opportunities** — Finds market gaps where your product can shine
✓ **Generates Descriptions** — Creates compelling product descriptions for any platform
✓ **Creates Captions** — Instagram-ready captions with relevant hashtags
✓ **Generates Images** — AI-created advertisement-style product photos

### 📋 How to Use

1. **Upload** a clear photo of your product
2. **Enter** basic info (time, effort, cost, profit margin, writing style)
3. **Generate** and watch the magic happen
4. **Copy & Use** descriptions, captions, and images across any platform

### 💡 Tips for Best Results

- ✓ Use well-lit, clear product photos
- ✓ Be honest about time and materials spent
- ✓ Choose a writing style that matches your brand
- ✓ The suggested price is a starting point — adjust based on your market

### 🌍 Supported Platforms

Use Krea-generated content on: Etsy, Meesho, Shopify, Instagram, Facebook, Flipkart, and more!

### ❓ Have Questions?

All results are AI-generated suggestions. Always review and adjust pricing based on your local market and competition.

---

**Built with ❤️ using AI** | **Made for small business owners by makers**
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# ── FOOTER
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("---")

st.markdown("""
<div class="footer-container">
    <div class="footer-content">
        <div class="footer-section">
            <h4>✦ Krea</h4>
            <p>AI-powered product listing assistant for small businesses and makers.</p>
        </div>

        <div class="footer-section">
            <h4>Features</h4>
            <ul>
                <li><a href="#">Product Analysis</a></li>
                <li><a href="#">Smart Pricing</a></li>
                <li><a href="#">Description Generator</a></li>
                <li><a href="#">Image Generation</a></li>
            </ul>
        </div>

        <div class="footer-section">
            <h4>Resources</h4>
            <ul>
                <li><a href="#">Documentation</a></li>
                <li><a href="#">Blog</a></li>
                <li><a href="#">Support</a></li>
                <li><a href="#">Contact</a></li>
            </ul>
        </div>
    </div>

    <div class="footer-divider">
        <p>&copy; 2026 Krea. All rights reserved. | Made for makers, by makers.</p>
    </div>
</div>
""", unsafe_allow_html=True)
