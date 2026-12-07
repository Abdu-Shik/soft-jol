# Soft Jol: Technical Documentation

## Stack

The backend is FastAPI with PostgreSQL. The website is Next.js and the mobile app is Flutter. Both clients talk to the same REST API. Typed API clients for both are generated from the FastAPI OpenAPI schema.

| Layer | Choice |
|---|---|
| Backend API | FastAPI, SQLAlchemy 2 (async), Alembic, Pydantic |
| Database | PostgreSQL with PostGIS |
| Cache and queues | Redis |
| Background jobs | Celery (or ARQ for a lighter setup) |
| Website | Next.js (React, TypeScript) |
| Mobile app | Flutter (Dart), iOS and Android |
| Supplier and admin dashboards | Next.js routes `/partner` and `/admin` (SQLAdmin as a quick start for admin) |
| File storage | Any S3-compatible object storage |
| Maps | MapLibre-based maps; offline map regions in the mobile app |
| Notifications | Telegram bot for suppliers; push (Firebase Cloud Messaging) and email for tourists |
| Monitoring and analytics | Sentry (all apps), PostHog |

```
Flutter app (iOS/Android)      Next.js website + /partner + /admin
            \                     /
              \---- REST / JSON ---/
                        |
               FastAPI backend ------ Telegram bot (suppliers)
              /       |        \
   PostgreSQL      Redis      Object storage (photos)
   + PostGIS    (cache/queue)
                        |
          Background workers (emails, push,
          payouts, reminders, image resizing)
```

## Repository layout

```
/backend         FastAPI app, Alembic migrations, workers
/web             Next.js (tourist site, /partner, /admin)
/mobile          Flutter app
/clients
   /ts           generated TypeScript API client
   /dart         generated Dart API client
/docs            API and product documentation
```

## Backend: FastAPI + PostgreSQL

Modular monolith. Each domain is a module with its own routers, models, schemas and services:

`users` · `suppliers` · `listings` · `availability` · `bookings` · `payments` · `reviews` · `messaging` · `notifications` · `admin`

- **ORM and migrations:** SQLAlchemy 2.0 (async) with Alembic.
- **PostGIS:** location queries (e.g. listings within 50 km of a point) and map views.
- **Search:** PostgreSQL full-text search for the MVP. Meilisearch or Typesense later.
- **Auth:** JWT access and refresh tokens; email or phone login; Google and Apple sign-in. iOS requires Sign in with Apple if other social logins are offered.
- **Roles:** `tourist`, `supplier`, `admin`.
- **Booking safety:** transactions and row locks so two people cannot book the last slot at once.
- **Money:** integers in minor units (tyiyn, cents) plus a currency field. Never floats.
- **Background jobs:** emails and Telegram messages, push notifications, booking reminders, payout release after trip completion, image resizing.

### Core entities

| Entity | Fields |
|---|---|
| User | Account, role, language, contact details |
| Supplier | Profile, verification status, payout details |
| Listing | Title, description, photos, location (PostGIS point), region, category, price rules |
| Availability | Dates, time slots and capacity per listing |
| Booking | Tourist, listing, slot, guests, status (`pending`, `confirmed`, `completed`, `cancelled`, `disputed`), total price |
| Payment / Payout | Provider charge records; supplier payouts after completion |
| Review | Rating and text tied to a completed booking |
| Message | Tourist–supplier chat per booking |

## Web: Next.js

- SSR for listing-page SEO.
- UI: Tailwind CSS with shadcn/ui.
- Data fetching: TanStack Query with the generated TypeScript client.
- i18n: next-intl; English and Russian.
- Areas: public tourist site, `/partner` (listings, calendars, bookings), `/admin` (verification, disputes, payouts).

## Mobile: Flutter

Tourist-only at launch.

| Concern | Package / approach |
|---|---|
| State management | Riverpod |
| Navigation | go_router (deep links to listings and bookings) |
| HTTP and API client | dio, Dart client generated from OpenAPI (openapi-generator, dart-dio) |
| Models | freezed + json_serializable (if not using generated models) |
| Local storage / offline | drift (SQLite) for saved bookings and listings; flutter_secure_storage for tokens |
| Maps | MapLibre-based plugin with offline region download |
| Push notifications | firebase_messaging |
| i18n | flutter_localizations + intl with ARB files (English, Russian) |
| Social login | google_sign_in, sign_in_with_apple |
| Images | cached_network_image |
| Errors and analytics | sentry_flutter, posthog_flutter |

Offline: booking details, supplier contacts, meeting points and downloaded map regions must work without a connection.

## API contract

FastAPI's OpenAPI schema is the single source of truth.

- TypeScript client for Next.js: orval or openapi-typescript, output to `clients/ts`.
- Dart client for Flutter: openapi-generator (dart-dio), output to `clients/dart`.
- CI regenerates both on API changes, so type mismatches fail the build.
- Translations: master strings in one place, exported to next-intl JSON and Flutter ARB.

## Payments

- `PaymentProvider` interface in the backend, so providers can be swapped or added.
- Funds held until trip completion, then released to suppliers by a scheduled job.
- Until a provider is chosen, admins confirm payments manually.

## Telegram bot

Sends suppliers new booking requests with Accept and Decline buttons that call the API, plus reminders and payout notices.

## Infrastructure requirements

- Containers for the FastAPI app, workers and the Next.js app.
- PostgreSQL with PostGIS, automated backups and point-in-time recovery.
- Redis for cache and job queues.
- S3-compatible storage for photos, behind a CDN.
- HTTPS everywhere; dev, staging and production environments.
- CI/CD: tests, client regeneration, deploy. Mobile builds through Flutter tooling or Codemagic.
- Sentry and uptime checks.
- Kyrgyz personal-data rules, including possible in-country storage.

## MVP build order

1. Auth, roles and supplier profiles
2. Listings with photos, location, pricing and availability calendar
3. Search with filters and a map
4. Booking flow; payment once a provider is chosen (manual confirmation before that)
5. Telegram notifications for suppliers
6. Reviews
7. Admin panel for verification, disputes and payouts
8. Flutter app on the same API, once the web booking flow is stable
