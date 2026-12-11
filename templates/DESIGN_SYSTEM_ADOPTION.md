# BloomCore design system adoption checklist

> **TEMPLATE** - Copy into a product's documentation and complete it. This is the
> record a frontend review checks against `standards/FRONTEND_UI_UX_STANDARD.md`.

Standard version adopted: ______ (`BC-SEC-STD-001`)   Toolkit version: ______
Frontend standard: `BC-SEC-STD-FE-001`   Product: ______   Date: ______
Owner: ______   Reviewer: ______

Mark each row `Verified in code`, `Verified in config`, `Assumption`, `Unknown`,
`Blocked`, or `Exception (id)`. A green build is not evidence for any row.

## 1. Tokens

| Item | Where defined | Status | Evidence |
|---|---|---|---|
| Surface tokens (page, raised, sunken, overlay) | | | |
| Ink levels (primary, secondary, muted, inverse) | | | |
| Brand and accent colours | | | |
| Semantic status colours, each with tinted + strong variant | | | |
| Type scale with line heights; money uses tabular numerals | | | |
| Spacing scale (no arbitrary one-off values) | | | |
| Named radii applied by component role | | | |
| Named elevation levels with documented meaning | | | |
| One token layer; no duplicate token source | | | |

Grep evidence for raw values escaping the token layer (attach output):

```bash
# Hex colours and one-off rgb/rgba outside the token file
grep -rnE "#[0-9a-fA-F]{3,8}\b|rgba?\(" src --include=*.tsx --include=*.vue --include=*.svelte | grep -v "globals.css"
```

## 2. Components

| Component | Variants covered | States covered (hover, focus, disabled, loading, error) | Status |
|---|---|---|---|
| Button | | | |
| Input / select / textarea | | | |
| Checkbox / radio / switch | | | |
| Table / data list | | | |
| Panel / card | | | |
| Tabs | | | |
| Badge / status indicator | | | |
| Dialog / sheet | | | |
| Toast | | | |
| Pagination | | | |
| Navigation (top, sidebar, bottom) | | | |
| Skeleton | | | |
| Empty state | | | |
| Error state | | | |

## 3. Interaction requirements

| Requirement | Status | Evidence |
|---|---|---|
| Every visible control performs its advertised action (inventory attached) | | |
| No placeholder, "coming soon" or decorative interactive controls | | |
| Form focus stays stable while typing; validation does not blur the field | | |
| Duplicate submissions blocked | | |
| Errors explain the problem and the recovery step | | |
| Success and failure feedback use one consistent mechanism | | |
| Safe user input preserved across navigation and retry | | |
| Empty, loading, success, error and offline states exist for every data view | | |
| Skeletons mirror the content they replace | | |

## 4. Responsive and accessibility

| Check | Mobile (360) | Tablet (768) | Desktop (1280-1440) |
|---|---|---|---|
| No horizontal page scroll | | | |
| No clipped or overlapping text | | | |
| Fixed bars never cover content or CTAs | | | |
| Tap targets >= 44 px | | | |
| Keyboard path through primary journey | | | |
| Visible focus on every control | | | |
| Automated accessibility scan (tool, version, result) | | | |
| Manual checks (zoom 200%, screen reader spot check, reduced motion) | | | |

Attach: browser versions, viewport list, screenshots or recordings, defect list with
status, and the axe or equivalent report. State explicitly which routes could not be
reached and why.
