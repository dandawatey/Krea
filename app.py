import streamlit as st
import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from dotenv import load_dotenv

from pipelines.krea import run_product_analysis, run_krea_listing, generate_ad_image

# Load environment variables (API keys)
load_dotenv()

# ── Page configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Krea — AI Product Listing",
    page_icon="✦",
    layout="centered",
)

# ── Orange brand theme ─────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts & Base ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Background ── */
.stApp {
    background-color: #FFF8F4;
}

/* ── Primary buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #FF6B35, #FF8C42);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 1.8rem;
    font-weight: 600;
    font-size: 1rem;
    letter-spacing: 0.3px;
    transition: all 0.2s ease;
    box-shadow: 0 4px 14px rgba(255, 107, 53, 0.35);
}
.stButton > button:hover {
    background: linear-gradient(135deg, #E85A25, #FF6B35);
    box-shadow: 0 6px 20px rgba(255, 107, 53, 0.5);
    transform: translateY(-1px);
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed #FF6B35;
    border-radius: 16px;
    padding: 1rem;
    background: #FFF3ED;
}

/* ── Radio chips ── */
.stRadio > div {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.stRadio > div > label {
    background: #FFFFFF;
    border: 2px solid #FFD4C2;
    border-radius: 20px;
    padding: 0.4rem 1rem;
    cursor: pointer;
    font-weight: 500;
    color: #444;
    transition: all 0.15s ease;
}
.stRadio > div > label:hover {
    border-color: #FF6B35;
    color: #FF6B35;
}
.stRadio > div > label[data-testid="stMarkdownContainer"] {
    display: flex;
    align-items: center;
}

/* ── Section cards ── */
.krea-card {
    background: white;
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    border-left: 5px solid #FF6B35;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin-bottom: 1.2rem;
}

/* ── Price badge ── */
.price-badge {
    display: inline-block;
    background: linear-gradient(135deg, #FF6B35, #FF8C42);
    color: white;
    border-radius: 14px;
    padding: 0.5rem 1.4rem;
    font-size: 1.8rem;
    font-weight: 700;
    margin: 0.5rem 0;
    box-shadow: 0 4px 14px rgba(255, 107, 53, 0.3);
}

/* ── Feature pill ── */
.feature-pill {
    display: inline-block;
    background: #FFF3ED;
    border: 1.5px solid #FFD4C2;
    color: #C44B1A;
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.85rem;
    font-weight: 500;
    margin: 0.2rem 0.2rem;
}

/* ── Section header ── */
.section-header {
    color: #FF6B35;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* ── Metric strip ── */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 0.8rem 0;
}
.metric-box {
    flex: 1;
    background: #FFF8F4;
    border: 1.5px solid #FFD4C2;
    border-radius: 12px;
    padding: 0.8rem 1rem;
    text-align: center;
}
.metric-label {
    font-size: 0.75rem;
    color: #999;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.metric-value {
    font-size: 1.2rem;
    font-weight: 700;
    color: #333;
}

/* ── Divider ── */
hr {
    border: none;
    border-top: 1.5px solid #FFE8DC;
    margin: 1.5rem 0;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1.5px solid #FFD4C2;
    border-radius: 12px;
    background: white;
}

/* ── History badge ── */
.history-badge {
    background: #FF6B35;
    color: white;
    border-radius: 50%;
    width: 22px;
    height: 22px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    font-weight: 700;
    margin-left: 6px;
}
</style>
""", unsafe_allow_html=True)


# ── Helper: competitor pricing chart ──────────────────────────────────────────
def render_pricing_chart(competitors, suggested_price):
    """Draw a horizontal bar chart of competitor price ranges vs suggested price."""
    platforms = [c.platform for c in competitors]
    lows = [c.price_low for c in competitors]
    highs = [c.price_high for c in competitors]
    ranges = [h - l for l, h in zip(lows, highs)]

    fig, ax = plt.subplots(figsize=(7, len(platforms) * 0.85 + 1))
    fig.patch.set_facecolor("#FFF8F4")
    ax.set_facecolor("#FFF8F4")

    y_pos = np.arange(len(platforms))
    bars = ax.barh(y_pos, ranges, left=lows, color="#FFD4C2", edgecolor="#FF6B35", linewidth=1.2, height=0.55)

    # Suggested price line
    ax.axvline(x=suggested_price, color="#FF6B35", linewidth=2.5, linestyle="--", label=f"Your Price ₹{suggested_price:,}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(platforms, fontsize=9)
    ax.set_xlabel("Price (₹)", fontsize=9)
    ax.tick_params(colors="#555")
    for spine in ax.spines.values():
        spine.set_edgecolor("#FFE8DC")

    orange_patch = mpatches.Patch(color="#FFD4C2", label="Competitor range")
    ax.legend(handles=[orange_patch, plt.Line2D([0], [0], color="#FF6B35", linewidth=2.5, linestyle="--", label=f"Your Price ₹{suggested_price:,}")],
              fontsize=8, framealpha=0.9, loc="lower right")

    # Price labels on bars
    for i, (low, high) in enumerate(zip(lows, highs)):
        ax.text(low - 10, i, f"₹{low:,}", va="center", ha="right", fontsize=8, color="#888")
        ax.text(high + 10, i, f"₹{high:,}", va="center", ha="left", fontsize=8, color="#888")

    plt.tight_layout()
    return fig


# ── Initialise session history ─────────────────────────────────────────────────
if "krea_history" not in st.session_state:
    st.session_state["krea_history"] = []


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 2rem 0 1rem 0;">
    <div style="font-size:3rem; font-weight:800; letter-spacing:-1px; color:#FF6B35;">
        Krea ✦
    </div>
    <div style="color:#888; font-size:1rem; margin-top:0.3rem;">
        AI-powered product listing assistant for small businesses
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)


# ── Step 1: Upload image ───────────────────────────────────────────────────────
st.markdown('<div class="section-header">📸 Upload your product photo</div>', unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "",
    type=["jpg", "jpeg", "png", "webp"],
    help="Upload a clear photo of your product. A clean background works best.",
)

if uploaded_file:
    st.image(uploaded_file, caption="Your product", width=280)

st.markdown("<hr>", unsafe_allow_html=True)


# ── Step 2: Business inputs ────────────────────────────────────────────────────
st.markdown('<div class="section-header">📝 Tell us about your product</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("**⏱ Time spent making it**")
    time_hours = st.radio(
        "",
        options=["< 1 hr", "1–2 hrs", "2–4 hrs", "4–8 hrs", "8–16 hrs", "16+ hrs"],
        key="time_hours",
        label_visibility="collapsed",
        horizontal=True,
    )

with col2:
    st.markdown("**💪 Effort level**")
    effort_level = st.radio(
        "",
        options=["Easy", "Medium", "Hard"],
        key="effort_level",
        label_visibility="collapsed",
        horizontal=True,
    )

col3, col4 = st.columns(2)

with col3:
    material_cost = st.number_input(
        "💰 Material / production cost (₹)",
        min_value=0,
        max_value=100000,
        value=200,
        step=50,
        help="How much did raw materials cost you?",
    )

with col4:
    profit_margin = st.slider(
        "📈 Desired profit margin (%)",
        min_value=10,
        max_value=300,
        value=60,
        step=10,
        help="How much profit do you want on top of your costs?",
    )

st.markdown("**✍️ Writing style for captions & descriptions**")
writing_style = st.radio(
    "",
    options=["Luxury", "Minimal", "Playful", "Professional", "Warm"],
    key="writing_style",
    label_visibility="collapsed",
    horizontal=True,
)

st.markdown("<hr>", unsafe_allow_html=True)


# ── Generate button ────────────────────────────────────────────────────────────
generate_clicked = st.button("✦ Generate My Listing", use_container_width=True)

if generate_clicked:
    if not uploaded_file:
        st.warning("Please upload a product photo first.")
    elif not os.environ.get("OPENAI_API_KEY"):
        st.error("OpenAI API key not found. Add it to your .env file.")
    else:
        image_bytes = uploaded_file.read()
        # Detect image type from file extension
        ext = uploaded_file.name.split(".")[-1].lower()
        image_type = "jpeg" if ext in ("jpg", "jpeg") else ext

        analysis = None
        listing = None
        image_url = None

        # ── Step 1: Analyze image ──────────────────────────────────────────────
        with st.spinner("🔍 Analyzing your product..."):
            try:
                analysis = run_product_analysis(image_bytes, image_type)
                st.success("Product analyzed!")
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

        # ── Step 2: Build listing ──────────────────────────────────────────────
        with st.spinner("💡 Building your listing, pricing & captions..."):
            try:
                listing = run_krea_listing(
                    analysis,
                    time_hours=time_hours,
                    effort_level=effort_level,
                    material_cost=material_cost,
                    profit_margin=profit_margin,
                    writing_style=writing_style,
                )
                st.success("Listing ready!")
            except Exception as e:
                st.error(f"Listing generation failed: {e}")
                st.stop()

        # ── Step 3: Generate ad image ──────────────────────────────────────────
        with st.spinner("🎨 Generating your advertisement image..."):
            try:
                image_url = generate_ad_image(listing)
                st.success("Ad image generated!")
            except Exception as e:
                st.warning(f"Image generation failed (listing is still complete): {e}")

        # Save to history
        st.session_state["krea_history"].append({
            "product_type": analysis.product_type,
            "analysis": analysis,
            "listing": listing,
            "image_url": image_url,
        })

        # ─────────────────────────────────────────────────────────────────────
        # RESULTS
        # ─────────────────────────────────────────────────────────────────────
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align:center; color:#FF6B35; font-size:1.4rem; font-weight:700; margin-bottom:1rem;">
            ✦ Your Listing is Ready
        </div>
        """, unsafe_allow_html=True)

        # ── Product analysis card ──────────────────────────────────────────────
        st.markdown('<div class="krea-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">🧠 Product Intelligence</div>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"**Type:** {analysis.product_type}")
            st.markdown(f"**Material:** {analysis.material}")
            st.markdown(f"**Style:** {analysis.style}")
        with col_b:
            st.markdown(f"**Target Audience:**")
            st.info(analysis.target_audience)

        st.markdown("**Key Features:**")
        features_html = " ".join([f'<span class="feature-pill">✦ {f}</span>' for f in analysis.key_features])
        st.markdown(features_html, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Pricing card ───────────────────────────────────────────────────────
        st.markdown('<div class="krea-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">💰 Pricing Recommendation</div>', unsafe_allow_html=True)

        st.markdown(
            f'<div class="price-badge">₹{listing.suggested_price:,}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="metric-row">
                <div class="metric-box">
                    <div class="metric-label">Min Price</div>
                    <div class="metric-value">₹{listing.min_price:,}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">Suggested</div>
                    <div class="metric-value" style="color:#FF6B35;">₹{listing.suggested_price:,}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">Max Price</div>
                    <div class="metric-value">₹{listing.max_price:,}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Competitor pricing chart
        st.markdown("**Competitor Pricing Comparison**")
        if listing.competitors:
            fig = render_pricing_chart(listing.competitors, listing.suggested_price)
            st.pyplot(fig)
            plt.close(fig)

            with st.expander("📌 Competitor References"):
                for c in listing.competitors:
                    st.markdown(f"- **{c.platform}** — ₹{c.price_low:,}–₹{c.price_high:,} · `{c.reference}`")

        with st.expander("🤔 Why this price?"):
            st.write(listing.pricing_reasoning)

        st.markdown('</div>', unsafe_allow_html=True)

        # ── Market gap ─────────────────────────────────────────────────────────
        st.markdown('<div class="krea-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">🎯 Market Opportunity</div>', unsafe_allow_html=True)
        st.success(listing.market_gap)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Product description ────────────────────────────────────────────────
        st.markdown('<div class="krea-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">📄 Product Description</div>', unsafe_allow_html=True)
        st.markdown("*Copy the text below — use it on Etsy, Instagram, or any listing site:*")
        st.code(listing.product_description, language="")
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Instagram caption ──────────────────────────────────────────────────
        st.markdown('<div class="krea-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">📱 Instagram Caption</div>', unsafe_allow_html=True)
        st.code(listing.instagram_caption, language="")

        hashtag_text = "  ".join([f"#{h}" for h in listing.hashtags])
        st.markdown("**Hashtags:**")
        st.code(hashtag_text, language="")
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Generated ad image ─────────────────────────────────────────────────
        if image_url:
            st.markdown('<div class="krea-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-header">🖼️ AI-Generated Ad Image</div>', unsafe_allow_html=True)
            st.image(image_url, caption="Generated advertisement-style product image", use_container_width=True)
            st.caption(f"*Image prompt used: {listing.image_prompt[:120]}...*")
            st.markdown('</div>', unsafe_allow_html=True)


# ── Session history ────────────────────────────────────────────────────────────
history = st.session_state.get("krea_history", [])
if history:
    st.markdown("<hr>", unsafe_allow_html=True)
    count = len(history)
    with st.expander(f"🕒 Generation History  ({count} listing{'s' if count > 1 else ''})"):
        for i, entry in enumerate(reversed(history), 1):
            a = entry["analysis"]
            l = entry["listing"]
            url = entry.get("image_url")

            st.markdown(f"### #{count - i + 1} — {a.product_type}")
            col_h1, col_h2 = st.columns([1, 2])
            with col_h1:
                if url:
                    st.image(url, width=160)
            with col_h2:
                st.markdown(f"**Suggested Price:** ₹{l.suggested_price:,}")
                st.markdown(f"**Audience:** {a.target_audience}")
                st.markdown(f"**Style:** {a.style}")
                st.caption(l.product_description[:200] + "...")
            if i < count:
                st.markdown("---")
