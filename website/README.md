# SmartHome Realtor Website

A modern, responsive single-page website for the SmartHome Realtor project with bilingual support (English/French).

## Features

- **Single Page Design**: All content on one page with smooth navigation
- **Bilingual Support**: Switch between English and French
- **Image Carousel**: Automatic slideshow with manual navigation
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Modern UI**: Trust & Tech color scheme with professional design
- **Smooth Animations**: Scroll animations and hover effects

## Color Scheme

The website uses the Trust & Tech color palette:

- **Primary**: #2563EB (Blue 600) - Main buttons and links
- **Secondary**: #0EA5E9 (Cyan 500) - Highlights and secondary elements
- **Accent**: #F59E0B (Amber 500) - CTAs and special prices
- **Neutrals**: #0F172A, #111827, #E5E7EB, #F8FAFC - Text and backgrounds
- **Semantic**: Success #10B981, Warning #F59E0B, Error #EF4444, Info #0EA5E9

## File Structure

```
website/
├── index.html          # Main HTML file
├── styles.css          # CSS styles with Trust & Tech theme
├── script.js           # JavaScript for interactivity
└── README.md           # This file
```

## Sections

1. **Hero Section**: Image carousel with app features
2. **App Description**: Information about the application
3. **Download Section**: Links to web app, Android, and iOS versions
4. **About Us**: Company information and statistics

## Setup

1. Open `index.html` in a web browser
2. No additional setup required - all dependencies are loaded from CDN

## Customization

### Images
Replace the placeholder images in the carousel and sections with your own:
- Hero carousel images
- App interface image
- About us team image

### Content
Update the text content in `index.html`:
- Company name and branding
- App descriptions
- Contact information
- Download links

### Colors
Modify the CSS variables in `styles.css` to change the color scheme:
```css
:root {
    --primary: #2563EB;
    --secondary: #0EA5E9;
    --accent: #F59E0B;
    /* ... other colors */
}
```

### Translations
Add or modify translations in the `translations` object in `script.js`:
```javascript
const translations = {
    en: { /* English translations */ },
    fr: { /* French translations */ }
};
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Mobile Features

- Touch swipe support for carousel
- Responsive navigation
- Mobile-optimized layouts
- Touch-friendly buttons

## Performance

- Optimized images
- Minimal external dependencies
- Efficient CSS and JavaScript
- Fast loading times




