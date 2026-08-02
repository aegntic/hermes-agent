# Inline Styles with TypeScript Strict Mode

## Pattern

```tsx
import type { CSSProperties } from 'react'

const styles = {
  container: {
    display: 'flex',
    flexDirection: 'column' as const,
    alignItems: 'center' as const,
    justifyContent: 'center' as const,
    gap: '16px',
    padding: '24px',
  } as CSSProperties,
  text: {
    fontSize: '16px',
    lineHeight: 1.5,
    textAlign: 'center' as const,
    color: '#F5F0E6',
  } as CSSProperties,
}

export function Component() {
  return (
    <div style={styles.container}>
      <p style={styles.text}>Hello</p>
    </div>
  )
}
```

## Why `as const`?

Without `as const`, TypeScript infers `'column'` as `string`, but `CSSProperties['flexDirection']` expects `FlexDirection | undefined` (a union of literal types). `as const` narrows to the exact literal, satisfying the type.

## Common Properties Needing `as const`

| Property | Values |
|----------|--------|
| `textAlign` | `'left' \| 'center' \| 'right' \| 'justify' \| 'start' \| 'end'` |
| `flexDirection` | `'row' \| 'column' \| 'row-reverse' \| 'column-reverse'` |
| `justifyContent` | `'flex-start' \| 'flex-end' \| 'center' \| 'space-between' \| 'space-around' \| 'space-evenly'` |
| `alignItems` | `'flex-start' \| 'flex-end' \| 'center' \| 'baseline' \| 'stretch'` |
| `alignSelf` | `'auto' \| 'flex-start' \| 'flex-end' \| 'center' \| 'baseline' \| 'stretch'` |
| `position` | `'static' \| 'relative' \| 'absolute' \| 'fixed' \| 'sticky'` |
| `display` | `'block' \| 'inline' \| 'flex' \| 'inline-flex' \| 'grid' \| 'inline-grid' \| 'none'` |

## Alternative: Spread with `as const`

```tsx
<div style={{
  ...styles.container,
  flexDirection: 'row' as const,
}}>
```