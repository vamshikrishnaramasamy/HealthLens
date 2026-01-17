# Health Lens App Icons

This folder contains the app icons for Health Lens.

## Available Icons

### icon.svg
- **Size**: 512x512px
- **Format**: SVG (scalable)
- **Use**: High-resolution displays, marketing materials, app stores
- **Features**: Detailed pill icon with gradient background and decorative dots

### icon-simple.svg
- **Size**: 192x192px
- **Format**: SVG (scalable)
- **Use**: Favicons, PWA icons, smaller displays
- **Features**: Simplified pill icon, cleaner design for small sizes

## How to Use

### As Favicon
Add to your HTML `<head>`:
```html
<link rel="icon" type="image/svg+xml" href="/static/icon-simple.svg">
```

### As PWA Icon
Reference in your manifest.json:
```json
{
  "icons": [
    {
      "src": "/static/icon-simple.svg",
      "sizes": "192x192",
      "type": "image/svg+xml"
    },
    {
      "src": "/static/icon.svg",
      "sizes": "512x512",
      "type": "image/svg+xml"
    }
  ]
}
```

### Converting to PNG
If you need PNG versions, you can convert these SVG files using:
- Online tools: https://cloudconvert.com/svg-to-png
- Command line: `convert icon.svg -resize 512x512 icon-512.png`
- Photoshop/Illustrator: Open SVG and export as PNG

## Color Scheme
- **Primary Purple**: #a855f7
- **Secondary Pink**: #ec4899
- **White**: #ffffff

## Design Notes
The pill icon represents medication management, which is the core function of Health Lens. The gradient from purple to pink creates a modern, friendly appearance while maintaining medical professionalism.
