# Banking Scam Alert — Visual Refresh

This update refreshes the interface while preserving the existing Flask routes, scanner behavior, machine-learning pipeline, model artifact, and SQLite database implementation.

## What changed

- Replaced the large blue gradient treatment with a more restrained charcoal and teal palette.
- Added Manrope for headings, DM Sans for interface text, and Noto Sans Devanagari as a Nepali-script font fallback.
- Simplified the navigation, hero section, labels, cards, status tags, and footer.
- Improved form focus states, button feedback, table hover states, and responsive spacing.
- Added subtle page-entry and hover transitions, with reduced-motion preferences respected.
- Updated the scanner page wording and small interface labels; the form fields and analysis endpoint remain the same.

## Files changed

- `app/templates/base.html`
- `app/templates/index.html`
- `app/static/app.css` (new)

No model, training data, Flask route, or database code was changed.

## Font loading

The preferred typefaces are loaded from Google Fonts when an internet connection is available. System and Devanagari-capable fallback fonts are included in the CSS font stacks so the layout remains usable when the font service is unavailable.
