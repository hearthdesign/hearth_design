# Hearth Shop — Manual Testing

## Table of Contents

- [Hearth Shop — Manual Testing](#hearth-shop--manual-testing)
  - [Table of Contents](#table-of-contents)
  - [Testing Scope](#testing-scope)
  - [Cross-Browser Testing](#cross-browser-testing)
  - [Deployment Security Validation](#deployment-security-validation)
    - [Django Deployment Check](#django-deployment-check)
  - [US-01 Audit Existing Application](#us-01-audit-existing-application)
    - [Test Case 1](#test-case-1)
  - [US-02 Browse Product Catalogue](#us-02-browse-product-catalogue)
    - [Test Case 1](#test-case-1-1)
    - [Test Case 1](#test-case-1-2)
    - [Test Case 2](#test-case-2)
    - [Test Case 3](#test-case-3)
  - [Visual Verification Screenshots](#visual-verification-screenshots)
  - [](#)
  - [System Validation](#system-validation)
    - [Django System Check](#django-system-check)
  - [SEO files test](#seo-files-test)
    - [robots.txt and sitemap.xml](#robotstxt-and-sitemapxml)
      - [Problem](#problem)
      - [Solution Use --keepdb to Reuse the Test Database](#solution-use---keepdb-to-reuse-the-test-database)
      - [Result](#result)


## Testing Scope

**Areas tested:**

- Navigation
- Internationalisation
- Theme filtering
- Authentication
- Cart functionality
- Checkout flow
- Contact form validation
- Responsive layouts
- Review and rating functionality

**Manual testing completed successfully.**

**Results:**

- All critical user journeys completed successfully.
- Theme filtering verified across all supported languages.
- Language switching verified without data loss.
- Automated tests: 22 passed.
- Manual tests: completed successfully.

## Cross-Browser Testing

The application was manually tested across multiple modern browsers to verify consistent behaviour, layout rendering, navigation, internationalisation, forms, checkout workflow, and responsive design.

**Browsers tested:**

- Microsoft Edge
- Google Chrome
- Brave Browser
- DuckDuckGo Browser

**Areas verified across browsers:**

- Navigation and routing
- Internationalisation and language switching
- Theme filtering
- User registration and authentication
- Product galleries
- Shopping cart functionality
- Stripe checkout flow
- Contact form validation
- Order history
- Responsive layouts
- Review and rating functionality

**Result:** All tested functionality behaved consistently across supported browsers without critical issues.

## Deployment Security Validation

### Django Deployment Check

**Objective**

Verify that the project follows Django production security recommendations.

**Command**

```bash
python manage.py check --deploy
```

**Result**

The deployment audit was performed during local development with DEBUG=True. Warnings related to HTTPS enforcement, HSTS, secure cookies, CSRF cookie security, and debug mode are expected in the development environment.

The production configuration (DEBUG=False) enables:

- HTTPS redirection
- HTTP Strict Transport Security (HSTS)
- Secure session cookies
- Secure CSRF cookies
- Clickjacking protection
- Content type sniffing protection
- Environment-managed secret keys

**Status**

Pass

## US-01 Audit Existing Application

### Test Case 1

**Objective**
Verify application runs locally.

**Steps**

1. Activate virtual environment.
2. Run server.

**Expected Result**
Homepage loads correctly.

**Actual Result**
Homepage loaded successfully.

**Status**
Pass

## US-02 Browse Product Catalogue

### Test Case 1

**Objective**
Verify products display correctly.

**Steps**
1. Open homepage.
2. Open gallery page.

**Expected Result**
Products display names, images and prices.

**Actual Result**
Products displayed correctly.

**Status**
Pass

---

**PHOTOGRAPHY GALLERY**
![alt text](image-2.png)

**ILLUSTRATION GALLERY**
![alt text](image-1.png)

**LANGUAGES**
ENGLISH
![alt text](image-3.png)
ITALIAN
![alt text](image-4.png)
GERMAN
![alt text](image-5.png)
FRENCH
![alt text](image-6.png)
PORTUGUESE
![alt text](image-7.png)
JAPANESE
![alt text](image-8.png)
CHINESE
![alt text](image-9.png)

**Internationalisation applies to:**

- Navigation
- Buttons
- Forms
- Validation messages
- Page titles
- Ecommerce workflow
- Cart
- Stripe Checkout Verification

Artwork titles and theme names remain editor-defined content and are not translated.
Each language in the languages list (navbar dropdown menu) is kept in its original

### Test Case 1

**Objective**

Verify that a successful Stripe checkout creates an order.

**Steps**

Add a print to the cart.
Proceed to checkout.
Complete payment using a Stripe test card.
Allow Stripe webhook processing.

**Expected Result**

Order created successfully.
Order appears in Order History.
Payment marked as paid.

**Actual Result**

Order was created successfully and displayed in Order History.

**Status**

Pass

---

### Test Case 2

**Objective**

Verify that completed orders clear the shopping cart.

**Steps**

Add products to cart.
Complete checkout.
Return to cart.

**Expected Result**

Cart is empty after payment.

**Actual Result**

Cart was cleared successfully.

**Status**

Pass

--- 

### Test Case 3

**Objective**

Verify duplicate Stripe webhook events do not create duplicate orders.

**Steps**

Trigger webhook processing.
Re-submit the same Stripe session.

**Expected Result**

Only one order exists for the Stripe session.

**Actual Result**

Duplicate order creation prevented successfully.

**Status**

Pass

---

## Visual Verification Screenshots

CONTACT FORM
![alt text](image-27.png)


CHECK OUT
![alt text](image-23.png)
![alt text](image-24.png)

CART
![alt text](image-22.png)

PAYMENT
![alt text](image-10.png)

PAYAMENT CONFIRMATION
![alt text](image-11.png)
![alt text](image-25.png)

ORDER (OLD)
![alt text](image-12.png)

ORDER (NEW)
![alt text](image-13.png)
![alt text](image-26.png)

REGISTRATION
![alt text](image-21.png)

LOGIN
![alt text](image-14.png)
![alt text](image-15.png)

UPLOAD IMAGES
![alt text](image-16.png)
![alt text](image-17.png)

DJANGO ADMIN
![alt text](image-18.png)
![alt text](image-19.png)
![alt text](image-20.png)
---

## System Validation

### Django System Check

**Objective**

Verify that the Django project configuration contains no configuration, application, template, middleware, URL routing, or model issues.

**Command**

```bash
python manage.py check
```

**Expected Result**

System check identified no issues (0 silenced).

**Actual Result**

System check identified no issues (0 silenced).


## SEO files test 

### robots.txt and sitemap.xml
(pages/tests.py)

```python
# pages/tests.py
from django.test import TestCase
from django.urls import reverse


class SEOFilesTestCase(TestCase):
    def test_robots_txt_returns_200(self):
        """Test that robots.txt is accessible and returns HTTP 200"""
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        # Verify it's served as plain text
        self.assertIn("text/plain", response["Content-Type"])

    def test_sitemap_xml_returns_200(self):
        """Test that sitemap.xml is accessible and returns HTTP 200"""
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        # Verify it's served as XML
        self.assertIn("xml", response["Content-Type"])
```

run:
```python
python manage.py test
```
#### Problem
in execute raise ex.with_traceback(None)
django.db.utils.OperationalError: 
database "test_neondb" is being accessed by other users
DETAIL:  There is 1 other session using the database.

#### Solution Use --keepdb to Reuse the Test Database

```python
python manage.py test --keepdb
```

#### Result
Found 22 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
...
Ran 22 tests in 22.110s
OK