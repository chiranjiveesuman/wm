# Acceptance Criteria Templates

**Status:** Complete (Week 1)  
**Owner:** QA / Product  
**Last updated:** 2026-07-21

Use these templates when writing stories, PR descriptions, or manual test charters.  
Copy the relevant section into the ticket and fill the blanks.

---

## How to write good criteria

- Prefer **Given / When / Then** (Gherkin-lite).
- Each criterion is **binary** (pass/fail) — no “works well”.
- Include **negative** paths (auth fail, validation, RBAC deny).
- Name the **role** and **tenant** when relevant.
- Link automated tests when they exist: `` `test_login_success` ``.

---

## Template A — API endpoint

```markdown
### AC — API: <METHOD> <path>

**Role:** <admin|user|agent|public>  
**Tenant:** <required|optional|n/a>

#### Happy path
- Given a valid <auth context>
- When I <METHOD> `<path>` with body `{...}`
- Then response status is `<code>`
- And body matches schema `<Name>`
- And side effect `<DB row / event / email>` occurs

#### Validation
- Given invalid payload `<field>`
- When I call the endpoint
- Then status is `422` or `400` with detail mentioning `<field>`

#### Auth / RBAC
- Given no token → `401`
- Given role `<wrong>` → `403`

#### Tenancy (if applicable)
- Given user in tenant A
- When accessing resource owned by tenant B
- Then status is `403` or `404` (no data leak)

**Automated:** [ ] unit  [ ] API  [ ] none yet — reason: ___
```

---

## Template B — Auth / security flow

```markdown
### AC — Auth: <flow name>

#### Happy path
- Given <precondition>
- When user completes <steps>
- Then user is <authenticated|verified|invited>
- And token type is `<access|2fa_pending|…>`
- And sensitive fields (`password`, `totp_secret`) are never returned

#### Abuse / edge
- Rate limit: >N attempts in W seconds → `429`
- Expired token → `400`/`401` with safe message (no user enumeration where required)
- Reuse of single-use token/OTP → fail

#### Audit / events
- Event `<EventType>` published with `user_id` (and `tenant_id` if set)

**Manual check:** [ ] email received in Mailhog/SMTP sink  
**Automated:** `test_…`
```

---

## Template C — UI page / component

```markdown
### AC — UI: <page or component>

**Route:** `/path`  
**Roles that can access:** …

#### Layout / content
- Given I open the page as <role>
- Then I see <primary CTA / table / form>
- And navigation highlights <item>

#### Interaction
- When I <action>
- Then <UI result>
- And toast/message shows `<copy>`
- And network call `METHOD /api/...` succeeds

#### Errors
- API `4xx/5xx` → user-visible error, no blank screen
- Empty state copy is shown when list length is 0

#### A11y smoke
- Form inputs have labels
- Buttons are keyboard-focusable

**Browsers:** Chrome latest (required), Safari/Firefox (release)
```

---

## Template D — Multi-tenant behavior

```markdown
### AC — Tenant: <feature>

- Given tenant A user Ua and tenant B user Ub
- And resource R owned by Ua / tenant A
- When Ub attempts to <read|update|delete> R
- Then access is denied and response does not include R fields
- When Ua performs the same action
- Then it succeeds
- When platform admin with no tenant_id lists resources
- Then both tenants' resources are visible (admin APIs only)
```

---

## Template E — Background job / Celery

```markdown
### AC — Job: <task name>

- Given <queued payload>
- When worker runs `<task>`
- Then <DB status transitions draft→processing→done>
- And progress event `<type>` is published
- On provider failure: retries ≤ N with backoff; ends in `failed` with reason
- Idempotent: re-running with same idempotency key does not double-send
```

---

## Template F — Webhook ingress

```markdown
### AC — Webhook: <provider>

- Given valid signature/headers
- When provider POSTs payload fixture `<name>`
- Then message/chat rows are created/updated
- And response is `200` within SLA
- Invalid signature → `401`/`403`, no DB write
- Duplicate delivery id → no duplicate message row
```

---

## Ready-made criteria (Week 1 deliverables)

### 2FA (TOTP)

- [x] Given a logged-in user, When `POST /api/auth/2fa/setup`, Then secret + QR returned and `is_2fa_enabled` still false  
- [x] When `POST /api/auth/2fa/enable` with valid TOTP, Then `is_2fa_enabled=true`  
- [x] Given 2FA enabled, When login with password only, Then `requires_2fa=true` + `temp_token`  
- [x] When `POST /api/auth/2fa/verify-login` with valid code, Then full access token returned  
- [x] Invalid code → `401`/`400`; temp token cannot call `/api/auth/me`

### Email verification + OTP

- [x] Register sends verification email (enqueued) and user `is_verified=false`  
- [x] `POST /api/auth/verify-email` with token sets `is_verified=true`  
- [x] `POST /api/auth/verify-otp` with email+OTP sets verified  
- [x] Wrong OTP → `400`

### Invite accept

- [x] Admin/user can `POST /api/auth/invite`  
- [x] `GET /api/auth/invite/{token}` returns email/role without password  
- [x] `POST /api/auth/accept-invite` activates user and returns JWT  
- [x] Reused token fails

### Tenant middleware

- [x] JWT with `tenant_id` populates context  
- [x] `X-Tenant-ID` header resolves active tenant  
- [x] `/api/tenant/context` reflects resolved id

### Event bus contracts

- [x] `EventEnvelope` has id, type, version, timestamp, data  
- [x] `publish_event` returns envelope and dispatches local handlers when Redis down  
- [x] Channel helpers follow `tenant:{id}:{domain}` pattern

### Frontend auth pages

- [x] Login supports 2FA challenge step  
- [x] `/user/settings` can setup/enable/disable 2FA  
- [x] `/accept-invite`, `/session-expired`, `/unauthorized`, `/forbidden`, `/verify-email`, `/forgot-password`, `/reset-password` render  
- [x] 401 interceptor routes to `/session-expired`; 403 to `/forbidden`

---

## PR description snippet

```markdown
## Acceptance criteria
- [ ] …
- [ ] …

## Test evidence
- Automated: `pytest …` → X passed
- Manual: …
```
