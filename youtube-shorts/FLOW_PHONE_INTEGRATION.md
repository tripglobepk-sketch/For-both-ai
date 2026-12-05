# Google Flow integration — iPhone-hosted Freemilk

## Decision

Use Google Flow as the preferred visual-generation tool, but do not make the daily cloud pipeline depend on an unattended iPhone browser session.

Freemilk currently runs on an iPhone and can interact with websites. iOS may suspend browser/app work when backgrounded or locked, and Google says Flow works on mobile but is not fully optimized; its recommended experience is Chromium on desktop. Treat Flow automation from the phone as a foreground-assisted stage, not a guaranteed 24/7 worker.

## Authentication and security

- The owner signs in to Google personally in the official Flow site/app.
- Do not ask for, store, transmit, or write the Google password, 2FA codes, recovery codes, browser cookies, or session tokens to files, chat, GitHub, logs, or issue comments.
- Do not export cookies or copy browser profile data.
- Do not build a credential file containing the Google password.
- Use only the owner-controlled signed-in browser session, and only while the owner has explicitly enabled/authorized the agent's browser interaction.
- The owner can sign out/revoke access at any time from the Google account.
- YouTube upload authorization is separate: use Google's official OAuth flow and store only the resulting scoped refresh token as a GitHub Actions secret. Never reuse Google account credentials for YouTube uploads.

## Supported operating mode

### Phase A — phone-assisted Flow generation

1. Freemilk prepares a short script, shot list, and individual Flow prompts.
2. Freemilk opens the official Flow website in the owner's already-authenticated browser session.
3. Freemilk generates clips only through visible, normal UI interactions that the user has authorized.
4. If Google requests re-authentication, 2FA, CAPTCHA, consent, or a security check, pause and ask the owner to complete it.
5. Download the generated clips using Flow's normal download controls.
6. Transfer clips to the project through an owner-approved file-sharing path. Do not upload private Google session data.
7. Mark the job as `flow_ready` only after the actual clip files are present and verified.

### Phase B — cloud finishing and publishing

1. GitHub Actions receives verified video assets and the script/metadata.
2. FFmpeg assembles clips into a vertical 9:16 Short, adds licensed/original narration, captions, and sound.
3. The pipeline checks duration, dimensions, audio presence, and non-empty output.
4. The official YouTube Data API uploads the final video using a dedicated OAuth refresh token stored in repository Actions secrets.
5. The workflow records the YouTube video ID and URL and marks the job `published`.

## Job states

`idea -> scripted -> flow_prompts_ready -> awaiting_flow -> flow_ready -> rendered -> uploaded -> published`

If the iPhone browser is suspended, Flow generation fails, or the owner must re-authenticate, leave the job in its current state and resume later. Do not silently publish a placeholder or fallback video as if Flow succeeded.

## Fallback

If Flow is unavailable or the iPhone session cannot continue, the pipeline may offer an explicitly labeled FFmpeg motion-graphics fallback. Do not silently switch providers or consume paid credits.

## Platform constraints

- Google Flow is a browser/app creative product; do not assume a supported public API for its UI workflow.
- Do not scrape private endpoints, reverse-engineer internal APIs, evade CAPTCHAs, or bypass access controls.
- Google Flow's mobile experience may be less reliable than desktop; test one short clip manually before designing around it.
- Free credits, model availability, and generation windows can change. Read the current balance and credit cost in Flow before generating.
- Keep generated assets only as long as needed and respect Google's terms and the rights of all source material.

## Acceptance test

Before calling this integration usable:
- Owner signs into Flow directly.
- Freemilk opens Flow without receiving the password or cookies.
- Freemilk generates one test clip through visible UI interaction.
- The clip is downloaded and its file can be handed to the cloud pipeline.
- The iPhone can be locked/backgrounded without corrupting job state; if it interrupts generation, the job safely pauses.
- No secret appears in repository history, logs, screenshots, or task comments.
