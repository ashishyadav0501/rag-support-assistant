# Troubleshooting

## I can't log in

First, confirm you're using the correct email address — workspace invites are tied to a specific email. If you've forgotten your password, use the "Forgot Password" link on the login page; reset emails are sent within 2 minutes. If you use OAuth login (Google/Microsoft) and it fails, check that your organization's IT admin hasn't blocked third-party app access.

## My integration stopped working

Integrations can disconnect if the connected account's access token expires or is revoked. Go to Settings > Integrations, find the affected integration, and click "Reconnect." If the issue persists after reconnecting, check that the integration still has the required permissions on the third-party service (e.g., Slack workspace admin approval).

## Files won't upload

Check your plan's storage limit under Settings > Billing > Usage. Starter plans are capped at 5GB total; uploads will fail silently if the workspace is over its limit. Individual file size is capped at 250MB on all plans.

## Notifications aren't arriving

Check Account Settings > Notifications to confirm email and in-app notifications are enabled for the relevant event types. If using a work email with strict spam filtering, ask your IT team to allowlist notifications@nimbuscloud.example.

## Performance is slow

Large projects with 1,000+ tasks can experience slower board load times. We recommend archiving completed tasks older than 90 days (Project Settings > Archive Rules) to keep active views fast.
