"""
Load test data into the database.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from concerns.models import Concern
from sponsors.models import Sponsor
from products.models import Product

# Clear existing data
print("Clearing existing data...")
Product.objects.all().delete()
Sponsor.objects.all().delete()
Concern.objects.all().delete()

# Create Concerns
print("Creating concerns...")
concerns_data = [
    {
        "concern_id": "hair_dry_damaged",
        "label": "Dry and Damaged Hair",
        "category": "hair",
        "keywords": "dry, damaged, brittle, fried, straw, parched",
        "confidence_threshold": 0.70,
    },
    {
        "concern_id": "hair_frizz",
        "label": "Frizzy Hair",
        "category": "hair",
        "keywords": "frizz, frizzy, flyaway, unmanageable",
        "confidence_threshold": 0.70,
    },
    {
        "concern_id": "hair_thinning",
        "label": "Hair Thinning and Loss",
        "category": "hair",
        "keywords": "thinning, hair loss, balding, sparse",
        "confidence_threshold": 0.75,
    },
    {
        "concern_id": "hair_oily_scalp",
        "label": "Oily Scalp and Hair",
        "category": "hair",
        "keywords": "oily, greasy, dirty, scalp",
        "confidence_threshold": 0.70,
    },
    {
        "concern_id": "hair_color_fade",
        "label": "Color-Treated Hair Fade",
        "category": "hair",
        "keywords": "color, fade, fading, dull, brassy",
        "confidence_threshold": 0.75,
    },
    {
        "concern_id": "skin_acne",
        "label": "Acne-Prone Skin",
        "category": "skin",
        "keywords": "acne, pimples, breakout, blemish",
        "confidence_threshold": 0.75,
    },
    {
        "concern_id": "skin_dry",
        "label": "Dry Skin",
        "category": "skin",
        "keywords": "dry, dehydrated, flaky, tight",
        "confidence_threshold": 0.70,
    },
    {
        "concern_id": "skin_aging",
        "label": "Anti-Aging / Fine Lines",
        "category": "skin",
        "keywords": "aging, wrinkles, fine lines, sagging",
        "confidence_threshold": 0.75,
    },
    {
        "concern_id": "skin_dark_spots",
        "label": "Dark Spots and Hyperpigmentation",
        "category": "skin",
        "keywords": "dark spots, hyperpigmentation, uneven tone",
        "confidence_threshold": 0.75,
    },
    {
        "concern_id": "skin_sensitive",
        "label": "Sensitive Skin",
        "category": "skin",
        "keywords": "sensitive, irritated, redness, reactive",
        "confidence_threshold": 0.70,
    },
]

concern_objects = {}
for data in concerns_data:
    concern = Concern.objects.create(**data, active=True)
    concern_objects[concern.concern_id] = concern
    print(f"  ✓ Created: {concern.label}")

# Create Sponsors
print("\nCreating sponsors...")
sponsors_data = [
    {
        "sponsor_id": "glowlab",
        "name": "GlowLab",
        "tier": 1,
        "budget_remaining": 5000.00,
        "regions_json": '["US", "CA", "UK"]',
    },
    {
        "sponsor_id": "beautyfirst",
        "name": "BeautyFirst",
        "tier": 2,
        "budget_remaining": 3000.00,
        "regions_json": '["US", "CA"]',
    },
    {
        "sponsor_id": "naturalglow",
        "name": "NaturalGlow",
        "tier": 3,
        "budget_remaining": 1500.00,
        "regions_json": '["US"]',
    },
]

sponsor_objects = {}
for data in sponsors_data:
    sponsor = Sponsor.objects.create(**data, active=True)
    sponsor_objects[sponsor.sponsor_id] = sponsor
    print(f"  ✓ Created: {sponsor.name} (Tier {sponsor.tier}, Budget: ${sponsor.budget_remaining})")

# Create Products
print("\nCreating products...")
products_data = [
    {
        "product_id": "glowlab_hair_mask_001",
        "name": "Hydrating Hair Mask",
        "brand": "GlowLab",
        "description": "Deep conditioning treatment for dry and damaged hair.",
        "sponsor": sponsor_objects["glowlab"],
        "price": "$29.99",
        "image_url": "https://glowlab.example.com/images/hair-mask.jpg",
        "discount_code": "GLAM10",
        "concerns": ["hair_dry_damaged", "hair_frizz"],
    },
    {
        "product_id": "beautyfirst_serum_002",
        "name": "Anti-Aging Serum",
        "brand": "BeautyFirst",
        "description": "Reduces fine lines and wrinkles with retinol and peptides.",
        "sponsor": sponsor_objects["beautyfirst"],
        "price": "$49.99",
        "image_url": "https://beautyfirst.example.com/images/serum.jpg",
        "discount_code": "BEAUTY15",
        "concerns": ["skin_aging"],
    },
    {
        "product_id": "naturalglow_cleanser_003",
        "name": "Gentle Cleanser",
        "brand": "NaturalGlow",
        "description": "Soothing cleanser for sensitive and acne-prone skin.",
        "sponsor": sponsor_objects["naturalglow"],
        "price": "$19.99",
        "image_url": "https://naturalglow.example.com/images/cleanser.jpg",
        "discount_code": "",
        "concerns": ["skin_acne", "skin_sensitive"],
    },
    {
        "product_id": "glowlab_dark_spot_004",
        "name": "Dark Spot Corrector",
        "brand": "GlowLab",
        "description": "Brightening treatment for dark spots and hyperpigmentation.",
        "sponsor": sponsor_objects["glowlab"],
        "price": "$39.99",
        "image_url": "https://glowlab.example.com/images/dark-spot.jpg",
        "discount_code": "GLAM10",
        "concerns": ["skin_dark_spots"],
    },
]

for data in products_data:
    concern_ids = data.pop("concerns")
    product = Product.objects.create(**data, active=True)
    
    # Add concerns
    for concern_id in concern_ids:
        if concern_id in concern_objects:
            product.concerns.add(concern_objects[concern_id])
    
    print(f"  ✓ Created: {product.name} by {product.brand} ({product.price})")

print("\n" + "="*60)
print("Test data loaded successfully!")
print("="*60)
print(f"\n✓ {Concern.objects.count()} Concerns")
print(f"✓ {Sponsor.objects.count()} Sponsors")
print(f"✓ {Product.objects.count()} Products")
print("\nYou can now:")
print("  1. Login to Django Admin: http://127.0.0.1:8001/admin/")
print("     Username: admin")
print("     Password: changeme")
print("  2. Check API endpoints:")
print("     - http://127.0.0.1:8001/api/concerns/")
print("     - http://127.0.0.1:8001/api/sponsors/")
print("     - http://127.0.0.1:8001/api/products/")
