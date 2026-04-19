"""
SQLite database helpers for persistent Krea listing storage.

Tables:
- listings: product metadata and listing content
- images: uploaded and generated product images (stored as base64 BLOB)
"""

import sqlite3
import base64
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


# Database file location
DB_PATH = Path(__file__).parent.parent / "krea_listings.db"


def get_db_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Listings table: stores product analysis and listing details
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            product_type TEXT,
            material TEXT,
            style TEXT,
            target_audience TEXT,
            key_features TEXT,
            suggested_price INTEGER,
            min_price INTEGER,
            max_price INTEGER,
            pricing_reasoning TEXT,
            market_gap TEXT,
            product_description TEXT,
            instagram_caption TEXT,
            hashtags TEXT,
            image_prompt TEXT
        )
    """)

    # Images table: stores both uploaded and generated images as base64
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            image_type TEXT NOT NULL,
            image_data_b64 LONGTEXT NOT NULL,
            source TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (listing_id) REFERENCES listings(id)
        )
    """)

    conn.commit()
    conn.close()


def save_listing(
    product_analysis: Dict[str, Any],
    krea_listing: Dict[str, Any],
    uploaded_image_bytes: bytes,
    generated_image_bytes: Optional[bytes] = None,
    generated_image_url: Optional[str] = None,
    generated_image_urls: Optional[list[str]] = None,
) -> int:
    """Save a complete listing to the database.

    Args:
        product_analysis: Dict from ProductAnalysis (product_type, material, style, target_audience, key_features)
        krea_listing: Dict from KreaListing (pricing, description, caption, hashtags, image_prompts, etc.)
        uploaded_image_bytes: Raw bytes of the uploaded product image
        generated_image_bytes: Raw bytes of the generated ad image (optional, deprecated)
        generated_image_url: URL of the generated image from DALL-E (optional, deprecated)
        generated_image_urls: List of URLs for the 4 generated images from DALL-E (optional)

    Returns:
        listing_id: The ID of the saved listing
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    now = datetime.now().isoformat()

    # Extract key_features list as comma-separated string
    key_features_str = ", ".join(product_analysis.get("key_features", []))

    # Extract hashtags list as comma-separated string
    hashtags_str = ", ".join(krea_listing.get("hashtags", []))

    # Extract image_prompts list as JSON string (handle both old and new format)
    image_prompts = krea_listing.get("image_prompts", krea_listing.get("image_prompt", []))
    image_prompts_str = json.dumps(image_prompts) if isinstance(image_prompts, list) else image_prompts

    # Insert listing record
    cursor.execute("""
        INSERT INTO listings (
            created_at, product_type, material, style, target_audience, key_features,
            suggested_price, min_price, max_price, pricing_reasoning, market_gap,
            product_description, instagram_caption, hashtags, image_prompt
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        now,
        product_analysis.get("product_type"),
        product_analysis.get("material"),
        product_analysis.get("style"),
        product_analysis.get("target_audience"),
        key_features_str,
        krea_listing.get("suggested_price"),
        krea_listing.get("min_price"),
        krea_listing.get("max_price"),
        krea_listing.get("pricing_reasoning"),
        krea_listing.get("market_gap"),
        krea_listing.get("product_description"),
        krea_listing.get("instagram_caption"),
        hashtags_str,
        image_prompts_str,
    ))

    listing_id = cursor.lastrowid

    # Save uploaded image
    uploaded_b64 = base64.b64encode(uploaded_image_bytes).decode("utf-8")
    cursor.execute("""
        INSERT INTO images (listing_id, image_type, image_data_b64, source, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (listing_id, "uploaded", uploaded_b64, "user-uploaded", now))

    # Save generated images if provided
    if generated_image_bytes:
        generated_b64 = base64.b64encode(generated_image_bytes).decode("utf-8")
        cursor.execute("""
            INSERT INTO images (listing_id, image_type, image_data_b64, source, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (listing_id, "generated", generated_b64, generated_image_url or "generated", now))

    # Save multiple generated image URLs if provided
    if generated_image_urls:
        for i, url in enumerate(generated_image_urls):
            cursor.execute("""
                INSERT INTO images (listing_id, image_type, image_data_b64, source, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (listing_id, "generated", "", url, now))

    conn.commit()
    conn.close()

    return listing_id


def get_all_listings() -> List[Dict[str, Any]]:
    """Retrieve all listings with their associated images.

    Returns:
        List of listing dicts, each with embedded 'images' list
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM listings ORDER BY created_at DESC")
    listings = [dict(row) for row in cursor.fetchall()]

    for listing in listings:
        cursor.execute(
            "SELECT * FROM images WHERE listing_id = ? ORDER BY created_at",
            (listing["id"],)
        )
        listing["images"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return listings


def get_listing(listing_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve a single listing with all its images.

    Args:
        listing_id: The ID of the listing to retrieve

    Returns:
        Listing dict with embedded 'images' list, or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM listings WHERE id = ?", (listing_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return None

    listing = dict(row)

    cursor.execute(
        "SELECT * FROM images WHERE listing_id = ? ORDER BY created_at",
        (listing_id,)
    )
    listing["images"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return listing


def image_b64_to_bytes(b64_string: str) -> bytes:
    """Decode a base64 image string back to bytes."""
    return base64.b64decode(b64_string)


def delete_listing(listing_id: int) -> bool:
    """Delete a listing and all its associated images.

    Args:
        listing_id: The ID of the listing to delete

    Returns:
        True if deletion was successful, False if listing not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Delete images first (foreign key constraint)
    cursor.execute("DELETE FROM images WHERE listing_id = ?", (listing_id,))

    # Delete listing
    cursor.execute("DELETE FROM listings WHERE id = ?", (listing_id,))

    if cursor.rowcount == 0:
        conn.close()
        return False

    conn.commit()
    conn.close()
    return True
