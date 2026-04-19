"""
Krea pipeline — AI Product Listing Assistant

This file orchestrates three AI steps to turn a product image + seller inputs
into a complete, ready-to-sell listing package.

Step 1: Vision analysis  → what is the product?
Step 2: Listing content  → pricing, description, caption, image prompt
Step 3: Image generation → advertisement-style product photo (DALL-E 3)
"""

import os
from services.llm_helper import call_with_image_structured, call_structured_json, generate_product_image
from pipelines.schemas import ProductAnalysis, KreaListing


def read_prompt(filename: str) -> str:
    """Reads a system prompt from the prompts/ directory."""
    try:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        path = os.path.join(base_dir, "prompts", filename)
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def run_product_analysis(image_bytes: bytes, image_type: str) -> ProductAnalysis:
    """Step 1: Analyze the product image and extract structured product info.

    image_bytes: raw bytes from the uploaded file
    image_type:  'jpeg', 'png', 'webp', etc.
    """
    instructions = read_prompt("3_product_analysis.md")
    prompt = f"System Instructions:\n{instructions}\n\nPlease analyze this product image carefully and return the structured information requested."
    return call_with_image_structured(image_bytes, image_type, prompt, ProductAnalysis)


def run_krea_listing(
    analysis: ProductAnalysis,
    time_hours: str,
    effort_level: str,
    material_cost: int,
    profit_margin: int,
    writing_style: str,
) -> KreaListing:
    """Step 2: Generate pricing, listing content, and DALL-E image prompt.

    Takes the product analysis from Step 1 plus the seller's business inputs.
    """
    instructions = read_prompt("4_krea_listing.md")

    # Build a rich context string from the product analysis
    analysis_context = f"""
Product Type: {analysis.product_type}
Material: {analysis.material}
Style: {analysis.style}
Target Audience: {analysis.target_audience}
Key Features: {", ".join(analysis.key_features)}
""".strip()

    # Build the seller's business inputs context
    seller_context = f"""
Time spent making this product: {time_hours}
Effort level: {effort_level}
Material / production cost: ₹{material_cost}
Desired profit margin: {profit_margin}%
Preferred writing style: {writing_style}
""".strip()

    full_prompt = (
        f"System Instructions:\n{instructions}\n\n"
        f"Product Analysis:\n{analysis_context}\n\n"
        f"Seller Inputs:\n{seller_context}"
    )

    return call_structured_json(full_prompt, KreaListing)


def generate_ad_images(listing: KreaListing) -> list[str]:
    """Step 3: Generate 4 advertisement-style product images using DALL-E 3.

    Returns a list of 4 image URLs (one for each view).
    """
    image_urls = []
    for prompt in listing.image_prompts:
        url = generate_product_image(prompt)
        image_urls.append(url)
    return image_urls


def run_krea(
    image_bytes: bytes,
    image_type: str,
    time_hours: str,
    effort_level: str,
    material_cost: int,
    profit_margin: int,
    writing_style: str,
) -> tuple[ProductAnalysis, KreaListing, list[str]]:
    """Full Krea pipeline. Returns (analysis, listing, image_urls).

    Call each step separately in app.py so you can show progress spinners
    between steps. This function is provided as a convenience if you need
    everything in one call.
    """
    analysis = run_product_analysis(image_bytes, image_type)
    listing = run_krea_listing(analysis, time_hours, effort_level, material_cost, profit_margin, writing_style)
    image_urls = generate_ad_images(listing)
    return analysis, listing, image_urls
