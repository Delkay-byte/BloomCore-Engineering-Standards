/**
 * BloomCore — Sentry Node/backend template (Tier 2 only).
 *
 * Install:  npm i @sentry/node
 *
 * Required properties (see Tier 2 §2):
 *   - sendDefaultPii: false  (never ship user PII)
 *   - release tag            app@<semver>+<git-sha>, from CI
 *   - scrubbingBeforeSend    drop tokens, cookies, auth headers, emails, phones
 *
 * Environment: SENTRY_DSN (server-side secret, never in a committed file),
 *              SENTRY_RELEASE, NODE_ENV.
 */
import * as Sentry from '@sentry/node'

const SECRET_HEADERS = ['authorization', 'cookie', 'set-cookie', 'x-api-key', 'x-csrf-token']

/** Recursively replace emails, phone numbers and long tokens. */
const REDACTIONS = [
  [/[\w.+-]+@[\w-]+\.[\w.-]+/g, '[email]'],
  [/(\+?\d[\d\s().-]{7,}\d)/g, '[phone]'],
  [/\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}\b/gi, '$1 [redacted]'],
  [/\b[A-Za-z0-9_-]{32,}\b/g, '[token]'],
]

function scrub(value) {
  if (typeof value === 'string') {
    return REDACTIONS.reduce((acc, [pattern, replacement]) => acc.replace(pattern, replacement), value)
  }
  if (Array.isArray(value)) return value.map(scrub)
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, scrub(v)]))
  }
  return value
}

/**
 * @param {object} [overrides]
 * @returns {boolean} whether Sentry was initialised
 */
export function initSentryServer(overrides = {}) {
  const dsn = process.env.SENTRY_DSN
  if (!dsn) return false

  Sentry.init({
    dsn,
    environment: process.env.NODE_ENV || 'production',
    release: process.env.SENTRY_RELEASE,
    sendDefaultPii: false,
    tracesSampleRate: Number(process.env.SENTRY_TRACES_SAMPLE_RATE || 0.1),
    beforeSend(event) {
      if (event.request) {
        if (event.request.headers) {
          for (const header of SECRET_HEADERS) delete event.request.headers[header]
        }
        if (event.request.data) event.request.data = scrub(event.request.data)
        if (event.request.query_string) event.request.query_string = scrub(String(event.request.query_string))
      }
      if (event.message) event.message = scrub(event.message)
      if (event.exception?.values) event.exception.values = scrub(event.exception.values)
      if (event.breadcrumbs) event.breadcrumbs = scrub(event.breadcrumbs)
      return event
    },
    ...overrides,
  })
  return true
}
