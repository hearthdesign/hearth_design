# SEO Strategy

## Technical SEO Foundation
- **Search Engine Discovery:** Dedicated `robots.txt` and dynamic `sitemap.xml` routes (`pages/urls.py`, `shop/sitemaps.py`) expose active print galleries and core informational pages to crawlers.
- **Multilingual URL Structure:** Django `i18n_patterns` serves clean locale-prefixed paths across all 8 supported languages (`en`, `de`, `es`, `fr`, `it`, `ja`, `pt`, `zh-hans`) so localized content is indexable without duplicate-content confusion.
- **Performance & Media Optimization:** Cloudinary automatic format and quality transformations (`f_auto,q_auto`) reduce image payload size, supporting strong Core Web Vitals and Lighthouse performance scores.
- **Semantic HTML & Accessibility:** Descriptive `alt` attributes on artwork cards, clean heading hierarchy (`h1`–`h3`), and mobile-first responsive layouts support both accessibility and search indexing.

## On-Page & Content Strategy
- **Theme-Based Discovery:** Dedicated themed gallery views (*Nature*, *Animals*, *Architecture*, *Family*, *Abstract*) target high-intent long-tail queries (e.g., *"nature photography prints"*, *"minimalist animal illustration print"*).
- **Descriptive Metadata:** Each `Print` record maintains unique titles, clean slugs, medium classification (`photo` vs. `illustration`), and descriptive copy to strengthen relevance for medium- and subject-specific searches.

### International SEO

Language-specific URLs are implemented through Django internationalisation.

Each page automatically includes:

- A canonical URL to identify the preferred version of the page.
- Alternate language (`hreflang`) links for all supported languages.
- Language-prefixed routes generated through Django's internationalisation system.

These elements help search engines correctly index and serve the most relevant language version of a page to users.


**Sitemap.xml available and tested.**
**Robots.txt available and tested.**