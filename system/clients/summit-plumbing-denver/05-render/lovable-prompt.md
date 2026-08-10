Build a single-page marketing site. Plain HTML, CSS, and minimal JS. No framework, no build step.

DESIGN TOKENS (use these literal values, nothing else):
{
  "colors": {
    "bg": "#F6F5F1",
    "surface": "#FFFFFF",
    "surface2": "#ECEAE3",
    "ink": "#232B33",
    "muted": "#5C6670",
    "accent": "#9A5E1C",
    "accent_fg": "#FFFFFF",
    "accent_soft": "#F5E4CD",
    "border": "#D8D5CC",
    "footer_bg": "#232B33",
    "footer_ink": "#E8E5DD"
  },
  "fonts": {
    "display": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif",
    "body": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif",
    "display_weight": "800"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "16px"
  },
  "shadow": "0 8px 24px rgba(35,43,51,.10)"
}

SECTIONS in this exact order, content verbatim from the JSON below. Do not rewrite any text.
{
  "slots": {
    "hero.headline": "Denver plumbing, fixed today",
    "hero.sub": "Licensed plumbers across Denver metro. On time, upfront pricing, and a real person on the phone in minutes.",
    "hero.cta": "Book a plumber",
    "hero.cta_note": "No call-out fee when we do the work",
    "trust.0.label": "Colorado license MP-00417",
    "trust.1.label": "4.9 stars from 212 Google reviews",
    "trust.2.label": "Serving Denver since 2009",
    "trust.3.label": "Insured and bonded",
    "problem.heading": "A small leak never stays small",
    "problem.body": "Water damage grows by the hour. Waiting days for a callback turns a small fix into a major repair. You need a plumber who answers now.",
    "problem.pains.0": "Leaks and burst pipes spreading damage while you wait",
    "problem.pains.1": "Drains blocked at the worst possible moment",
    "problem.pains.2": "Water heaters failing on the coldest night of the year",
    "guide.heading": "The plumber your neighbors already use",
    "guide.empathy": "Nobody plans for a flooded kitchen. We answer the phone, show up in the window we promise, and explain the fix in plain English before we start.",
    "guide.authority": "Licensed and insured, serving Denver since 2009. Rated 4.9 stars by 212 Google reviewers. Flat-rate pricing, upfront, on every job.",
    "services.heading": "What we fix",
    "services.0.name": "Emergency repairs",
    "services.0.body": "Burst pipes, active leaks, and flooding. Same-day response across Denver metro.",
    "services.1.name": "Drain cleaning",
    "services.1.body": "Blocked sinks, tubs, and sewer lines cleared right the first time.",
    "services.2.name": "Water heaters",
    "services.2.body": "Repair or replace, tank or tankless, with honest advice on which saves you money.",
    "services.3.name": "Fixture install",
    "services.3.body": "Faucets, toilets, disposals, and remodel rough-in, all done to code.",
    "plan.heading": "Three steps to fixed",
    "plan.steps.0.title": "Book online or call",
    "plan.steps.0.body": "Pick a time on our calendar or call us. A real person answers.",
    "plan.steps.1.title": "Get an upfront price",
    "plan.steps.1.body": "We diagnose and quote a flat price before any work starts.",
    "plan.steps.2.title": "Fixed, and cleaned up",
    "plan.steps.2.body": "We do the work, test it, and leave your home the way we found it.",
    "testimonials.heading": "What Denver says",
    "testimonial.0.quote": "Mike had our burst pipe fixed in under an hour. The price he quoted was the price we paid.",
    "testimonial.0.author": "Sarah K.",
    "testimonial.0.context": "Wash Park",
    "testimonial.1.quote": "Called at 7am with a dead water heater. Hot showers by dinner.",
    "testimonial.1.author": "Dan R.",
    "testimonial.1.context": "Aurora",
    "testimonial.2.quote": "Third time using them. Same story every time: on time, fair price, no mess.",
    "testimonial.2.author": "Priya M.",
    "testimonial.2.context": "Highlands Ranch",
    "faq.heading": "Good questions",
    "faq.0.q": "Do you charge a call-out fee?",
    "faq.0.a": "No fee when we do the work. If you decline the quote, a small visit fee applies.",
    "faq.1.q": "Are you licensed and insured?",
    "faq.1.a": "Yes. Colorado master plumber license, insured and bonded. Our license number sits in the footer.",
    "faq.2.q": "How fast is emergency service?",
    "faq.2.a": "Same day across Denver metro. For active leaks we aim for two hours or less.",
    "faq.3.q": "Do you give exact prices?",
    "faq.3.a": "Yes. You get a flat-rate quote before work starts. The number we quote is the number you pay.",
    "final.heading": "Stop the leak before it spreads",
    "final.body": "Book now and a licensed Denver plumber will be on the phone with you in minutes.",
    "final.cta": "Book a plumber"
  },
  "ops": {
    "business_name": "Summit Plumbing",
    "phone_display": "(720) 555-0138",
    "phone_primary": "+17205550138",
    "address_city": "Denver",
    "address_state": "CO",
    "service_area": "Denver metro",
    "hours_weekday": "7am to 7pm",
    "hours_weekend": "8am to 5pm",
    "booking_url": "#book",
    "review_link": "https://example.com/g/summit-plumbing/reviews",
    "license_number": "MP-00417",
    "years_in_business": "16",
    "emergency_phone": "(720) 555-0138",
    "owner_name": "Mike Alvarez"
  },
  "media": {
    "logo": "../03-assets/logo.svg"
  }
}

RULES: one primary CTA style; body text >= 16px; contrast >= 4.5:1; nothing scrolls horizontally
at 390/768/1440; respect prefers-reduced-motion; FAQ as native details/summary; sticky minimal header.
NON-GOALS: do not add sections, do not rewrite copy, do not substitute colors, do not add stock photos.