from pydantic import BaseModel, Field

# This file is where you define the data structures (schemas) you want the AI to return.
# Think of it like a strict form the AI must fill out.

class RepoQuestionResponse(BaseModel):
    """Schema for answering questions about the repository."""
    answer: str = Field(description="The main answer to the question.")
    suggested_next_question: str = Field(description="A short, helpful follow-up question the student could ask.")
    files_to_look_at: list[str] = Field(description="List of filenames relevant to the student's question (e.g., ['app.py', 'README.md'])")

class AppBootstrapperResponse(BaseModel):
    """Schema for bootstrapping a new app from the student's idea."""
    app_name: str = Field(description="A catchy name for the student's idea.")
    antigravity_prompt: str = Field(description="The exact system prompt the student should use in Antigravity to build this app.")
    encouragement: str = Field(description="A short, encouraging sentence for the student.")


# ── Krea: AI Product Listing Assistant ────────────────────────────────────────

class ProductAnalysis(BaseModel):
    """What the AI infers by looking at the uploaded product image."""
    product_type: str = Field(description="What kind of product this is, e.g. 'handmade soy candle'")
    material: str = Field(description="Main materials or ingredients visible in the image")
    style: str = Field(description="Visual style or aesthetic, e.g. 'minimalist, earthy tones'")
    target_audience: str = Field(description="Who would most likely buy this product, e.g. 'women aged 25–40 interested in home decor'")
    key_features: list[str] = Field(description="3–5 standout features or selling points of this product")


class CompetitorData(BaseModel):
    """Simulated competitor pricing reference for one platform."""
    platform: str = Field(description="Name of the platform or store, e.g. 'Etsy India'")
    price_low: int = Field(description="Lower end of typical price range on this platform, in Indian Rupees")
    price_high: int = Field(description="Upper end of typical price range on this platform, in Indian Rupees")
    reference: str = Field(description="A realistic example URL or search query hint, e.g. 'etsy.com/in/search?q=soy+candle'")


class KreaListing(BaseModel):
    """Complete listing package: pricing, content, and image generation prompt."""
    suggested_price: int = Field(description="The ideal selling price in Indian Rupees (₹)")
    min_price: int = Field(description="Minimum acceptable price in Indian Rupees (₹)")
    max_price: int = Field(description="Maximum price the market can support in Indian Rupees (₹)")
    pricing_reasoning: str = Field(description="2–3 sentence explanation of why this price was chosen")
    market_gap: str = Field(description="One clear opportunity or underserved niche this product could own")
    competitors: list[CompetitorData] = Field(description="3–4 competitor platforms with their typical price ranges")
    product_description: str = Field(description="A compelling 3–4 sentence product description for a listing page")
    instagram_caption: str = Field(description="An engaging Instagram caption in the requested writing style")
    hashtags: list[str] = Field(description="10–15 relevant hashtags without the # symbol")
    image_prompts: list[str] = Field(description="4 detailed DALL-E 3 prompts for different product views: 1) zoomed/close-up detail, 2) lifestyle/in-use shot, 3) full product with multiple angles, 4) product with context/description")
