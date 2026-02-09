"""
PageIndex-style router for app support questions.
Uses keyword-based deterministic logic to map user messages to knowledge files.
"""

from typing import Dict, List, Optional


class PageIndexRouter:
    """Routes user messages to knowledge base files using keyword matching."""
    
    # Keyword mappings for each knowledge file
    KEYWORD_MAP = {
        # Core domain
        "core/home.md": [
            "home", "welcome", "main page", "activity feed", "feed", "posts",
            "navigation", "bottom menu", "menu bar", "glam pro", "logo",
            "media feed button", "reward", "invitation section"
        ],
        "core/authentication.md": [
            "login", "register", "sign in", "sign up", "password", "email",
            "google", "icloud", "oauth", "account", "authentication", "log in",
            "create account", "new account", "friend code"
        ],
        "core/content.md": [
            "post", "comment", "like", "share", "saved posts", "save post",
            "report post", "report comment", "delete comment", "media feed",
            "activity feed", "video", "photo", "content"
        ],
        "core/messaging.md": [
            "message", "messages", "chat", "conversation", "send message",
            "inbox", "messaging", "contact", "talk to", "communicate"
        ],
        
        # User domain
        "user/profile.md": [
            "profile", "edit profile", "my profile", "name", "photo",
            "profile photo", "profile picture", "biography", "presentation",
            "phone number", "location", "gender", "language", "english",
            "french", "arabic", "german", "notifications", "menu", "pen icon"
        ],
        "user/settings.md": [
            "settings", "help", "assistance", "privacy", "privacy policy",
            "terms", "terms of use", "delete account", "logout", "log out",
            "sign out", "contact us"
        ],
        "user/invitations.md": [
            "invitation", "invite", "guest list", "invitation code",
            "invite customers", "reward", "100 customers", "friend code",
            "share code", "copy code", "invited users"
        ],
        "user/appointments.md": [
            "appointment", "appointments", "my appointments", "booking",
            "cancel appointment", "schedule", "reservation", "book",
            "appointment date", "upcoming", "search appointment"
        ],
        
        # Discovery domain
        "discovery/hairdressers.md": [
            "hairdresser", "hairdressers", "care center", "salon",
            "find hairdresser", "search hairdresser", "professional",
            "book now", "rating", "rate", "location", "discover"
        ],
        
        # Professionals domain
        "professionals/overview.md": [
            "professional account", "create professional", "upgrade account",
            "hairdresser account", "care center account", "become professional",
            "account type", "normal account", "professional features"
        ],
        "professionals/onboarding.md": [
            "onboarding", "account creation", "setup", "5 steps",
            "create hairdresser", "create care center", "registration process",
            "target client", "identity upload", "certification"
        ],
        "professionals/verification.md": [
            "verification", "verify", "documents", "certification",
            "identity", "upload documents", "confirmation", "approved"
        ],
        "professionals/availability.md": [
            "availability", "working hours", "non-working days",
            "service duration", "time slots", "schedule", "hours",
            "working days", "available times"
        ],
        "professionals/profile.md": [
            "professional profile", "visitors", "reservations count",
            "appointment management", "view my profile", "statistics",
            "professional features", "enhanced profile"
        ],
        "professionals/clients.md": [
            "clients", "my clients", "customer reservations",
            "customer list", "client management", "customer appointments"
        ],
        "professionals/content.md": [
            "professional content", "create post", "stories", "publish",
            "customer messages and stories", "share story", "content management"
        ]
    }
    
    @staticmethod
    def normalize_message(message: str) -> str:
        """Normalize user message for matching."""
        return message.lower().strip()
    
    @staticmethod
    def calculate_match_score(message: str, keywords: List[str]) -> int:
        """Calculate how many keywords match in the message."""
        normalized = PageIndexRouter.normalize_message(message)
        score = 0
        for keyword in keywords:
            if keyword.lower() in normalized:
                score += 1
        return score
    
    @staticmethod
    def route(message: str) -> Dict[str, any]:
        """
        Route user message to knowledge files.
        
        Args:
            message: User's question or message
            
        Returns:
            Dictionary with 'primary' (str) and 'secondary' (list) file paths
        """
        if not message or not message.strip():
            return {
                "primary": "core/home.md",
                "secondary": []
            }
        
        # Calculate scores for all files
        scores = {}
        for file_path, keywords in PageIndexRouter.KEYWORD_MAP.items():
            score = PageIndexRouter.calculate_match_score(message, keywords)
            if score > 0:
                scores[file_path] = score
        
        # No matches - default to home
        if not scores:
            return {
                "primary": "core/home.md",
                "secondary": []
            }
        
        # Sort by score descending
        sorted_files = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        # Primary is highest score
        primary = sorted_files[0][0]
        
        # Secondary are next up to 2 files with scores
        secondary = [file for file, score in sorted_files[1:3]]
        
        return {
            "primary": primary,
            "secondary": secondary
        }


def route_message(message: str) -> Dict[str, any]:
    """
    Convenience function to route a user message.
    
    Args:
        message: User's question or message
        
    Returns:
        Dictionary with 'primary' and 'secondary' file paths
    """
    return PageIndexRouter.route(message)
