# Put the academy into the live BlockFrame Studio site

The live site (huss-creator-hub-aiden, ChatGPT Sites) is a server app with its own sign-in, `/member`, `/api/status`, `/api/checkout` and `/api/portal`. Its source was not on the PC, so this folder is a tested add-on, not a changed copy of the live backend.

## Copy in
| From here | To the site project |
|---|---|
| `lib/academy.mjs` | server code, unchanged |
| `private/content/`, `private/downloads/` | a **server-only** place: private bucket, or files bundled with the server. Never `public/` |
| `public/academy.html`, `.css`, `.js` | public assets. They hold no paid text |

Do **not** copy `dev-server.mjs` or `lib/memory-store.mjs`. They contain test users.

## Connect three things
1. **`session(request)`**: use the check that `/api/status` already uses. Return `{ userId, email, tiers }`, or `null` when signed out. `tiers` must come from the payment records that the Stripe webhook writes, never from the browser. Expired, refunded or cancelled access must drop out of `tiers`.
2. **`store`**: `get`, `put`, `delete`, `list(prefix)` on the site's existing database. One table is enough: `key` (primary), `value` (JSON), `updated_at`.
3. **`content(name)` / `files(name)`**: read from the private place.

```js
// app/api/academy/[...path]/route.js
import { createAcademy } from '@/lib/academy.mjs';
const handle = createAcademy({ session, store, content, files, admins: (process.env.ACADEMY_ADMINS || '').split(',').filter(Boolean), unlocks: ['pack'], origin: 'https://<the live address>' });
export { handle as GET, handle as PUT, handle as DELETE };
```

## Owner decisions
- **`unlocks`**: which paid tier opens the pack. Set to a separate `pack` tier. Pro ($2.99 a month) and Plus do **not** open it, because anyone could download everything for one month's price. Change only with the owner's yes.
- A price and Stripe product for `pack`. None was created.

## Before it goes live
1. Back up: save the current version of the site project first.
2. Run `node --test test/*.test.mjs`, then repeat the same checks on a private preview with real test accounts: signed out, free, paid, second paid, cancelled.
3. In Stripe **test mode**: buy, see access open, cancel, see access close, refund, see access close, send the same webhook twice.
4. Make every number and promise on the live pages match. The Plans page now says both "Test checkout" and "Checkout is not connected yet".
5. Add a link to `/academy` from `/member`.
6. Owner says yes. Then deploy.

## Prompt for the site's own editor (ChatGPT Sites or Codex)
> Add the attached BlockFrame academy to this project. Read INTEGRATION.md first and follow it. Work on a new version, do not publish. Keep every existing page, the ChatGPT sign-in, prices, Stripe code and user records exactly as they are. Reuse the project's own session and paid-status functions in `session()`. Put `private/` where the browser can never reach it. Do not copy dev-server.mjs or memory-store.mjs. Run the tests, then show me: files changed, how `tiers` is read, where private files live, and the result for signed-out, free, paid, second paid and cancelled test users. Stop there and wait for my yes.
