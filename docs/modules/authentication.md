# Authentication Module

## Business Purpose
Handle user identity, login, registration, password management, and session security.

## Screens
- Login
- Register
- Forgot Password
- Reset Password
- Verify OTP
- Email Verification
- Two Factor Authentication
- Accept Invite
- Session Expired
- Unauthorized
- 403
- 404

## Implementation Options

### Option 1: Keycloak (Enterprise)
Pros: Enterprise RBAC, OAuth, SSO, MFA, User Federation, Admin Console
Cons: Heavy if you only need email/password

### Option 2: Custom JWT (Recommended)
Implement authentication yourself using FastAPI with:
- JWT Access Token
- Refresh Token
- bcrypt password hashing

Much simpler for this project.

## Security
- JWT with access + refresh token pattern
- Password hashing with bcrypt
- Rate limiting on login/register
- OTP verification for sensitive actions
- Session management
