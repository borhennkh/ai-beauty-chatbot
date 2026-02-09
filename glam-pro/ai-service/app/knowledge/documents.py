"""
App Support Knowledge Base Documents

These documents are loaded into the vector store for RAG-based
app support responses.
"""

# Knowledge documents for the Glam Pro app
APP_SUPPORT_DOCUMENTS = [
    # Booking & Appointments
    {
        "id": "booking_how_to_book",
        "content": """How to Book an Appointment in Glam Pro:
1. Open the Glam Pro app and tap the "Book" button on the home screen
2. Browse available professionals or search by service type (hair, nails, makeup, etc.)
3. Select a professional to view their profile, ratings, and available time slots
4. Choose your preferred date and time from the calendar
5. Select the specific service you want (e.g., haircut, manicure, facial)
6. Review the booking details and price
7. Tap "Confirm Booking" to complete your appointment
8. You'll receive a confirmation notification and email""",
        "metadata": {
            "category": "booking",
            "topic": "how_to_book",
            "keywords": ["book", "appointment", "schedule", "reserve"]
        }
    },
    {
        "id": "booking_cancel",
        "content": """How to Cancel an Appointment:
To cancel a booking in Glam Pro:
1. Go to "My Appointments" from the menu
2. Find the appointment you want to cancel
3. Tap on the appointment to view details
4. Tap "Cancel Appointment"
5. Select a reason for cancellation (optional)
6. Confirm the cancellation

IMPORTANT: Cancellations must be made at least 24 hours before the appointment time to avoid a cancellation fee. Late cancellations (less than 24 hours) may incur a 50% charge. No-shows are charged the full service price.""",
        "metadata": {
            "category": "booking",
            "topic": "cancellation",
            "keywords": ["cancel", "cancellation", "refund", "policy"]
        }
    },
    {
        "id": "booking_reschedule",
        "content": """How to Reschedule an Appointment:
To change your appointment time:
1. Open "My Appointments" from the main menu
2. Select the booking you want to reschedule
3. Tap "Reschedule" button
4. Choose a new available date and time
5. Confirm the new time slot

Note: Rescheduling is free if done 24+ hours before the original appointment. Changes within 24 hours may be subject to availability and the professional's policy.""",
        "metadata": {
            "category": "booking",
            "topic": "reschedule",
            "keywords": ["reschedule", "change", "modify", "move"]
        }
    },
    
    # Account Management
    {
        "id": "account_create",
        "content": """Creating a Glam Pro Account:
To create a new Glam Pro account:
1. Download the Glam Pro app from App Store or Google Play
2. Tap "Sign Up" on the welcome screen
3. Enter your email address or phone number
4. Create a secure password (minimum 8 characters, include numbers and special characters)
5. Enter your name and optional profile photo
6. Verify your email or phone number with the code sent to you
7. Set your location to find nearby professionals
8. Your account is ready to use!

You can also sign up using Google, Apple, or Facebook for faster registration.""",
        "metadata": {
            "category": "account",
            "topic": "registration",
            "keywords": ["create", "sign up", "register", "new account"]
        }
    },
    {
        "id": "account_password_reset",
        "content": """How to Reset Your Password:
If you forgot your password:
1. On the login screen, tap "Forgot Password?"
2. Enter the email address associated with your account
3. Check your email for a password reset link (check spam folder too)
4. Click the link in the email
5. Enter your new password twice to confirm
6. Log in with your new password

To change your password while logged in:
1. Go to Settings → Security
2. Tap "Change Password"
3. Enter your current password
4. Enter your new password twice
5. Tap "Save" to update

Password requirements: Minimum 8 characters, at least one uppercase letter, one number, and one special character.""",
        "metadata": {
            "category": "account",
            "topic": "password",
            "keywords": ["password", "reset", "forgot", "change password", "login"]
        }
    },
    {
        "id": "account_delete",
        "content": """How to Delete Your Account:
To permanently delete your Glam Pro account:
1. Go to Settings → Account → Delete Account
2. You'll see information about what will be deleted
3. Enter your password to confirm your identity
4. Tap "Delete My Account"
5. Your account will be scheduled for deletion

IMPORTANT:
- Account deletion is permanent and cannot be undone
- All your booking history, reviews, and saved preferences will be deleted
- Any active bookings will be automatically cancelled
- If you have a professional account, your profile and calendar will be removed
- You can reactivate within 30 days by logging in again

If you just want to take a break, consider deactivating instead of deleting.""",
        "metadata": {
            "category": "account",
            "topic": "deletion",
            "keywords": ["delete", "remove", "close account", "deactivate"]
        }
    },
    
    # Payments
    {
        "id": "payment_methods",
        "content": """Payment Methods in Glam Pro:
Glam Pro accepts the following payment methods:
- Credit cards (Visa, Mastercard, American Express, Discover)
- Debit cards
- Apple Pay
- Google Pay
- PayPal
- Glam Pro Credits (gift cards and promotional credits)

To add a payment method:
1. Go to Settings → Payment Methods
2. Tap "Add Payment Method"
3. Choose your preferred payment type
4. Enter your card details or link your account
5. Tap "Save" to add the method

Your default payment method will be used for all bookings. You can change the default or select a different method during checkout.""",
        "metadata": {
            "category": "payment",
            "topic": "methods",
            "keywords": ["payment", "credit card", "pay", "apple pay", "paypal"]
        }
    },
    {
        "id": "payment_refunds",
        "content": """Refund Policy:
Glam Pro's refund policy:

Full Refunds:
- Cancellations made 24+ hours before appointment
- Service not provided due to professional no-show
- Duplicate charges

Partial Refunds (50%):
- Cancellations made 12-24 hours before appointment
- Service significantly different from description

No Refunds:
- No-shows by customer
- Cancellations less than 12 hours before appointment
- Completed services

To request a refund:
1. Go to "My Appointments" → Past Appointments
2. Select the relevant booking
3. Tap "Report Issue" or "Request Refund"
4. Describe the issue and submit
5. Our support team will review within 48 hours

Refunds are processed to the original payment method within 5-10 business days.""",
        "metadata": {
            "category": "payment",
            "topic": "refunds",
            "keywords": ["refund", "money back", "charge", "dispute"]
        }
    },
    
    # Professional Features
    {
        "id": "pro_become_professional",
        "content": """How to Become a Glam Pro Professional:
To register as a professional on Glam Pro:
1. Download the app and create a regular account first
2. Go to Settings → "Become a Professional"
3. Submit your application with:
   - Professional license/certification
   - Portfolio of your work (photos)
   - Services you offer
   - Your pricing
4. Complete identity verification
5. Set up your business profile
6. Configure your availability calendar
7. Link your bank account for payments

Application review takes 2-3 business days. You'll receive an email when approved.

Professional Benefits:
- Get discovered by local clients
- Manage bookings and calendar in one app
- Secure payments with fraud protection
- Business analytics and insights""",
        "metadata": {
            "category": "professional",
            "topic": "registration",
            "keywords": ["professional", "become", "register", "stylist", "provider"]
        }
    },
    {
        "id": "pro_calendar",
        "content": """Managing Your Professional Calendar:
As a Glam Pro professional, manage your availability:

Setting Availability:
1. Go to Professional Dashboard → Calendar
2. Tap on a day to set available hours
3. You can set recurring availability (e.g., Mon-Fri 9am-5pm)
4. Block off time for breaks, personal appointments, or vacation

Managing Bookings:
- New bookings appear on your calendar automatically
- Tap a booking to view client details
- You can message clients through the app
- Mark appointments as completed after service

Time Off:
- Use "Block Time" to prevent new bookings
- Set vacation mode for extended time off
- Existing bookings during blocked time will need to be rescheduled

Sync with Google Calendar or iCal in Settings → Calendar Integration.""",
        "metadata": {
            "category": "professional",
            "topic": "calendar",
            "keywords": ["calendar", "schedule", "availability", "time off", "booking management"]
        }
    },
    
    # Premium/Subscription
    {
        "id": "subscription_premium",
        "content": """Glam Pro Premium Subscription:
Premium membership benefits:
- Priority booking: Get first access to popular professionals
- 10% discount on all services
- No booking fees
- Exclusive deals and promotions
- Free cancellation up to 12 hours before (instead of 24)
- Early access to new features

Subscription options:
- Monthly: $9.99/month
- Annual: $79.99/year (save $40!)

To subscribe:
1. Go to Settings → Premium
2. Choose Monthly or Annual plan
3. Complete payment
4. Enjoy your benefits immediately!

Cancel anytime in Settings → Premium → Manage Subscription.
You'll keep benefits until the end of your billing period.""",
        "metadata": {
            "category": "subscription",
            "topic": "premium",
            "keywords": ["premium", "subscription", "membership", "discount", "benefits"]
        }
    },
    
    # Technical Support
    {
        "id": "tech_app_crash",
        "content": """App Crashing or Not Working:
If the Glam Pro app is crashing or having issues:

Quick Fixes:
1. Force close the app and reopen it
2. Check your internet connection
3. Update the app to the latest version from App Store/Google Play
4. Restart your phone

If problems persist:
1. Clear app cache:
   - iOS: Delete and reinstall the app
   - Android: Settings → Apps → Glam Pro → Clear Cache
2. Check if there's a service outage on our status page
3. Make sure your phone's operating system is up to date

Still having issues? Contact support@glampro.com with:
- Your device model and OS version
- Description of the problem
- Screenshots if possible""",
        "metadata": {
            "category": "technical",
            "topic": "troubleshooting",
            "keywords": ["crash", "not working", "bug", "error", "problem", "issue"]
        }
    },
    {
        "id": "tech_notifications",
        "content": """Notification Settings:
To manage Glam Pro notifications:

Enable/Disable Notifications:
1. Go to Settings → Notifications
2. Toggle the types you want:
   - Booking confirmations
   - Appointment reminders
   - Promotions and deals
   - Messages from professionals
   - Review requests

Not receiving notifications?
1. Check your phone's settings:
   - iOS: Settings → Glam Pro → Notifications → Allow
   - Android: Settings → Apps → Glam Pro → Notifications → On
2. Make sure Do Not Disturb is off
3. Check that you haven't muted notifications in the app

Reminder timing:
- Default: 24 hours and 2 hours before appointments
- Customize in Settings → Notifications → Reminder Timing""",
        "metadata": {
            "category": "technical",
            "topic": "notifications",
            "keywords": ["notification", "alert", "reminder", "push"]
        }
    },
    
    # Reviews
    {
        "id": "reviews_leave",
        "content": """How to Leave a Review:
After your appointment, you can review your experience:
1. Go to "My Appointments" → Past Appointments
2. Find the completed appointment
3. Tap "Leave Review"
4. Rate your experience (1-5 stars)
5. Write a detailed review (optional but appreciated!)
6. Add photos of your result (optional)
7. Submit your review

Review Guidelines:
- Be honest and constructive
- Focus on the service quality
- Mention specific positives and areas for improvement
- Don't include personal information or offensive content

You can edit your review within 7 days of posting. After that, contact support if changes are needed.""",
        "metadata": {
            "category": "reviews",
            "topic": "leave_review",
            "keywords": ["review", "rate", "rating", "feedback", "stars"]
        }
    },
    
    # Contact & Support
    {
        "id": "support_contact",
        "content": """Contacting Glam Pro Support:
Need help? Here's how to reach us:

In-App Support (fastest):
1. Go to Settings → Help & Support
2. Tap "Chat with Support"
3. Describe your issue
4. Average response time: 15-30 minutes

Email Support:
support@glampro.com
Response time: 24-48 hours

Phone Support (Premium members only):
1-800-GLAM-PRO (1-800-452-6776)
Available Mon-Fri 9am-6pm EST

Help Center:
Visit help.glampro.com for FAQs and guides

Social Media:
@GlamProApp on Twitter/Instagram for updates""",
        "metadata": {
            "category": "support",
            "topic": "contact",
            "keywords": ["contact", "support", "help", "customer service", "phone", "email"]
        }
    }
]


def get_all_documents():
    """Get all app support documents."""
    return APP_SUPPORT_DOCUMENTS
