---
name: claude-design-qa
description: Comprehensive design quality assurance — accessibility checks (WCAG 2.1), design consistency analysis, and component quality verification using browser tool.
---

# Design QA — Quality Assurance

Comprehensive design quality, accessibility, and consistency checks. Verifies WCAG 2.1 compliance.

## When to Use
- Pre-release design quality checks
- Accessibility compliance auditing
- Design system consistency verification
- Component library quality review
- UI regression detection

## Check Categories

### 1. Accessibility (WCAG 2.1)

| Level | Requirements |
|-------|-------------|
| **A** | Image alt text, form labels, language attributes |
| **AA** | Color contrast 4.5:1, touch targets 44px, font size 16px+ |
| **AAA** | Color contrast 7:1, extended text requirements |

**Detailed Checks:**
- `1.1.1` — Image alternative text
- `1.3.1` — Semantic HTML structure (H1 presence)
- `1.4.3` — Color contrast ratio
- `2.4.4` — Link/button text clarity
- `3.1.1` — Language attribute
- `3.3.2` — Form labels and error messages

### 2. Design Consistency
- Color palette uniformity across screens
- Typography system compliance (max 2 typefaces)
- Spacing pattern consistency (4px/8px grid)
- Component style uniformity
- Layout system consistency (Grid/Flex)

### 3. Component Quality
- Button variant count and style consistency
- Card component alignment
- Form element standardization
- Navigation pattern consistency
- Modal/dialog behavior

## Workflow

### Step 1: Capture Target Screens

Use `browser` to navigate to target screens:
```
browser start → navigate to URL → snapshot for element analysis
```

For multiple screens, capture each in sequence.

### Step 2: Accessibility Analysis

Analyze using browser snapshot data:
- Check for alt text on all `<img>` elements
- Verify form labels are present and connected
- Calculate color contrast ratios
- Check heading hierarchy (single H1, proper nesting)
- Verify touch target sizes (44px minimum)
- Check for language attribute on `<html>`

### Step 3: Consistency Check

Compare design elements across screens:
- Extract color palette from each screen
- Compare typography (font families, sizes, weights)
- Check spacing patterns
- Verify component styles match

### Step 4: Component Analysis

Catalog all UI components:
- Count variants per component type
- Check style consistency within variants
- Identify opportunities for consolidation

### Step 5: Generate Report

```
📊 Design QA Report
━━━━━━━━━━━━━━━━━━━━━━━━━━

## Overall Scores
| Item          | Score  | Status |
|---------------|--------|--------|
| Accessibility | 85/100 | ⚠️     |
| Consistency   | 92/100 | ✅     |
| Components    | 78/100 | ⚠️     |
| **Overall**   | **85** | **⚠️** |

## Accessibility Issues
### 🔴 Critical
- 3 images missing alt text
  → Add descriptive alt text

### 🟠 Serious
- 2 text colors lack contrast (3.2:1, need 4.5:1)
  → Darken text or lighten background

### 🟡 Moderate
- Duplicate H1 tags found
  → Use single H1 per page

## Priority Fixes
1. 🔴 Add alt text to all images
2. 🟠 Improve text color contrast
3. 🟡 Remove duplicate H1 tags
4. 🟢 Consolidate card component variants
```

## Auto-Fix Suggestions

For common issues, suggest automated fixes:
- **Missing alt text**: Generate alt text from image context
- **Color contrast**: Suggest darker/lighter alternatives
- **Font sizes**: Increase to minimum 16px
- **Touch targets**: Increase to 44px minimum

## Configuration

Specify QA level and aspects:
- **WCAG Level**: A (basic), AA (standard), AAA (strict)
- **Aspects**: accessibility, consistency, components, all
- **Target**: Specific screen or entire project

## Tools Used
- **browser**: Navigate to screens, capture snapshots for analysis
- **read**: Read HTML/CSS source for detailed checks
- **write**: Generate QA reports
- **image_generate**: Visual reference for fixes
- **web_search**: Look up WCAG guidelines and best practices

## Best Practices

1. **Test early and often** — don't wait until release
2. **Use AA as minimum** — AAA for public-facing products
3. **Check real content** — not just placeholder text
4. **Test on real devices** — browser tool for desktop, manual for mobile
5. **Document exceptions** — track known issues and remediation plans
