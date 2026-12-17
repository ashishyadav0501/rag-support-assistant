# Security and Access Control

## Authentication

Nimbus Cloud supports email/password login and OAuth login via Google and Microsoft. Enterprise customers can additionally configure SAML-based Single Sign-On (SSO) under Settings > Security > SSO.

## Two-Factor Authentication

All users can enable two-factor authentication (2FA) under Account Settings > Security. 2FA uses a time-based one-time password (TOTP) app such as Google Authenticator or Authy. Enterprise admins can enforce mandatory 2FA for all workspace members.

## Session Management

User sessions expire after 14 days of inactivity by default. Enterprise admins can configure a custom session timeout between 1 hour and 30 days under Settings > Security > Session Policy.

## Audit Logs

Enterprise workspaces have access to audit logs showing member logins, permission changes, and data exports for the past 12 months. Audit logs can be exported as CSV from Settings > Security > Audit Log.

## Data Encryption

All data is encrypted in transit using TLS 1.2 or higher, and at rest using AES-256 encryption. File attachments are stored in isolated per-workspace storage buckets.
