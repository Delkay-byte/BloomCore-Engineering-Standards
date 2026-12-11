# Frontend UI/UX quality standard — BC-SEC-STD-001 §17

**Document ID:** BC-SEC-STD-FE-001
**Part of:** BloomCore Secure Engineering & Real-World Quality Standard v1.1
**Owner:** BloomCore Technologies
**Applies to:** Every BloomCore-owned or commissioned user interface — web app,
marketing site, dashboard, customer portal, mobile web/PWA, desktop app, admin
console and internal tool
**Status:** Normative. Exceptions follow standard §15.
**Companion skills:** `skills/creative-frontend-craft/`, `ui-ux-pro-max` (where installed)

---

## 1. Why this is a standard and not a preference

We are not only building technically correct systems. We are building products
that a Ghanaian salon owner, a barber, a tailor, a clinic receptionist and their
customers must be able to use confidently, on an inexpensive Android phone, on a
mobile connection, with no technical training and no patience for decoration that
gets in the way.

Two failure modes are equally unacceptable:

1. **Technically broken** — a control that does nothing, a form that loses input, a
   layout that overlaps on a phone.
2. **Generic** — an interface that looks like every other AI-generated landing
   page, communicates nothing about the product, and therefore earns no trust.

Visual quality and usability are **engineering acceptance criteria**. They are
reviewed, tested and either pass or fail. A successful `npm run build` is not
frontend acceptance.

## 2. Scope and proportionality

This standard is mandatory for user-facing interfaces. It is applied in proportion
to exposure:

| Interface | Requirement floor |
|---|---|
| Public marketing site, signup, booking flow | All sections. Mobile-first, accessibility, no generic layouts. |
| Customer-facing transactional UI (pay, cancel, reschedule) | All sections, plus the interaction and state requirements in §5 and §9. |
| Authenticated product UI (dashboard, records, settings) | All sections. Mobile and desktop both first-class. |
| Internal tool used only by trained staff | All sections except marketing copy quality; accessibility and mobile rules still apply if used on phones. |
| Throwaway prototype never shown to a customer | Token discipline (§3) and no-dead-controls (§6) still apply. Rest may be recorded as deferred. |

Deferring a section requires a recorded exception with owner, reason, expiry and
reassessment trigger (standard §15). "We ran out of time" is not a reason.

## 3. Visual design quality

### 3.1 Establish the design system before building screens

Before substantial frontend implementation, the product must have a documented,
committed design system. Minimum contents:

- **Colour tokens** — surfaces (page, raised, sunken, overlay), ink/text levels
  (primary, secondary, muted, inverse), brand primary and accent, and semantic
  status colours (success, warning, danger, info) with a *tinted* variant for
  backgrounds and a *strong* variant for text on tints.
- **Typography** — one display/editorial face and one body/UI face at most in
  practice (a monospace face is allowed for numbers, codes and tables). A defined
  type scale, line-height and weight set. Numerals used for money must be
  tabular.
- **Spacing scale** — a single geometric-ish scale (for example 4/8/12/16/24/32/48/64).
  No arbitrary `13px`, `17px`, `22px` one-offs.
- **Radii and borders** — a small named set (for example sm/md/lg/xl/full), applied
  consistently by component role.
- **Elevation** — a small named shadow set with a documented meaning per level.
  Shadows are for layering, not decoration; do not mix five ad-hoc shadows.
- **Components** — buttons (every variant and state), inputs, selects, textareas,
  checkboxes/radios/switches, tables, cards/panels, tabs, badges, dialogs/sheets,
  toasts, tooltips, pagination, navigation (top, sidebar, bottom), skeletons,
  empty states and error states.

Tokens live in one place (for example a Tailwind v4 `@theme` block or a CSS
variables file) and components consume tokens, not raw hex values. A component
that hard-codes `#7c3aed` or `rgba(0,0,0,0.08)` is a defect to fix, not a pattern
to copy.

### 3.2 Do not settle for generic AI-generated layouts

The following patterns are named because they are the default output of a model
asked to "build a modern landing page". They are not banned outright; they are
**banned as unconsidered defaults**. Each one requires a deliberate, product-specific
reason to exist.

| Anti-pattern | Why it fails | Required instead |
|---|---|---|
| Hero + exactly three feature cards | Communicates nothing specific; every competitor has one | Structure derived from the actual product: the real job the customer does, the real proof they need |
| Endless card grids with identical weight | No hierarchy; the eye has nowhere to land | A dominant element per screen, then grouped secondary content |
| Cards inside cards inside cards | Visual noise, wasted space, weaker grouping | One surface level; use spacing, not stacked borders |
| Generic purple/cyan/violet gradient glows | Instantly recognisable as template output; undermines identity | Brand-grounded palette with a documented rationale |
| Arbitrary icon sprinkles | Decoration implying meaning that is not there | Icons only where they aid recognition, from one icon set, consistent size/stroke |
| Repetitive feature sections ("Feature One/Two/Three") | Reads as filler | Concrete capability statements with real outcomes |
| Placeholder marketing copy ("Empower your business", "Seamless, powerful, next-generation") | Erodes trust; says nothing | Specific, ground-truth copy: what happens, for whom, at what price |
| Unmotivated bounce/pulse/parallax on everything | Distracting; signals low craft | Motion with a purpose and a reduced-motion fallback (§8) |
| Inconsistent radii and shadows across pages | Looks assembled from templates | Tokens applied by component role |
| Dashed "coming soon" boxes and empty panels in production | Product appears unfinished | Real empty states that explain the next action, or removal |
| Every page a different visual language | Product appears incoherent | One system, varied composition |

Composition must be intentional. Each screen should answer: what is the one thing
the user came here to do, what is the dominant element, what is secondary, and
what can be deferred.

### 3.3 Intentional visual character

- Interfaces must have a visual character appropriate to the product, its audience
  and its brand. Neutral-but-clean is acceptable for dense operational screens;
  generic is not.
- **Bento-grid compositions** and **Claymorphism** (soft, pillowy surfaces with a
  light inner highlight and a soft outer shadow) are permitted and encouraged
  where they genuinely improve grouping, scannability or warmth — typically
  dashboards, summary panels and onboarding. They are **not mandatory decoration**
  and must not be applied to dense data tables, forms or anywhere they would hurt
  legibility or density.
- Prefer tactile, restrained detailing — a considered border, a subtle inner
  highlight, a confident type scale — over gratuitous gradients and glassmorphism.
- **Preserve an established product identity when redesigning an existing
  product.** A redesign is not a licence to replace the brand. Identify what is
  worth keeping (logo, palette family, tone, signature interaction) and state it
  before changing anything.

### 3.4 Component reuse

- Build shared components for repeated patterns. Two screens implementing their own
  button is two defects.
- A shared component must have documented variants and states, not boolean
  explosion.
- Do not introduce a second design system, a second icon library or a second
  component library into an existing product without a recorded decision.

## 4. UX and usability

- Interfaces must communicate clearly, in **plain language appropriate to the
  user**, not to the engineer. Avoid internal vocabulary in the product surface
  (see §5.4).
- Every important action must have a **clear purpose and a visible outcome**. The
  user must be able to tell what happened after they acted.
- **All buttons, links, dropdowns, forms, dialogs and navigation elements must
  perform their advertised action.** See §6.
- **Forms must have stable focus behaviour.** Typing into a field must not move the
  cursor, drop focus, reorder the field, or remount the input. This is a common
  React defect caused by defining a component inside another component's render,
  keying a subtree by changing values, or re-creating an element type each render.
  It is a High-severity usability defect, not a nitpick.
- **Validation messages must not cause layout shift that moves the field the user is
  typing in.** Reserve space, or place messages so the active field does not move.
- **Errors must explain what happened and provide an appropriate recovery action.**
  "Something went wrong" alone fails this standard. State the cause in user terms,
  preserve entered data, and offer one clear next step.
- **Success and failure feedback must be consistent across the product** — one toast
  system, one inline-error pattern, one confirmation pattern.
- **Preserve form state when safe**, including after a failed submit, a navigation
  away and back, and a connectivity drop.
- **Prevent accidental duplicate submissions.** Disable or guard the submit while
  in flight; do not rely on the user noticing.
- **Design explicit empty, loading, success, error and offline states.** An empty
  state explains why it is empty and what to do next; it is not a blank panel.
- **Use skeleton loaders for structured data loading.** A skeleton mirrors the
  content that will replace it (metric tiles, table rows, list rows, form fields)
  and reserves the same dimensions so nothing shifts. An indefinite spinner is only
  acceptable for short, unstructured waits or a button-level pending state.
- **Do not leave decorative or non-functional controls in production.** If it looks
  interactive it must work, or it must not look interactive.

## 5. Information hierarchy and content

### 5.1 Hierarchy

Every page must have an intentional hierarchy: one clear title, one primary action,
and a scannable body. A screen where five things compete equally has no hierarchy.

### 5.2 Density

Match density to the job. Operational screens (queues, calendars, booking lists)
favour density and scanability. Marketing and onboarding screens favour whitespace
and focus. Neither is a universal rule.

### 5.3 Numbers, money and dates

- Money is displayed in the product's authoritative currency and minor-unit
  convention, formatted consistently, with tabular numerals so columns align.
- Dates and times are unambiguous; the product states its timezone rather than
  relying on the reader's assumption.
- Large numbers are grouped and labelled; a bare `12800` in a dashboard is a defect.

### 5.4 Plain language

- Write for the business owner, not the engineer. Prefer "Today's bookings" over
  "Queue projection", "Message credits left" over "SMS quota consumption".
- Do not surface implementation vocabulary in the UI: tenant, idempotency,
  webhook, payload, outbox, mutex, DTO, JSON, 500, null, undefined, token (as a
  business concept), enum values, database column names.
- Where a domain term is unavoidable (deposit, balance, reschedule), define it once
  in the interface at the point it matters.
- Empty and error copy must be specific to the screen. "No data" is not copy.

## 6. Functional interaction requirements

Every visible control must work. Test at minimum:

- Buttons, including destructive ones (with confirmation and a safe default).
- Links and navigation, including breadcrumbs and back paths.
- Menus, dropdowns, popovers and their keyboard behaviour and positioning.
- Forms: submit, validation, error recovery, state preservation, duplicate-submit guard.
- Search and filters, including clearing and zero-result states.
- Date and time pickers.
- Dialogs and sheets: open, close, focus trap, Escape, scroll lock, restore focus.
- Tabs, accordions and disclosure controls.
- Pagination, infinite scroll and "load more".
- Mobile navigation, including the active state.
- Toast actions (dismiss, retry, undo where offered).
- Copy, download, share, print and export features.
- Offline and reconnection behaviour.

**Placeholder buttons, dead links, `href="#"`, `onClick={() => {}}` and widgets
wired to nothing are release blockers on any screen a customer or business owner
can reach.**

### 6.1 Toast and notification consistency

Use the application's established notification system for all outcomes:

- Clear success feedback that names what succeeded.
- Clear failure feedback that names what failed and what to do.
- Retry or recovery guidance where a retry is safe.
- Never announce an irreversible or financial success before the server confirms it.
- Never show a raw provider or framework error.

### 6.2 Safe actions and confirmations

- Reversible actions may apply immediately and revert with an explanation.
- Irreversible and financial actions show a pending state immediately and claim
  success only after backend confirmation.
- Destructive actions require confirmation that names the object being destroyed.
- Retries must be idempotent; duplicate submits must be blocked client-side and
  rejected server-side.

## 7. Mobile-first quality

Mobile is a first-class experience, not a compressed desktop layout.

- Design and test the phone layout as its own composition, not a shrunken grid.
- **Navigation and primary actions must be comfortable on touch screens.** Tap
  targets at least 44×44 px (48 px preferred), with adequate spacing between
  adjacent targets.
- Use readable body type (no smaller than ~16 px for form inputs to prevent
  unwanted zoom) and respect the platform's text scaling.
- Respect **safe-area insets** (`env(safe-area-inset-bottom)`) on devices with
  gesture bars or notches.
- **Fixed navigation must not cover content, footers or calls to action.** Reserve
  the space with padding or an offset, and verify at the bottom of the longest page.
- Consider a **bottom navigation bar** where it genuinely improves reachability on
  a content-rich or app-like product; add safe-area padding, clear icons, short
  labels and an unmistakable active state.
- Dense data (tables, calendars, wide forms) must have a mobile representation:
  stacked rows, cards, a horizontal-scroll container with a visible affordance, or
  a dedicated compact view. Unhandled horizontal page scroll is a defect.
- Test on a narrow width (around 320–360 px), a common phone width, a tablet width
  and a desktop width.

## 8. Motion and interaction

- Motion must support **feedback, orientation or storytelling** — a state change, a
  spatial relationship, a progress signal. Motion that exists to look busy is a
  defect.
- Prefer **GPU-composited** properties (`transform`, `opacity`). Do not animate
  layout-thrashing properties (`width`, `height`, `top`, `left`, `margin`) in
  scroll, hover or list-render loops when `transform` achieves the same effect.
- Keep ordinary transitions restrained and responsive — typically under ~200 ms for
  feedback, under ~600 ms for an entrance reveal. Use tuned easing or spring
  physics, not defaults that feel sluggish or bouncy.
- Reserve dramatic motion for focal moments (a hero reveal, a completed-flow
  transition). Secondary UI stays calm.
- **Honour `prefers-reduced-motion`** with an instant-state or non-scrolling
  fallback for every animation, including scroll-linked choreography.
- Never let motion block input, delay a critical action, or reduce contrast.

## 9. Loading, empty, error, offline and skeleton states

| State | Requirement |
|---|---|
| Loading (structured) | Skeleton mirroring the final layout, same dimensions, `aria-busy`, removed on arrival |
| Loading (action) | Button-level pending state; the control is disabled; no page skeleton |
| Loading (long operation) | Determinate progress where possible, plus a way to leave and come back |
| Empty (first use) | Explains what this area is for and offers the primary action |
| Empty (filtered) | States that filters produced no results and offers to clear them |
| Error (recoverable) | What happened, data preserved, one clear recovery action, retry where safe |
| Error (blocking) | Designed in-product state, not a framework error page |
| Offline | Clear notice, queued or disabled writes, automatic reconciliation on reconnect |
| Partial/degraded | Says which part is unavailable and what still works |

A spinner where a skeleton belongs is a Medium defect. An empty panel with no
explanation is a Medium defect. A raw stack trace or framework error page is High.

## 10. Accessibility

Target **WCAG 2.2 AA** where applicable. Document justified limitations rather than
claiming conformance.

- **Contrast**: body text at least 4.5:1, large text at least 3:1, and non-text UI
  boundaries and states at least 3:1 against their surroundings. Verify against the
  actual token values, including text over images and gradients.
- **Keyboard**: every interactive element reachable and operable by keyboard, in a
  logical order, with no traps except intentional dialog focus traps that release
  on close.
- **Visible focus**: a clearly visible focus indicator on every focusable element.
  Removing the outline without a replacement is a defect.
- **Labels and accessible names**: every input has a programmatic label; every
  icon-only button has an accessible name; images have appropriate alternative text
  (or empty alt when decorative).
- **Do not rely on colour alone** to communicate state. Pair colour with text, icon
  or shape.
- **Semantics**: use real buttons, links, headings, lists, tables and form elements.
  A `div` with an `onClick` is not a button.
- **Live regions** for asynchronous success and error messages, so assistive
  technology announces them.
- **Reduced motion** respected (§8).
- **Text scaling**: layout survives 200% zoom and increased system text size.
- Evaluate with automated checks (for example axe-core) **and** a manual keyboard
  and screen-reader pass. An automated pass alone is not accessibility evidence.
- Accessibility defects on a primary journey are High severity.

## 11. Performance as user experience

- Avoid layout shift: set explicit dimensions or aspect ratios on media, embeds and
  skeleton placeholders (CLS).
- Do not ship megabytes of client JavaScript for a static section; prefer server
  rendering or static rendering where the framework supports it.
- Lazy-load below-the-fold media and heavy widgets; do not lazy-load the primary
  call to action.
- Constrain font loading (subset, `font-display`, limited weights).
- Bound list rendering (pagination or virtualisation) rather than rendering
  thousands of rows.
- Respect the product's connection reality: assume mid-range hardware and mobile
  data, not a developer laptop.

## 12. Mandatory frontend QA gate

Every substantial frontend phase must end with all of the following, recorded:

1. **Desktop browser QA** at a wide viewport.
2. **Tablet browser QA** at an intermediate viewport.
3. **Mobile browser QA** at a narrow viewport, including the longest page bottom.
4. **Functional interaction testing**: every control in §6 exercised, not merely
   rendered.
5. **Accessibility checks**: automated plus manual keyboard pass at minimum.
6. **Visual inspection** for clipping, overlap, misalignment, horizontal scroll,
   dropdown/modal overflow, table overflow, fixed-bar overlap and broken responsive
   layout.
7. **Correction of all discovered defects before the next implementation phase.**

Rules for the gate:

- **A successful build alone does not constitute frontend acceptance.**
- Screenshots alone are not sufficient; interact with the running application.
- If a route or role could not be accessed, say so explicitly. Do not report it as
  verified.
- Do not proceed to the next phase with a known critical UI defect open.
- Record the evidence: viewport sizes, browsers, routes visited, defects found, and
  what was fixed.

## 13. Honest reporting

In every frontend report, separate:

- What was **verified** (route, viewport, interaction, evidence).
- What was **changed** (files, components, tokens).
- What was **found but not fixed** (defect, severity, why).
- What was **not accessible** (route, role, reason) and therefore unverified.
- What remains **owner action** (credentials, production settings, manual
  configuration).

Do not claim a UI is "fully corrected" when some routes or roles were not reached.

## 14. Definition of done for user-facing work

A frontend feature or redesign is done only when:

- It consumes the product's design tokens and shared components (§3).
- It has an intentional hierarchy and no unconsidered §3.2 anti-pattern.
- Every visible control works and is keyboard operable (§6, §10).
- Loading, empty, error, success and offline states exist (§9).
- It is usable and layout-correct at mobile, tablet and desktop widths (§7, §12).
- Accessibility checks pass on the primary journey (§10).
- Motion is purposeful and reduced-motion safe (§8).
- Copy is plain, specific and free of implementation vocabulary (§5.4).
- The §12 QA gate is recorded and its defects are fixed.
- An authorised reviewer has seen the evidence.
