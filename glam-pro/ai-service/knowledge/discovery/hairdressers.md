# Hairdressers Page

The Hairdressers page is accessible from the **bottom navigation menu**.

## Professional List

The page displays a **list of all hairdressers and care centers** registered on the platform as professionals.

**Account types shown:**
- Hairdresser accounts
- Care center accounts

**Note:** When a user first registers or logs in, they start as a **normal user account**. Later, they can upgrade their account to a hairdresser or care center account through the professional account creation process.

## Professional Profile Page

**When a user selects a hairdresser or care center from the list:**

The app opens the **professional profile page** for that hairdresser or care center.

### Available Actions on Professional Profile

The professional profile page provides several actions:

#### 1. Contact

**Purpose:** Opens the messaging system

**Function:**
- Allows the user to start a new conversation with the professional
- Or continue an existing conversation
- Opens directly in the Messages page with that professional selected

**Requires:** User authentication (login/register if not authenticated)

#### 2. Location

**Purpose:** Displays geographical location

**Shows:**
- Professional's country
- Postal code
- Full address
- Map view (if available)

**Use for:**
- Getting directions to the salon
- Checking distance from your location
- Finding nearby professionals

#### 3. Rating

**Purpose:** Allows users to rate the professional

**Function:**
- User can give a star rating
- Contribute to professional's overall rating
- Help other users make decisions

#### 4. Book Now

**Purpose:** Starts the appointment booking process

**Requires:** User authentication

## Appointment Booking Flow

**When the user clicks "Book Now":**

A booking dialog is opened with two steps:

### Step 1: Date & Time Selection

**User must select:**

- **Appointment date** - Choose from available dates
- **Available time slot** - Choose from time slots based on:
  - Professional's working hours (configured during account setup)
  - Professional's non-working days
  - Professional's non-working hours
  - Service duration
  - Time slots displayed from 6:00 AM to 11:00 PM

### Step 2: Appointment Details Dialog

**User must specify:**

#### Service Location Selection:
- **At the salon** - Customer goes to professional's location
- **At home** - Professional provides service at customer's location

#### More Details (Optional Field):
- Free text field
- Customer can add:
  - Specific requests
  - Special requirements
  - Service preferences
  - Any additional information

#### Confirm Button:
- Finalizes the appointment
- Appointment is created
- Appears in customer's Appointments page
- Appears in professional's customer reservations list

### After Booking Confirmation

**The appointment appears in:**

1. **User's Appointments page:**
   - Bottom navigation → Appointments
   - Shows date, time, status
   - Can cancel from here

2. **Professional's customer reservations:**
   - Profile → Menu → Customer Reservations
   - Or Profile → Appointment Management → My Clients

## Create Professional Account

**At the bottom of the Hairdressers page:**

There is a button labeled **"Create hairdresser / salon account"**.

**When clicked:**

The button expands to display **two options:**

1. **Hairdresser** - For individual hairdressers
2. **Care Center** - For salons and beauty centers

**Both options:**
- Follow the same creation process
- Consist of 5 steps
- Require verification
- Transform the user's normal account into a professional account

**Entry point for:**
- Normal users who want to upgrade to professional accounts
- Offering professional services on the platform
- Managing appointments and customers
- Publishing professional content

## Professional Profile Visibility

**Professionals can view how their profile appears to normal users by:**

1. Going to **Profile** page (bottom navigation)
2. Clicking the **menu button** (three-line icon)
3. Selecting **"View My Profile"**
4. See exactly what normal users see when browsing the Hairdressers page