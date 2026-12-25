---
name: "Fieldwork Architectural Review"
description: "Warm architectural paper surfaces paired with deep forest green accents and crisp geometric typography for residential construction cost reviews."
---

## Overview

Fieldwork is a calm, transparent client portal for residential construction cost reviews and project sign-off. The aesthetic draws from architectural studio specifications: warm limestone-paper surfaces, crisp hairline dividers, deep forest-sage accents, and restrained motion that brings architectural renders and material schedules to life without visual noise.

## Colors

The palette pairs warm paper neutrals (`#FEF9F0` surface, `#F2EDE5` container) with a grounded architectural forest green (`#144227` primary, `#2D5A3D` primary-container) and muted terracotta-rose tertiary accents for revision or variance signals.

```yaml
colors:
  light:
    primary: "#144227"
    on-primary: "#FFFFFF"
    primary-container: "#2D5A3D"
    on-primary-container: "#9ED0AB"
    secondary: "#516354"
    on-secondary: "#FFFFFF"
    secondary-container: "#D3E8D5"
    on-secondary-container: "#56695A"
    tertiary: "#5C2B33"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#774149"
    on-tertiary-container: "#F9B1B9"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    surface: "#FEF9F0"
    surface-dim: "#DED9D1"
    surface-bright: "#FEF9F0"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F8F3EA"
    surface-container: "#F2EDE5"
    surface-container-high: "#EDE8DF"
    surface-container-highest: "#E7E2D9"
    on-surface: "#1D1C16"
    on-surface-variant: "#414942"
    outline: "#717971"
    outline-variant: "#C1C9C0"
    inverse-surface: "#32302B"
    inverse-on-surface: "#F5F0E7"
  dark:
    primary: "#A1D2AD"
    on-primary: "#07381E"
    primary-container: "#2D5A3D"
    on-primary-container: "#9ED0AB"
    secondary: "#B8CCBA"
    on-secondary: "#233428"
    secondary-container: "#394B3D"
    on-secondary-container: "#A6BAA9"
    tertiary: "#FCB3BC"
    on-tertiary: "#502129"
    tertiary-container: "#774149"
    on-tertiary-container: "#F9B1B9"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    surface: "#15130F"
    surface-dim: "#15130F"
    surface-bright: "#3B3933"
    surface-container-lowest: "#0F0E0A"
    surface-container-low: "#1D1C16"
    surface-container: "#21201A"
    surface-container-high: "#2C2A24"
    surface-container-highest: "#36352F"
    on-surface: "#E7E2D9"
    on-surface-variant: "#C1C9C0"
    outline: "#8B938B"
    outline-variant: "#414942"
    inverse-surface: "#E7E2D9"
    inverse-on-surface: "#32302B"
```

## Typography

**Manrope** leads all architectural headings and cost totals with clean geometric precision, **DM Sans** handles body copy, form fields, and navigation tabs, and **Red Hat Mono** anchors tabular quantities, unit costs, and document versions.

```yaml
typography:
  display-lg:
    fontFamily: "Manrope"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 50px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Manrope"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Manrope"
    fontSize: 34px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.4px
  headline-lg-mobile:
    fontFamily: "Manrope"
    fontSize: 26px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.2px
  headline-md:
    fontFamily: "Manrope"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.2px
  headline-sm:
    fontFamily: "Manrope"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "DM Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "DM Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
    letterSpacing: 0px
  body-sm:
    fontFamily: "DM Sans"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "DM Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "DM Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.4px
  label-sm:
    fontFamily: "Red Hat Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.6px
```

## Layout & Spacing

Desktop layouts use a centered max-width container (`1240px`) with generous `32px` page margins and `24px` grid gutters. On mobile, multi-column hero and split panels collapse cleanly to a single column with `16px` gutters.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 32px
```

## Elevation & Depth

Hierarchy relies on tonal surface stepping (`surface` → `surface-container-low` → `surface-container-lowest`) paired with crisp `1px` `outline-variant` borders rather than heavy drop shadows. Elevated interactive overlays and architectural callout pins use a soft, low-opacity ambient shadow.

## Shapes

Cards and architectural media frames use a crisp `16px` (`lg`) radius, inputs and buttons use `10px` (`DEFAULT`), and status pills use `full`.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Motion reinforces architectural clarity: staggered `surface-enter` reveals on load, smooth `transform` + `opacity` transitions on interactive tabs, subtle parallax/ambient light motion on the architectural render, and smooth bar-width/counter transitions for cost breakdowns. All animations respect `prefers-reduced-motion`.

```yaml
motion:
  state-change:
    duration: 140ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 320ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 180ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
  ambient-drift:
    duration: 12000ms
    delay: 0ms
    timingFunction: ease-in-out
```

## Voice & Content Strategy

Copy is plain-spoken, reassuring, and transparent — built for homeowners reviewing a major residential build. Use sentence case for headings and action verbs for decisions (`Approve estimate`, `Request revision`, `Sign approval`). Format all currency in `USD` with `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
