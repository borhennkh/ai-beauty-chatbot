"""
Intent Signal Extraction Module

Extracts keyword-based signals from user messages.
These signals are HINTS ONLY - the LLM classifier makes the final decision.
"""

import logging

logger = logging.getLogger(__name__)


# App support keywords (100+ keywords across 14 categories)
APP_SUPPORT_KEYWORDS = {
    # Authentication & Account
    "login", "logout", "sign in", "sign up", "signin", "signup", "register",
    "password", "reset password", "forgot password", "change password",
    "2fa", "two factor", "authentication", "verify account", "email verification",
    
    # Account Management
    "account", "profile", "settings", "preferences", "delete account",
    "deactivate", "my account", "user profile", "edit profile",
    
    # Professional Accounts
    "hairdresser", "salon", "care center", "professional", "professional account",
    "create salon", "salon account", "hairdresser account", "upgrade account",
    
    # Search & Discovery
    "search", "find", "discover", "browse", "explore", "filter",
    "nearby", "location", "map", "address", "directions",
    
    # Service Categories
    "service", "services", "category", "categories", "treatment", "treatments",
    
    # Gender & Demographics
    "men", "women", "male", "female", "gender", "unisex",
    
    # Location
    "at home", "at salon", "service location", "where", "location preference",
    
    # Contact & Support
    "contact", "support", "help", "assistance", "customer service",
    "phone number", "email", "contact info",
    
    # Appointments & Booking
    "appointment", "booking", "book", "schedule", "reserve", "reservation",
    "cancel appointment", "reschedule", "modify appointment", "change appointment",
    "appointment date", "appointment time", "available slots", "time slots",
    
    # Calendar & Availability
    "availability", "available", "calendar", "working hours", "non-working days",
    "service duration", "time slot", "schedule",
    
    # Service Location
    "at home", "at salon", "home service", "salon visit", "service location",
    
    # Profile Details
    "name", "email", "phone", "presentation", "biography", "profile photo",
    "profile picture", "gender", "language preference",
    
    # Ratings & Reviews
    "rating", "review", "rate", "feedback", "stars", "visitor count",
    
    # Media & Content
    "media", "photo", "video", "post", "story", "content",
    "like", "comment", "share", "saved posts",
    
    # Payments & Pricing
    "payment", "pricing", "price", "cost", "subscription", "pay",
    "discount", "promo code", "payment method",
    
    # Content & Engagement
    "post", "story", "like", "comment", "share", "feed", "media feed",
    "activity feed", "saved posts", "delete comment", "report",
    
    # Client Management
    "clients", "customers", "reservations", "customer list", "my clients",
    
    # Messaging
    "message", "messages", "chat", "conversation", "send message",
    "inbox", "dm", "direct message", "messaging",
    
    # Invitations & Rewards
    "invitation", "invite", "guest list", "invitation code", "friend code",
    "reward", "rewards", "invite customers"
}


# Beauty keywords (40+ keywords)
BEAUTY_KEYWORDS = {
    # Hair
    "hair", "hairstyle", "haircut", "haircare", "shampoo", "conditioner",
    "hair color", "dye", "bleach", "highlights", "frizz", "split ends",
    "hair growth", "hair loss", "dandruff", "scalp",
    
    # Beard
    "beard", "facial hair", "beard care", "beard oil", "beard grooming",
    "mustache", "shaving", "stubble",
    
    # Makeup
    "makeup", "cosmetics", "foundation", "concealer", "eyeshadow", "mascara",
    "lipstick", "eyeliner", "blush", "contour", "highlighter",
    "makeup application", "makeup removal",
    
    # Nails
    "nails", "manicure", "pedicure", "nail polish", "nail care",
    "nail design", "nail art", "cuticle",
    
    # Skincare
    "skin", "skincare", "moisturizer", "cleanser", "toner", "serum",
    "acne", "wrinkles", "aging", "sunscreen", "skin type",
    "oily skin", "dry skin", "combination skin",
    
    # General Beauty
    "beauty", "grooming", "personal care", "wellness", "self-care",
    "beauty routine", "beauty tips", "beauty products"
}


def normalize_message(message: str) -> str:
    """Normalize message for keyword matching."""
    return message.lower().strip()


def extract_intent_signals(message: str) -> dict:
    """
    Extract keyword-based signals from user message.
    
    These are HINTS ONLY - the LLM makes the final classification decision.
    
    Args:
        message: User's input message
        
    Returns:
        Dictionary with boolean signals:
        {
            "app_support_signal": bool,
            "beauty_signal": bool
        }
    """
    normalized = normalize_message(message)
    
    # Check for app support keywords
    app_support_signal = any(keyword in normalized for keyword in APP_SUPPORT_KEYWORDS)
    
    # Check for beauty keywords
    beauty_signal = any(keyword in normalized for keyword in BEAUTY_KEYWORDS)
    
    signals = {
        "app_support_signal": app_support_signal,
        "beauty_signal": beauty_signal
    }
    
    logger.debug(f"Extracted signals: {signals}")
    
    return signals


def detect_app_support(message: str) -> bool:
    """
    Legacy function - kept for backward compatibility.
    Use extract_intent_signals() for new code.
    
    Args:
        message: User's input message
        
    Returns:
        True if app support keywords detected, False otherwise
    """
    signals = extract_intent_signals(message)
    return signals["app_support_signal"]
