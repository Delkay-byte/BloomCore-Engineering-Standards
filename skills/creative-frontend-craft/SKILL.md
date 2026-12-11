---
name: creative-frontend-craft
description: Build high-craft animated frontends, scroll-choreographed UIs, mobile-first app navigation, and audit or refactor generic AI-slop interfaces into senior-level UI/UX. Use whenever creating, redesigning, animating, or polishing a web frontend, landing page, or existing UI that looks generic or AI-generated.
---

# creative-frontend-craft

Build and refactor web frontends with senior-level motion craft, mobile-first ergonomics, and unmistakable visual character instead of generic template layouts.

## When to Use

- Building a new frontend, landing page, showcase, or interactive web app where visual craft and motion matter.
- Redesigning or upgrading an existing frontend that suffers from "AI slop" (cookie-cutter hero-plus-3-cards layouts, generic gradients, repetitive copy, or jittery animations).
- Adding scroll-linked choreography, reveal transitions, interactive drawers/modals, or mobile bottom navigation bars.
- Reviewing or auditing UI/UX implementation quality before shipping a demo or client pitch.

## Steps

### 1. Audit or Anchor Visual Direction First
- When refactoring an existing UI, identify what feels generic first: uniform card grids, cliché purple/cyan glows, unmotivated bounce animations, or cramped mobile spacing.
- Establish a coherent design system before writing components: choose a clear color hierarchy (surfaces, ink, primary and secondary accents), pair a distinctive display/editorial font with a crisp body/UI font, and lock in one consistent motion language.
- Keep core domain copy grounded, specific, and realistic rather than placeholder buzzwords.

### 2. Engineer Motion With Purpose and Restraint
- Tie scroll-driven reveals and spatial transitions (such as entrance/door reveals, curtain parts, or section progress) to GPU-composited properties (`transform` and `opacity`).
- Keep entrance animations snappy (typically under 600ms) with clean easing curves or tuned spring physics instead of sluggish or bouncy defaults.
- Reserve dramatic motion for focal moments (like hero reveals or state transitions) so secondary UI stays calm and readable.
- Always honor `prefers-reduced-motion` with clean non-scrolling or instant-state fallbacks.

### 3. Build Mobile-First Without Compromise
- Design mobile layouts as first-class app experiences, not shrunk desktop pages.
- For mobile navigation on content-rich or pitch-ready apps, use a fixed bottom navigation bar with clear icons, short labels, safe-area bottom padding, and active scroll or route state so primary actions stay within thumb reach.
- Ensure interactive controls have generous tap targets (at least 44px to 48px) and add enough bottom page padding so fixed bars never cover footers or CTAs.

### 4. Structure Modular, Maintainable Frontend Code
- Separate domain data/content from UI components so copy, pricing, links, and media slots can be swapped quickly.
- Use explicit aspect ratios on media containers to prevent layout shift (CLS).
- Clean up event listeners, observers, and animation frames on unmount, and verify foreground contrast stays legible over dynamic backgrounds.

## Gotchas

- Do not animate layout-thrashing properties (`width`, `height`, `top`, `left`, `margin`) in scroll or hover loops when `transform` achieves the effect cleanly.
- Do not let decorative motion or ambient backgrounds reduce text contrast or distract from primary conversion actions.
- Do not leave generic "AI slop" patterns untouched during a refactor; actively replace repetitive templates with intentional hierarchy, spacing, and tactile feedback.
