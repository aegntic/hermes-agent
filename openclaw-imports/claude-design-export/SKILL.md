---
name: claude-design-export
description: Design system export for developer handoff — generate tokens, component code, and documentation in multiple formats (CSS, Tailwind, SCSS, React, Vue, HTML).
---

# Design Export — Developer Handoff

Generate complete design system packages for delivering designs to developers. Exports design tokens, component code, and usage documentation.

## When to Use
- Preparing design-to-developer handoff packages
- Exporting design tokens in multiple formats
- Generating component code from designs
- Creating style guides and documentation
- Converting design files to implementation-ready code

## Supported Output Formats

### Token Formats
- CSS Custom Properties (`variables.css`)
- Tailwind Config (`tailwind.config.js`)
- SCSS Variables (`_variables.scss`)
- JSON Tokens (`tokens.json`)

### Component Formats
- React (JSX with CSS variables)
- Vue (SFC with scoped styles)
- HTML (plain HTML + CSS)

## Export Package Structure

```
design-system-export/
├── tokens/
│   ├── variables.css
│   ├── tailwind.config.js
│   ├── _variables.scss
│   └── tokens.json
├── components/
│   ├── react/          (or vue/ or html/)
│   │   ├── Button.jsx
│   │   ├── Card.jsx
│   │   └── Input.jsx
├── screens/
│   ├── login/
│   │   ├── index.html
│   │   ├── styles.css
│   │   └── preview.png
├── docs/
│   ├── README.md
│   ├── style-guide.md
│   ├── colors.md
│   ├── typography.md
│   └── components.md
```

## Generation Workflow

### Step 1: Analyze Design Source

Use `browser` to capture design specifications:
```
browser start → navigate to design → snapshot for element analysis
```

Use `read` to examine existing design files or screenshots.

### Step 2: Extract Design Tokens

Generate token files in all formats using `write`:

**CSS Custom Properties:**
```css
:root {
  --color-primary: #667eea;
  --color-secondary: #764ba2;
  --font-size-base: 16px;
  --spacing-1: 4px;
  --spacing-2: 8px;
  --radius-md: 8px;
}
```

**Tailwind Config:**
```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: '#667eea',
        secondary: '#764ba2',
      },
      spacing: { '1': '4px', '2': '8px', '3': '16px' },
    }
  }
};
```

**SCSS Variables:**
```scss
$color-primary: #667eea;
$color-secondary: #764ba2;
$font-size-base: 16px;
```

### Step 3: Generate Components

Use `write` to create component files in the requested format:

**React Example:**
```jsx
export const Button = ({ children, variant = 'primary', ...props }) => (
  <button className={`btn btn-${variant}`} {...props}>
    {children}
  </button>
);
```

**Vue Example:**
```vue
<template>
  <button :class="['btn', `btn-${variant}`]">
    <slot></slot>
  </button>
</template>
```

**HTML Example:**
```html
<button class="btn btn-primary">Click me</button>
```

### Step 4: Generate Style Guide

Create comprehensive documentation with `write`:
- Colors palette with hex values and usage guidelines
- Typography scale with font sizes and weights
- Spacing system documentation
- Component usage examples
- Accessibility notes

### Step 5: Package and Deliver

Report what was generated:
```
✅ Design System Export Complete!

📦 Package Contents:
├── 📁 tokens/     → 4 files (CSS, Tailwind, SCSS, JSON)
├── 📁 components/ → 8 components (React format)
├── 📁 screens/    → 5 screens (HTML + preview)
└── 📁 docs/       → 5 documents

💾 Saved to: ./design-system-export/
```

## Usage Examples

### Export Everything
```
Generate a complete design system export with all token formats and React components.
```

### Specific Formats
```
Export design tokens as Tailwind config and components as Vue SFCs.
```

### Tokens Only
```
Generate only CSS custom properties and JSON tokens, no components.
```

## Quality Checks

- Token values are consistent across all formats
- Color contrast meets WCAG 2.1 AA (4.5:1 for text)
- Component code follows framework conventions
- Documentation is complete and accurate

## Tools Used
- **write**: Generate all output files (tokens, components, docs)
- **read**: Read design source files
- **browser**: Analyze live designs for token extraction
- **image_generate**: Create placeholder assets if needed

## Best Practices

1. **Multi-format tokens** — always generate at least CSS + one framework config
2. **Document everything** — developers need usage guidelines, not just values
3. **Consistent naming** — use semantic names (primary, secondary) not hex codes
4. **Accessibility built-in** — include contrast ratios and usage notes
5. **Version tokens** — track design system versions alongside code
