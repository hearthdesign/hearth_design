# HEARTH Shop

## A multilingual Django e-commerce application for selling photography prints and illustrations. 

The platform includes artwork browsing, theme-based filtering, shopping cart functionality, **Stripe**-powered payments, **Cloudinary** image hosting, **Neon PostgreSQL** with `django-storages` document/backup support, and internationalization support.

---

## Table of Contents

- [Project Goals](#project-goals)
- [Business Model](#business-model)
- [Target Audience](#target-audience)
- [Value Proposition](#value-proposition)
- [Design, UX & Technical Architecture](#design-ux--technical-architecture)
- [Responsive Mockups, Wireframes & Device Testing](#responsive-mockups-wireframes--device-testing)
- [User Stories](#user-stories)
- [Features](#features)
- [Newsletter & Social Channels](#newsletter--social-channels)
- [Project Structure](#project-structure)
- [Core Data Model](#core-data-model)
- [Artwork Classification](#artwork-classification)
- [Installation](#installation)
- [Cloudinary Setup](#cloudinary-setup)
- [Neon PostgreSQL & Storage Setup](#neon-postgresql--storage-setup)
- [Stripe Setup](#stripe-setup)
- [Heroku Deployment](#heroku-deployment)
- [Deployment](#deployment)
- [Internationalization & Translation Compilation](#internationalization--translation-compilation)
- [Manual Testing](#manual-testing)
- [Automated Testing](#automated-testing)
- [Validation Testing](#validation-testing)
- [Lighthouse Performance](#lighthouse-performance)
- [HTTPS Testing](#https-testing)
- [PEP8 Code Quality with Ruff](#pep8-code-quality-with-ruff)
- [Additional Project Documentation](#additional-project-documentation)
- [Credits & External Resources](#credits--external-resources)
- [License](#license)

---

## Project Goals

HEARTH Shop was created to provide artists with a dedicated platform for presenting, organizing, and selling original artwork online.

The project combines artwork management, cloud-based media delivery, secure payment processing, and multilingual support into a single e-commerce solution designed for both local and international audiences.

The platform prioritizes:

- Visual presentation of artwork
- Simple and intuitive browsing
- Efficient inventory management
- Secure online payments
- Scalable cloud storage
- International accessibility

Future development may include digital downloads, limited-edition collections, artist collaborations, and print-on-demand integration.

---

## Business Model

HEARTH Shop follows a direct-to-consumer (D2C) e-commerce model focused on the sale of original photography and illustration prints.

Revenue is generated through:

- Physical print sales
- Limited stock artwork collections
- Curated themed collections
- Potential future commissioned artwork services

The platform enables the artist to manage pricing, inventory, themes, and product presentation while maintaining full ownership and control over the catalog.

Potential future revenue streams include:

- Limited editions
- Seasonal collections
- Exclusive releases
- Digital artwork downloads
- Commissioned artwork
- Artist partnerships

---

## Target Audience

HEARTH Shop is designed for:

### Art Enthusiasts

Customers seeking original photography and illustration prints for personal collections.

### Home Decor Buyers

Individuals looking for artwork to decorate:

- Living rooms
- Bedrooms
- Offices
- Creative workspaces

### Gift Buyers

Customers searching for meaningful and visually distinctive gifts.

### International Customers

Visitors who benefit from multilingual navigation and purchasing experiences.

### Interior Designers and Small Galleries

Professionals sourcing artwork for styling, exhibitions, staging projects, and interior design concepts.

---

## Value Proposition

HEARTH Shop combines:

- Curated artwork collections
- Theme-based artwork discovery
- Secure online purchasing
- International accessibility
- Professional media delivery through Cloudinary
- Reliable cloud storage infrastructure
- Inventory and order management

The platform provides customers with an engaging shopping experience while giving administrators full control over catalog organization, pricing, stock, and content management.

---

## Design, UX & Technical Architecture

### Target Audience & Brand Positioning

- **Family- & Children-Friendly Experience:** Designed as an approachable, welcoming online print gallery suitable for households, families, and younger visitors. The tone, visuals, and copy avoid aggressive sales clutter in favor of warmth, curiosity, and clear storytelling.
- **Calm, Gallery-Inspired Atmosphere:** Soft linen and parchment tones evoke fine art paper and studio framing, while deep coastal teal keeps the interface grounded, trustworthy, and soothing so artwork remains the focal point.
- **Editorial Storytelling:** A pill-shaped **Discover** toggle on the homepage introduces the brand's story and artist inspiration in a clean, expandable panel without overwhelming first-time visitors.

### Usability, Navigation & Readability

- **Simple, Predictable Structure:** Pages follow a consistent vertical rhythm—hero/header, focused main content area, and a soft-toned footer—making browsing, cart management, and order history intuitive for users of all ages.
- **Omnipresent Navigation Bar:** A persistent, responsive top navbar keeps core actions (browsing, cart, account, theme, and language selection) visible and accessible across viewports, wrapping cleanly on smaller screens.
- **Effortless Long-Page Browsing:** A floating **Back to Top** button appears as users scroll through the print gallery, offering one-click return navigation without losing context.
- **Clear Visual Hierarchy & Typography:** Uses a clean sans-serif font stack (`'Segoe UI', sans-serif`) paired with fluid `clamp()` sizing so headings, print titles, prices, and star ratings scale legibly across desktop, tablet, and mobile devices.

### Color Palette, Contrast & Accessibility

- **High-Contrast Color Pairings:**
  - **Primary Ink & Headings (`#05495a` / `rgb(5, 73, 90)`):** Deep marine teal ensures strong text legibility against light backgrounds.
  - **Interactive Controls & Inputs (`#145a78` / `rgb(20, 90, 120)`):** Brighter ocean teal distinguishes labels, inputs, placeholders, and active hover states.
  - **Warm Parchment & Linen Surfaces (`#f7f1e1`, `#f6efe6`, `#faf6f0`, `#f9f3eb`):** Soft pastel backgrounds reduce eye strain compared to stark white while framing navigation pills, buttons, and story panels.
  - **Clean Canvas & Card Neutrals (`#f9f9f9` & `#ffffff`):** Neutral cards and blurred-backdrop modals isolate product photography cleanly.
  - **Warm Amber Accents (`#f59e0b`, `#ffcf7d`):** Highlights review ratings and the dark-slate back-to-top control (`rgb(0, 20, 22)`).
- **Inclusive Accessibility:**

```css 
/* Example: Fluid heading scale, accessible focus ring, and reduced-motion support */
.hearth-title {
  font-size: clamp(1.5rem, 4vw, 4rem);
  color: rgb(5, 73, 90);
}

.discover-trigger:focus-visible {
  outline: 2px solid #5c4f42;
  outline-offset: 3px;
}

@media (prefers-reduced-motion: reduce) {
  .discover-trigger,
  .discover-cue,
  .about-dropdown-panel:not([hidden]) {
    transition: none;
    animation: none;
  }
}
```
  ![alt text](docs/readme/image-1.png)
  - **Native Language Names in Navbar:** Language options preserve their native names (e.g., *English*, *Italiano*, *Español*, ) across all 8 supported locales (`en`, `es`, `de`, `fr`, `it`, `ja`, `pt`, `zh_Hans`) so any visitor can immediately recognize and switch to their language.
  - **Keyboard & Motion Care:** Includes visible `:focus-visible` outlines, screen-reader-only labels (`.visually-hidden`), and `@media (prefers-reduced-motion: reduce)` rules to disable animations for motion-sensitive users.

### Application Architecture & Data Integrity

- **Modular Domain Separation (`checkout` app):** Cart, order, and Stripe checkout models and views (`Cart`, `CartItem`, `Order`, `OrderItem`) are isolated in a dedicated `checkout` app, keeping `shop` focused on catalog and gallery functionality.
- **Zero-Downtime Database Compatibility:** Extracted models retain their original database table names (`shop_cart`, `shop_cartitem`, `shop_order`, `shop_orderitem`) via `Meta.db_table` for seamless compatibility with the existing Neon PostgreSQL database.
- **Internationalization Workflow:** Translation catalogs are audited and compiled via `makemessages` and `compilemessages` across all 8 locales, paired with dedicated app test suites and a clean branch-to-`main` deployment workflow for GitHub and Heroku.

---

### Responsive Mockups, Wireframes & Device Testing

To ensure a welcoming, family- and children-friendly browsing experience across every screen size, HEARTH Shop was planned from low-fidelity wireframes to responsive multi-device layouts. Across desktop, tablet, and mobile viewports, the homepage maintains clear visual hierarchy, high-contrast marine teal typography (`#05495a` / `#145a78`) over warm parchment and linen surfaces (`#f7f1e1`, `#f6efe6`, `#faf6f0`), and uninterrupted access to navigation and language controls.

#### Multi-Device Homepage Mockup
The multi-device mockup demonstrates how the homepage adapts seamlessly from widescreen monitors to tablets and smartphones while preserving artwork legibility and calm gallery pacing.

<!-- IMAGE SLOT: Multi-device mockup (Desktop + Tablet + Mobile) showing the homepage -->
![HEARTH Shop Multi-Device Homepage Mockup](docs/readme/multi_devices_mockup.png)

- **Hero Banner & Brand Framing:** The full-width hero header scales fluidly using `clamp()` sizing, pairing the translucent frosted card backdrop with the brand logo and title so the artwork remains inviting without visual clutter.
- **Editorial Storytelling (`Discover` Toggle):** Positioned cleanly below the hero, the pill-shaped **Discover** button (`border-radius: 999px`) expands the brand's story and artist quote panel without crowding smaller screens.
- **Omnipresent Navigation Bar:** Core links (galleries, cart, account, theme filter, and language switcher) stay accessible at the top of the viewport, wrapping neatly on compact screens and keeping native language names (e.g., *English*, *Italiano*) recognizable for every visitor.

---

#### Wireframes (Planning & Structural Blueprints)
Early wireframes established the predictable vertical rhythm shared across all pages—persistent top navigation, focused main content area, and a soft-toned footer—so visitors of all ages can browse prints, inspect details, and complete checkout effortlessly.

| Viewport | Structural Focus | Key Layout Decisions |
| :--- | :--- | :--- |
| **Desktop Wireframe** | Spacious gallery grid & wide hero framing | Multi-column square (`1:1`) print grid (`max-width: 1400px`), horizontal navbar pills, and centered hero focal point. |
| **Tablet Wireframe** | Balanced touch targets & wrapping controls | Fluid two-to-three column grid adaptation and wrapped navigation controls with comfortable spacing. |
| **Mobile Wireframe** | Single-column clarity & thumb-friendly navigation | Stacked cards, compact navbar pills (`0.8rem`), full-width modal previews, and floating **Back to Top** button. |

<!-- IMAGE SLOT: Desktop, Tablet, and Mobile Wireframes -->
| Desktop Wireframe | Tablet & Mobile Wireframes |
| :---: | :---: |
| ![Desktop Homepage Wireframe](docs/readme/wireframe_pc_01.png) | ![Tablet & Mobile Wireframes](docs/readme/wireframe_tablet.png) | ![Tablet & Mobile Wireframes](docs/readme/wireframe_iPhone_16.png) |

---

#### Live Screen Captures Across Devices
Real-device and browser viewport tests verify that **Cloudinary**-hosted artwork thumbnails, blurred-backdrop detail modals (`backdrop-filter: blur(4px)`), and **checkout** flows render consistently without layout shifts.

<!-- IMAGE SLOT: Live Desktop & Mobile Homepage Screenshots -->
| Desktop Homepage (`1440px`) | Tablet View (`768px`) | Mobile View (`375px`) |
| :---: | :---: | :---: |
| ![Desktop Homepage Screenshot](docs/readme/hearth_Nest_Hub_Max.png) | ![Tablet Homepage Screenshot](docs/readme/iMockup_iPad_Air.png) | ![Mobile Homepage Screenshot](docs/readme/iMockup_iPhone_14_01.png) | ![Mobile Photography Screenshot](docs/readme/iMockup_Google_Pixel_9_Pro_00.png) |

- **Interactive Artwork Modal:** Tapping any print card opens a centered preview modal with quantity selection and direct **Add to Cart** actions backed by the isolated `checkout` app and **Neon DB** persistence.
- **Accessible Long-Page Navigation:** As visitors scroll through the gallery on mobile or desktop, the floating **Back to Top** button provides immediate return access alongside visible keyboard focus states (`:focus-visible`) and `prefers-reduced-motion` support.

---

## USER STORIES

### Customer

Customer
   |
   +--> Browse Prints
   +--> Filter Themes
   +--> Contact Artist
   +--> Purchase Print

As a customer, I can:

  - Browse available prints and artwork collections.
  - View artwork details including title, image and price.
  - Filter artwork by theme and medium.
  - Add items to a shopping cart.
  - Complete purchases through Stripe Checkout.
  - View previous orders from my account.
  - Switch between supported languages.

### Shop Administrator

Administrator
   |
   +--> Manage Prints
   +--> Manage Themes
   +--> Manage Orders

As a shop administrator, I can:

  - Create and manage prints.
  - Upload artwork images and supporting documents
  - Assign themes and categories.
  - Manage pricing and stock levels.
  - Activate or deactivate artwork listings.
  - Review customer contact submissions.
  - Monitor orders and payment activity.
  
---

## Features

### Artwork Management. **Prints : Illustrations, Photography**

Manage photography and illustration prints through a centralized `Print` model.

  - Artwork titles and descriptions
  - Pricing and stock management
  - Theme assignment
  - Category assignment
  - Active/inactive visibility control

### Photography & Illustration Galleries

 Browse artwork by type using dedicated gallery views.

  - Photography gallery
  - Illustration gallery
  - Modal image preview
  - Pagination
  - Theme filtering


### **Themes & Categories**
**Artwork organization is handled through two classification layers:**

### Themes

Describe the subject of an artwork:
- Nature
- Animals
- Architecture
- Family
- Abstract

### Categories

Organize website content:
- Print
- Blog
- Info

### Cloudinary Image Hosting

Cloudinary is used for:
- Print images
- Category images
- Theme icons
  
### **Neon-DB Storage Integration**  

  Uses `django-storages` with Neon-DB endpoint for:
  - Manuals
  - Documents
  - Backup files

- **Stripe Checkout**  
  Secure payment flow with Stripe Checkout Sessions.

### **Shopping  Cart & Orders**  
 
 Features include:
  - Persistent cart storage (`Cart`, `CartItem`)
  - Order creation
  - Order history
  - Stripe Checkout Sessions payment flow

### **Multilingual Support**  
  Templates use `{% trans %}` and `{% blocktrans %}` for i18n.
```django
{% trans %}
{% blocktrans %}
```

- **Reusable Templates**  
  Shared `_gallery_grid.html` and `_pagination.html` snippets, plus `base_gallery.html`.

---

### Newsletter & Social Channels

- **Marketing & Brand Documentation:** Full strategy and positioning notes are documented in:
  - [Brand Positioning & Marketing Strategy](docs/brand_positioning.md)
  - [Newsletter Strategy](docs/newsletter_strategy.md)
  - [SEO Strategy](docs/seo_strategy.md)
- **Mailchimp Newsletter Signup:** Integrated into the site footer (`base.html`) so visitors can subscribe to updates on new illustrations, prints, and shop releases via Mailchimp (including a hidden honeypot field to deter bots).
- **Facebook Business Page (Mockup):** No live Facebook link is included in the storefront UI; social links are intentionally withheld until an official public page is active.

- **Mailchimp Newsletter Signup:** Integrated into the site footer (`base.html`) so visitors can subscribe to updates on new illustrations, prints, and shop releases via Mailchimp (including a hidden honeypot field to deter bots).
```text
Browser
   |
Django
   |
PostgreSQL

Cloudinary <-- Images

Mailchimp <-- Newsletter
```

- **Facebook Link Omitted:** No live Facebook link is included in the storefront UI; social links are intentionally left out until an official public page is active.

![HEARTH Shop Facebook page mockup showing branding and print preview](docs/readme/image_facebook.png)
*Mockup preview of the planned HEARTH Shop Facebook business page.*

---

## Project Structure

### ERD
![HEARTH Shop entity relationship diagram](docs/readme/hearth_erd1.png)

```text
hearth_design/
│
├── manage.py
├── Procfile
├── README.md
├── requirements.txt
├── .gitignore
├── .python-version
├── .env
│
├── docs/
├── media/
├── static/
├── staticfiles/
├── checkout
├── hearth_shop/
├── shop/
└── hvenv/
```

```text
Category (1) ──< (N) Print (N) >──< (N) Theme
                       │
                       ├──< (N) Review >── (1) User
                       │
                       ├──< (N) CartItem >── (1) Cart ── (1) User
                       │
                       └──< (N) OrderItem >── (1) Order ── (0..1) User

```

#### Entity Breakdown
**Category** (shop): Organizes site content sections (Print, Blog, Info).
**Theme** (shop): Classifies artwork subjects (Nature, Animals, Architecture, Family, Abstract).
**Print** (shop): Stores core artwork metadata (title, slug, type (photo | illustration), image, description, price, stock, is_active).
**Review** (shop): Stores customer ratings and feedback for purchased prints.
**Cart & CartItem** (checkout): Persists an authenticated user's active shopping cart and selected print quantities (price_at_time).
**Order & OrderItem** (checkout): Records completed/pending Stripe checkout sessions (stripe_session_id, total_price, is_paid) and immutable line-item price snapshots.

#### Database Relationships
**Category** → Print (One-to-Many): Each Print belongs to a Category via a ForeignKey; a single Category can contain many prints.
**Print** ↔ Theme (Many-to-Many): A Print can be tagged with multiple Theme subjects, and each Theme groups multiple prints (ManyToManyField).
**User** → Cart (One-to-One): Each authenticated User has one persistent Cart (OneToOneField).
**Cart** → CartItem ← Print (One-to-Many / Junction): A Cart holds multiple CartItem rows (ForeignKey), each referencing one Print (ForeignKey) with its selected quantity.
**User** → Order (One-to-Many, Nullable on Account Deletion): An Order links to the purchasing User (ForeignKey, on_delete=models.SET_NULL), preserving order records for accounting if an account is deleted.
**Order** → OrderItem ← Print (One-to-Many / Junction): An Order contains one or more OrderItem rows (ForeignKey), each referencing the purchased Print (ForeignKey) and locking in the unit price at checkout.
**User & Print** → Review (One-to-Many): Authenticated buyers leave Review entries (ForeignKey to Print and nullable ForeignKey to User so reviews anonymize cleanly on account deletion).

<details>
<summary><strong>📁 docs</strong></summary>

```text
docs/
├── user_stories.md
├── project_workflow.md
├── manual_testing.md
└── automated_testing.md
```

</details>

<details>
<summary><strong>📁 media</strong></summary>

```text
media/
└── prints/
    ├── 1003/
    └── 2025/
```

</details>

<details>
<summary><strong>📁 static</strong></summary>

```text
static/
└── placeholder.txt
```

</details>

<details>
<summary><strong>📁 staticfiles</strong></summary>

```text
staticfiles/
├── admin/
│   ├── css/
│   ├── images/
│   └── js/
│
├── cloudinary/
│   ├── html/
│   └── js/
│
├── django_extensions/
├── css/
│   └── style.css
│
├── js/
├── images/
├── favicon.ico
└── placeholder.txt
```

</details>

<details>
<summary><strong>📁 hearth_shop (Django Project)</strong></summary>

```text
hearth_shop/
├── __init__.py
├── settings.py
├── urls.py
├── asgi.py
├── wsgi.py
├── __pycache__/
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   ├── js/
│   │   └── main.js
│   │
│   ├── images/
│   │   ├── android-chrome-192x192.png
│   │   ├── favicon-32x32.png
│   │   └── ...
│   │
│   ├── sounds/
│   ├── favicon.ico
│   └── site.webmanifest
│
└── templates/
    ├── base.html
    │
    └── includes/
        └── navbar.html
```

</details>

<details>
<summary><strong>📁 shop (Django Application)</strong></summary>

```text
shop/
├── __init__.py
├── admin.py
├── apps.py
├── context_processor.py
├── forms.py
├── models.py
├── tests.py
├── urls.py
├── views.py
│
├── storage_cloudinary.py
├── storage_backups.py
│
├── __pycache__/
├── locale/
├── migrations/
│
├── management/
│   └── commands/
│       └── migrate_images_to_print.py
│
├── services/
│   ├── cart.py
│   ├── checkout.py
│   ├── stripe.py
│   └── webhooks.py
│
└── templates/
    │
    ├── registration/
    │   ├── login.html
    │   ├── signup.html
    │   ├── logged_out.html
    │   ├── password_change_form.html
    │   ├── password_change_done.html
    │   ├── password_reset.html
    │   ├── password_reset_done.html
    │   ├── password_reset_confirm.html
    │   ├── password_reset_complete.html
    │   └── password_reset_email.html
    │
    └── shop/
        ├── homepage.html
        ├── illustration_gallery.html
        ├── photography_gallery.html
        ├── themed_gallery.html
        ├── cart.html
        ├── order_history.html
        ├── contact.html
        ├── thank_you.html
        ├── upload.html
        ├── payment_success.html
        ├── checkout_thanks.html
        ├── payment_cancel.html
        └── _pagination.html
```

</details>

<details>
<summary><strong>📁 hvenv</strong></summary>

```text
hvenv/
├── include/
├── Lib/
├── Scripts/
└── pyvenv.cfg
```

</details>
```
> The placeholder file exists only to ensure Git tracks the static directory structure.

---

## Core Data Model

```
hearth_design/
├── docs/
├── hearth_shop/ ← Django project package
├── shop/            ← Django application
├── media/
├── static/
├── manage.py
├── README.md
├── Procfile
└── requirements.txt
```

```text
Category
    └── Organises site content (Print, Blog, Info)

Theme
    └── Describes artwork subjects
        (Nature, Animals, Architecture, etc.)

Print
    ├── title
    ├── slug
    ├── type (photo | illustration)
    ├── image
    ├── description
    ├── price
    ├── stock
    ├── themes
    ├── category
    └── is_active

Cart
    └── CartItem
            └── Print

Order
    └── OrderItem
            └── Print
```
---
## Artwork classification

### Print.type
Defines the artistic medium:
  - `photo`
  - `illustration`

### Theme
Defines the artwork subject:

  - Nature
  - Animals
  - Architecture
  - Family
  - Abstract

### Category
Defines the subject of a section:
- Artworks (Prints)
- Blog (future development)

## Single Source of Truth
The `Print` model acts as the single source of truth for:

- Title
- Description
- Image
- Price
- Stock
- Themes
- Artwork Metadata
---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/hearthdesign/hearth_design.git
cd hearth_design
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv hvenv
# On Windows: hvenv\Scripts\activate
# On macOS/Linux: source hvenv/bin/activate
pip install -r requirements.txt
```

#### Requirements include:

annotated-types==0.7.0
anyio==4.12.1
asgiref==3.9.1
boto3==1.42.65
botocore==1.42.65
brotli==1.2.1
cachetools==6.2.6
certifi==2025.8.3
cffi==2.0.0
charset-normalizer==3.4.3
click==8.3.1
cloudinary==1.44.1
colorama==0.4.6
cryptography==46.0.5
deprecation==2.1.0
dj-database-url==3.0.1
Django==5.2.6
django-cloudinary-storage==0.3.0
django-extensions==4.1
django-storages==1.14.6
fsspec==2026.2.0
gunicorn==23.0.0
h11==0.16.0
h2==4.3.0
hpack==4.1.0
httpcore==1.0.9
httpx==0.28.1
hyperframe==6.1.0
idna==3.10
jmespath==1.1.0
markdown-it-py==4.0.0
mdurl==0.1.2
mmh3==5.2.1
multidict==6.7.1
packaging==25.0
pillow==11.3.0
postgrest==2.28.0
propcache==0.4.1
psycopg==3.2.10
pycparser==3.0
pydantic==2.12.5
pydantic_core==2.41.5
Pygments==2.19.2
pyiceberg==0.11.1
PyJWT==2.11.0
pyparsing==3.3.2
pyroaring==1.0.3
python-dateutil==2.9.0.post0
python-decouple==3.8
python-dotenv==1.1.1
realtime==2.28.0
requests==2.32.5
rich==14.3.3
s3transfer==0.16.0
six==1.17.0
sqlparse==0.5.3
storage3==2.28.0
StrEnum==0.4.15
strictyaml==1.7.3
stripe==12.5.1
tenacity==9.1.4
typing-inspection==0.4.2
typing_extensions==4.15.0
tzdata==2025.2
urllib3==2.5.0
websockets==15.0.1
whitenoise==6.11.0
yarl==1.23.0
zstandard==0.25.0

---

### 3. Configure environment variables
Copy .env.example to .env and fill in your values (never commit .env to Git):
or
Create a `.env` file:

```text
SECRET_KEY=your_django_secret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (Neon PostgreSQL)
DATABASE_URL=postgresql://<user>:<password>@<neon-hostname>/<dbname>?sslmode=require

# Cloudinary Media Hosting
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# Stripe Payments & Webhooks
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# Email & Contact Form
DEFAULT_FROM_EMAIL=noreply@hearth.design
CONTACT_RECIPIENT_EMAIL=hello@hearth.design
```
---

### 4. Apply Migrations, Compile Translations & Run Server

```bash
python manage.py migrate
python manage.py compilemessages
python manage.py runserver
```

---

### Cloudinary Setup

Cloudinary stores and delivers public-facing artwork and UI images (print images, category images, and theme icons).

### Create a Cloudinary Account

1. Create an account at https://cloudinary.com
2. Open the Cloudinary Dashboard.
3. Copy:

- Cloud Name
- API Key
- API Secret
4. Add Credentials to `.env`.env and your deployment environment set:

```env
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

---

### Neon PostgreSQL & Storage Setup

Neon provides the PostgreSQL database (`DATABASE_URL`), while `django-storages` and the project's storage modules (`storage_cloudinary.py`) manage media and document/backup storage.

1. Open your project in the **Neon Console** and copy your PostgreSQL connection string (`DATABASE_URL` with `?sslmode=require`).
2. Add `DATABASE_URL` to `.env` locally and to your deployment environment (such as Heroku Config Vars).
3. Configure your storage backend settings (`django-storages`) and run migrations (`python manage.py migrate`).

4.  Create a bucket (e.g. media) and set it to Public (for images visibility)
    Open your project in the **Neon Console** and copy your PostgreSQL connection string (or host, database name, user, password, and `sslmode=require`).


5. Add the connection details to `.env` (and to 'Heroku config vars' when deploying):

```text
DATABASE_URL=postgresql://<user>:<password>@<neon-hostname>/<dbname>?sslmode=require
```

---

### Stripe Setup

1. Create a Stripe account.

2. Obtain:
  - Publishable Key (pk_...)
  - Secret Key (sk_...)
  - Webhook Signing Secret (whsec_...).

3. Add them to .env as:
```env
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
```

> **Important:** Do not reverse the keys.
> - Secret keys begin with `sk_`
> - Publishable keys begin with `pk_`
> Keep secret keys (sk_...) server-side only; never swap secret and publishable keys.

4. Update `success_url` and `cancel_url` to match your deployment domain.


## Deployment
1. Create App & Push Code

```Bash
heroku login
heroku create
git push heroku main
```

2. Configure Production Environment Variables
Set all required variables in Heroku Config Vars (matching .env.example):

```Bash

heroku config:set \
  SECRET_KEY="your-production-secret-key" \
  DEBUG="False" \
  ALLOWED_HOSTS=".herokuapp.com" \
  DATABASE_URL="postgresql://<user>:<password>@<neon-hostname>/<dbname>?sslmode=require" \
  CLOUDINARY_CLOUD_NAME="your_cloud_name" \
  CLOUDINARY_API_KEY="your_api_key" \
  CLOUDINARY_API_SECRET="your_api_secret" \
  STRIPE_SECRET_KEY="sk_live_or_test_xxx" \
  STRIPE_PUBLISHABLE_KEY="pk_live_or_test_xxx" \
  STRIPE_WEBHOOK_SECRET="whsec_xxx" \
  DEFAULT_FROM_EMAIL="noreply@hearth.design" \
  CONTACT_RECIPIENT_EMAIL="hello@hearth.design"
```

3. Run Migrations, Compile Translations & Collect Static Files
   
```bash
heroku run python manage.py migrate --noinput
heroku run python manage.py compilemessages
heroku run python manage.py collectstatic --noinput
```

4. Start WSGI / ASGI Server
Ensure your Procfile defines the web process (Gunicorn for WSGI):

```bash
web: gunicorn hearth_shop.wsgi:application --bind 0.0.0.0:${PORT:-8000}
```
(If running ASGI instead, use an ASGI server such as Uvicorn with hearth_shop.asgi:application.)

5. Pre- / Post-Deploy Verification
   
```bash
heroku run python manage.py check
heroku run python manage.py check --deploy
heroku config:get STRIPE_WEBHOOK_SECRET
heroku open
```
6. Configure `Aptfile` for GNU `gettext` (`msgfmt`)

Create an `Aptfile` at the repository root (next to `manage.py`) so `msgfmt` is available when compiling translation catalogs in containerized/Heroku builds:

```text
# Install GNU gettext (provides msgfmt for django-admin compilemessages)
gettext
```

Verify the file contents and Git status before committing/pushing:
```text
git status
cat Aptfile
```
Place the Heroku buildpack check and `compilemessages` step right before migrations and `collectstatic` so a new slug includes `gettext` before running translation compilation:

```markdown
### Verify Buildpack Order & Compile Translations

Ensure `heroku-community/apt` is ordered before `heroku/python` on your app, push your changes so a new slug builds with `gettext`, and run `compilemessages`:

```bash
heroku buildpacks -a hearth-design
# If heroku-community/apt is not first:
# heroku buildpacks:remove heroku-community/apt -a hearth-design
# heroku buildpacks:add --index 1 heroku-community/apt -a hearth-design

git push heroku main
heroku run -a hearth-design -- "python manage.py compilemessages"
```

### Verify deployment:

  - **'python manage.py check'** and **'python manage.py check --deploy pass'** with **'DEBUG=False'**, a strong **'SECRET_KEY'**, and **'HTTPS/cookie'** flags enabled.
  - Compiled .mo catalogs under locale directories match updated .po files and switch cleanly across all 8 locales.
  - WhiteNoise serves hashed static assets (collectstatic --noinput) and media/Cloudinary images load properly.
  - Email delivery and Stripe checkout + webhook signature/idempotency behave as expected in the live environment.

---

### Complete these checks before or right after deploying to Heroku:

  1. Compile Translation Catalogs: Run '**python manage.py compilemessages**' so .mo files match updated .po catalogs under shop/locale/.

  2. Run Django Security & System Checks: Run **python manage.py check** and **python manage.py check --deploy** with production environment variables active (DEBUG=False, a strong SECRET_KEY, and HTTPS redirect/cookie flags configured).

  3. Verify STRIPE_WEBHOOK_SECRET: Confirm STRIPE_WEBHOOK_SECRET is set in Heroku Config Vars (heroku config:get STRIPE_WEBHOOK_SECRET) and verified against request.body and HTTP_STRIPE_SIGNATURE in your webhook handler.

  4. Collect Static Files: Run **'python manage.py collectstatic --noinput'** so WhiteNoise updates hashed asset filenames (logo.<hash>.avif, the_world.<hash>.avif, style.<hash>.css).

---

## Internationalization & Translation Compilation 

HEARTH Shop uses Django's internationalization framework (USE_I18N = True) across 8 supported locales (`en`, `de`, `es`, `fr`, `it`, `pt`, `zh_Hans`, `ja`) with native language labels in the navigation bar.
Tests and views that render localized strings across the 8 supported locales  rely on compiled `.mo` message catalogs under `shop/locale/`.

### Local Prerequisite (`gettext`)
Ensure GNU `gettext` (`msgfmt`) is installed locally, then compile `.po` catalogs before running the test suite:

```bash
# Compile human-readable .po files into binary .mo files used by Django at runtime
python manage.py compilemessages

# In the Templates, translations are implemented using:
```django
{% trans %}
{% blocktrans %}
```
normalizing language codes with '|lower' so switching between /en/ and /zh-hans/ keeps active and selectable states accurate.

- Redirect Safety: '**custom_set_language**' in **shop/views.py** parses target URLs with urlsplit and normalizes locale prefixes cleanly and sets the language cookie..

- **Catalog Commands**:
  ```PowerShell
  python manage.py makemessages -l zh_Hans --ignore="hvenv/*" --ignore="staticfiles/*"
  python manage.py compilemessages
  ```

### Configure languages in settings.py:

```python
USE_I18N = True
LANGUAGES = [
    ("en", "English"),
    ("de", "Deutsch"),
    ("es", "Español"),
    ("fr", "Français"),
    ("it", "Italiano"),
    ("ja", "日本語"),
    ("pt", "Português"),
    ("zh-hans", "中文"),
]
```

---

# Manual Testing

## Gallery

| Test | Expected Result | Pass |
|--------|--------|--------|
| Open gallery page | Gallery loads correctly | ✅ |
| Open modal | Larger image opens | ✅ |
| Change language | Language changes | ✅ |
| Add to cart | Product added correctly | ✅ |

### Reusable Templates
_gallery_grid.html → renders thumbnails. 
_pagination.html → renders pagination links.
base_gallery.html → includes both in blocks for reuse.

Specialized templates (homepage.html, illustration_gallery.html, photography_gallery.html, themed_gallery.html) extend base_gallery.

## Testing Locally

### Artwork Upload
  - Upload a print through Django Admin or the upload form.
  - Verify that images are stored in Cloudinary.

### Gallery Views

- Browse photography and illustration galleries.
- Test pagination.
- Test theme filtering.

### Shopping Experience

- Add items to the cart.
![alt text](docs/readme/image-12.png)

- Update quantities.
![alt text](docs/readme/image-13.png)
![alt text](docs/readme/image-14.png)
![alt text](docs/readme/image-15.png)

- Remove items.
![alt text](docs/readme/image-16.png)

### Checkout

- Complete a Stripe test transaction.
![alt text](docs/readme/image-17.png)
![alt text](docs/readme/image-18.png)
![alt text](docs/readme/image-19.png)

- Verify order creation.
![alt text](docs/readme/image-20.png)

- Confirm order history functionality.
![alt text](docs/readme/image-21.png)

- Payment Cancelled
![alt text](docs/readme/image-11.png)

---

# Automated Testing

## Django Tests

Run the full suite (or use --keepdb -v 2 to reuse the test database and inspect individual test names):

Run:
´´´
python manage.py test
python manage.py test --keepdb -v 2
´´´

### Coverage by Test Suite

#### Cart, Stock & Checkout (checkout.tests — CartAndStockTests, OrderAndCheckoutTests):

- Cart creation/string representation, login requirement, and logged-in cart access.

- Adding to cart clamps quantity to available stock, and users cannot modify another user's cart items.

- Checkout session creation leaves orders unpaid initially and calculates totals accurately.

- handle_checkout_session links orders to the authenticated buyer from client_reference_id, fulfills once, clears the cart, guards against duplicate stripe_session_id values (IntegrityError), clamps concurrent oversold stock cleanly to 0, and ignores unknown users or empty carts.

- payment_success remains read-only and does not expose or attach another user's order.

#### Order History (checkout.tests — OrderHistoryTests):

- Unauthenticated requests redirect (302) to the login URL rather than exposing order data.

Strict user ownership (user=request.user): users only see their own orders, while other users' orders and unlinked user=None orders are excluded.

- Renders order ID, created date, total price, line items, and Paid vs. Pending status; shows review links on Paid orders and hides them on Pending orders.

- Handles empty order history cleanly without errors.

#### Order Confirmation Emails (checkout.tests — OrderConfirmationEmailTests, OrderConfirmationEmailFailureTests):

- Triggers confirmation emails on completed checkout webhooks, renders expected localized English copy, sets confirmation_email_sent_at for idempotency, and logs email delivery failures without breaking fulfillment.

#### Stripe Webhook Endpoint (checkout.tests — StripeWebhookEndpointTests):

- Rejects non-POST requests (405), invalid signatures/payloads (400), and missing STRIPE_WEBHOOK_SECRET configuration (500).

- Ignores unpaid session statuses and fulfills paid events idempotently on replay.

#### Shop, Pages, SEO & Error Handling (shop.tests, pages.tests):

- Homepage loading, print and theme model creation, theme filtering, and authenticated vs. anonymous print upload permissions.

- Cart, order history, and payment result route resolution.

Custom 404 template rendering across default and language-prefixed URLs (/en/..., /de/...), plus robots.txt and sitemap.xml availability and validity.

Localization Catalogs (.po / .mo)
Translation catalogs (en, de, es, fr, it, ja, pt, zh_Hans) are compiled and verified to preserve python-format placeholders (%(name)s) and escaped newlines/multiline strings.

### Result:

Ran 41 tests in 61.287s

**All automated tests pass (OK).**

---

# Validation Testing

## HTML Validation

All pages were validated using the W3C HTML Validator.
Minor warnings were reviewed and deemed acceptable where applicable.

## CSS Validation

The stylesheet was tested using the W3C CSS Validator.

Result:

- 0 CSS errors
- Remaining warnings relate to browser-supported vendor extensions and intentional styling choices.

Validator:
https://jigsaw.w3.org/css-validator/

![CSS Validation](assets/testing/css-validator.webp)

---

## JSHint results

Metrics

There are 23 functions in this file.
Function with the largest signature take 4 arguments, while the median is 0.
Largest function has 15 statements in it, while the median is 4.
The most complex function has a cyclomatic complexity value of 6 while the median is 2.

---

## Lighthouse Performance

![alt text](docs/readme/image.png)

![alt text](docs/readme/image-1.png)

![alt text](docs/readme/image-2.png)

![alt text](docs/readme/image-7.png)

![alt text](docs/readme/image-8.png)

![alt text](docs/readme/image-6.png)

### Passed audits (21)

- Use efficient cache lifetimes
- Layout shift culprits
- Optimize DOM size
- Duplicated JavaScript
- Font display
- Forced reflow
- INP breakdown
- LCP request discovery
- Legacy JavaScript
- Modern HTTP
- Optimize viewport for mobile
- Minify CSS
- Reduce unused CSS
- Reduce unused JavaScript
- Avoids enormous network payloads Total size was 200 KiB
- User Timing marks and measures
- JavaScript execution time 0.1 s
- Minimizes main-thread work 0.6 s
- Avoid non-composited animations
- Image elements have explicit width and height
- Page didn't prevent back/forward cache restoration


![alt text](docs/readme/image-9.png)

### Passed audits (21)

- [aria-*] attributes match their roles
- [aria-hidden="true"] is not present on the document <body>
- [aria-*] attributes have valid values
- [aria-*] attributes are valid and not misspelled
- Image elements have [alt] attributes
- [user-scalable="no"] is not used in the <meta name="viewport"> element and the [maximum-scale] attribute is not less than 5.
- Select elements have associated label elements.
- ARIA attributes are used as specified for the element's role
- [aria-hidden="true"] elements do not contain focusable descendents
- Elements use only permitted ARIA attributes
- Background and foreground colors have a sufficient contrast ratio
- Document has a <title> element
- <html> element has a [lang] attribute
- <html> element has a valid value for its [lang] attribute
- Links have a discernible name
- Lists contain only <li> elements and script supporting elements (<script> and <template>).
- List items (<li>) are contained within <ul>, <ol> or <menu> parent elements
- Touch targets have sufficient size and spacing.
- Heading elements appear in a sequentially-descending order
- Document has a main landmark.
- Elements with role="none" or role="presentation" do not have conflicts

![alt text](docs/readme/image-10.png)

### Passed audits (13)

- Uses HTTPS
- Avoids deprecated APIs
- Avoids third-party cookies
- Allows users to paste into input fields
- Avoids requesting the geolocation permission on page load
- Avoids requesting the notification permission on page load
- Displays images with correct aspect ratio
- Serves images with appropriate resolution
- Page has the HTML doctype
- Properly defines charset
- No browser errors logged to the console
- No issues in the Issues panel in Chrome Devtools
- Page has valid source maps


![alt text](docs/readme/image-22.png)

### Passed audits (8)

- Page isn’t blocked from indexing
- Document has a <title> element
- Document has a meta description
- Page has successful HTTP status code
- Links have descriptive text
- Links are crawlable
- Image elements have [alt] attributes
- Document has a valid hreflang

Latest production Lighthouse audit on 
[https://hearth-design-044ecd91e469.herokuapp.com/en/](https://hearth-design-044ecd91e469.herokuapp.com/en/) (emulated mobile Slow 4G):

**Performance: 98**
**Accessibility: 100**
**Best Practices: 100**
**SEO: 100**

**Core Metrics**: FCP 1.2 s, LCP 2.2 s, TBT 0 ms, CLS 0, Speed Index 1.4 s, TTFB ~120 ms

Remaining optimization targets:

Resize logo.avif to match its displayed size (~412x180, or up to 824x360 for retina) and re-compress the_world.avif to capture the ~49 KiB image savings, then run collectstatic and redeploy. (done✅)

Lazy-load mc-validate.js on newsletter form interaction/submit so the ~140 KiB script does not load during initial page render.

---

### HTTPS Testing

The application enforces HTTPS in production using Django security settings:

- SECURE_SSL_REDIRECT
- SECURE_PROXY_SSL_HEADER
- Secure session cookies
- Secure CSRF cookies

Testing confirmed that HTTP requests are automatically redirected to HTTPS.

---

## PEP8 Code Quality with **Ruff** 
(`charliermarsh.ruff`)

```python
ruff check .
```

### After running the first test the following problems have been found:

### 1. Unused variable created:
```python
cart, created = Cart.objects.get_or_create(user=request.user)
```

Has been changed to:
```python
cart, _ = Cart.objects.get_or_create(user=request.user)
```

### 2. Unused variable event:
```python
event, status_code = handle_stripe_webhook(payload, sig_header)
```

Has been changed to:
```python
_event, status_code = handle_stripe_webhook(payload, sig_header)
```

### 3. Translation warning (INT001):
```Python
message = _(
    f"Hi {form.cleaned_data['name']},\n\nThank you for reaching out..."
)
```
Wrong for Django i18n.

Has been replaced with:

```python
message = _(
    "Hi %(name)s,\n\n"
    "Thank you for reaching out to us. "
    "We've received your message and will get back to you shortly.\n\n"
    "Best regards,\n"
    "Hearth Design Team"
) % {"name": form.cleaned_data["name"]}
```

### 4, Variable name change:

The variable "created" has been replaced with "_created"

### After executing the test (ruff check .)

Result:
**All checks passed!**

---

## Additional Project Documentation

Additional documentation is available in the `docs/` directory:

docs/
├── user_stories.md
├── project_workflow.md
├── manual_testing.md
├── automated_testing.md
├── brand_positioning.md
├── newsletter_strategy.md
└── seo_strategy.md

### LINKS:
- [User Stories](docs/user_stories.md)
- [Project Workflow](docs/project_workflow.md)
- [Manual Testing](docs/manual_testing.md)
- [Automated Testing](docs/automated_testing.md)
- [Brand Positioning & Marketing Strategy](docs/brand_positioning.md)
- [Newsletter Strategy](docs/newsletter_strategy.md)
- [SEO Strategy](docs/seo_strategy.md)
  
---

## Credits & External Resources

### Educational & Reference Sources
- **[Code Institute](https://codeinstitute.net/):** Full-Stack Software Development curriculum, project structure guidance, and e-commerce concepts (including cart, checkout, and Stripe integration patterns).
- ***Django 5 By Example*** by Antonio Melé (Packt Publishing): Architectural guidance for building an online store, order/payment workflows, and Django internationalization (`i18n`).
- **[Django Documentation](https://docs.djangoproject.com/):** Core web framework, ORM expressions (`F()`, `Greatest()`, `select_for_update()`), authentication, localization (`makemessages` / `compilemessages`), and the `TestCase` framework.
- **[MDN Web Docs](https://developer.mozilla.org/):** Reference for semantic HTML5, ARIA accessibility attributes, fluid CSS `clamp()`, and `prefers-reduced-motion` rules.

### Frameworks, Cloud Services & Integration Documentation
- **[Stripe](https://stripe.com/) & [Stripe Docs](https://docs.stripe.com/):** Hosted Checkout Sessions, `stripe` Python SDK, webhook signature verification (`stripe.Webhook.construct_event`), and idempotent payment fulfillment.
- **[Cloudinary](https://cloudinary.com/) & [Cloudinary Docs](https://cloudinary.com/documentation):** Cloud image hosting, delivery, and media storage via `django-cloudinary-storage`.
- **[Neon](https://neon.tech/) & [Neon Docs](https://neon.tech/docs):** Serverless PostgreSQL database hosting (`psycopg`, `dj-database-url`, `sslmode=require`).
- **[Mailchimp](https://mailchimp.com/) & [Mailchimp Developer Docs](https://mailchimp.com/developer/):** Embedded newsletter subscription form and honeypot anti-spam field in the site footer.
- **[Heroku](https://www.heroku.com/) & [Heroku Dev Center](https://devcenter.heroku.com/):** Cloud application hosting, Gunicorn process setup (`Procfile`), and environment config vars.
- **[WhiteNoise](https://whitenoise.readthedocs.io/):** Compressed, cache-busted static file serving in production.

### Community Q&A (Stack Overflow)
- **[Django `i18n_patterns` and URL Language Prefixes](https://stackoverflow.com/questions/27475439/unable-to-set-language-after-using-i18n-pattern-to-show):** Reference for how language-prefixed URLs (`i18n_patterns`) interact with language switching and route resolution.
- **[Django `i18n_patterns` Default Language Prefix Behavior](https://stackoverflow.com/questions/13636604/django-i18n-default-language-without-path-prefixes):** Reference for how Django prefixes URLs across active locales (`prefix_default_language`).
- **[Django Translations & `compilemessages` Behavior](https://stackoverflow.com/questions/29687861/django-translations-does-not-work):** Reference for troubleshooting `.po` to `.mo` translation compilation and catalog updates.
- **[Stripe Webhook Security & Signature Verification](https://stackoverflow.com/questions/28295996/how-to-ensure-security-in-stripe-webhooks) & [Stripe-Signature Mismatch Troubleshooting](https://stackoverflow.com/questions/72115626/why-does-the-stripe-signature-header-never-match-the-signature-of-request-body):** Reference for validating incoming Stripe webhook events and avoiding signing-secret mismatches.

### Testing, Linting & Validation Tools
- **[Ruff](https://docs.astral.sh/ruff/):** Python linting and PEP 8 compliance checks (`charliermarsh.ruff`).
- **[W3C Markup Validation Service](https://validator.w3.org/) & [W3C CSS Validation Service](https://jigsaw.w3.org/css-validator/):** HTML5 and CSS3 standards validation.
- **[JSHint](https://jshint.com/):** JavaScript static code analysis.
- **[Google Lighthouse](https://developer.chrome.com/docs/lighthouse):** Performance, accessibility, best practices, and SEO auditing.

### Original Artwork & Media
- **Photography, Illustrations & Branding:** All print photography, digital illustrations, and brand logos featured in HEARTH Shop are original works created for the project.
- **Wireframes & Device Mockups:** Created specifically for HEARTH Shop and stored under `docs/readme/`.

---

## License

This project is licensed under the MIT License.

See the `LICENSE` file for details.

