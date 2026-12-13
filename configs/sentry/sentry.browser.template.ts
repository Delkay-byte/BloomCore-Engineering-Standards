/**
 * BloomCore — Sentry browser template (Tier 1 optional, Tier 2 required).
 *
 * Vite (static or SPA): copy next to your entrypoint and call initSentry().
 * Next.js: use @sentry/nextjs and send the same options object in its
 * instrumentation files; the options below are framework-agnostic.
 *
 * Install:  npm i @sentry/react      (Vite/Vite-based static builds)
 *           npm i @sentry/nextjs     (Next.js)
 *
 * Environment: VITE_SENTRY_DSN (Vite) or NEXT_PUBLIC_SENTRY_DSN (Next.js).
 * A DSN is a public write key, not a secret, but keep it in environment
 * configuration so enable/disable and per-environment routing stay possible.
 */
import * as Sentry from '@sentry/react'

/** Resolve the DSN for the current bundler without hard-coding it. */
function dsnFromEnv() {
  // Vite / any VITE_* build:
  const viteDsn = typeof import.meta !== 'undefined' ? import.meta.env?.VITE_SENTRY_DSN : undefined
  // Next.js public env:
  const nextDsn = typeof process !== 'undefined' ? process.env?.NEXT_PUBLIC_SENTRY_DSN : undefined
  return viteDsn || nextDsn || ''
}

/**
 * @param {object} [overrides] Per-product overrides (e.g. tracesSampleRate).
 * @returns {boolean} whether Sentry was initialised
 */
export function initSentry(overrides = {}) {
  const dsn = dsnFromEnv()
  // No DSN: the site still works, monitoring is simply off.
  if (!dsn) return false

  Sentry.init({
    dsn,
    environment: import.meta.env?.MODE || 'production',
    // Release tag: app@<semver>+<git-sha>, injected by CI so every event is
    // attributable to a deploy.
    release: (import.meta.env?.VITE_APP_RELEASE || process.env?.NEXT_PUBLIC_APP_RELEASE) || undefined,
    // Never send user PII (emails, phone numbers, IPs, cookies, auth headers).
    sendDefaultPii: false,
    // Keep sample rates low by default; a storefront does not need 100%.
    tracesSampleRate: Number(import.meta.env?.VITE_SENTRY_TRACES_SAMPLE_RATE || 0.1),
    // Drop anything that looks like a credential before it leaves the browser.
    beforeSend(event) {
      if (event.request?.headers) {
        delete event.request.headers.Authorization
        delete event.request.headers.authorization
        delete event.request.headers.Cookie
        delete event.request.headers.cookie
      }
      return event
    },
    ...overrides,
  })
  return true
}
