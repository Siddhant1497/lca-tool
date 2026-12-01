# Cloud sync

SustainHub saves everything in your browser. Cloud sync also keeps a copy in **your own Supabase project**, so your work follows you to any computer or phone and survives a cleared browser. SustainHub has no server of its own, and nobody else's account can see your rows.

## One-time setup (about 5 minutes)

1. Create a free account at supabase.com and click **New project**. Pick the **South Asia (Mumbai)** region to keep client data in India.
2. In **SQL Editor → New query**, paste the setup SQL from SustainHub (**Data Manager → Cloud sync → Copy setup SQL**) and click **Run**. It creates one table, `sustainhub_kv`, with row-level security so each signed-in user reads and writes only their own rows.
3. In **Project Settings → API** (or **Connect**), copy the **Project URL** and the **anon / publishable key** into SustainHub and click **Connect project**. That key is meant to be public in web apps. Never paste the `service_role` or secret key.
4. Optional: turn off **Authentication → Providers → Email → Confirm email** to sign in without a confirmation email.
5. Click **Create an account** in SustainHub. On every other device, connect the same project and **Sign in** with the same email and password.

## What syncs

| Synced | Stays on the device |
|---|---|
| Client list and every client workspace (GHG, certifications, documentation, cost–benefit, EDGE) | Theme, sidebar, the page you are on |
| Building LCA project | Sign-in session and sync bookkeeping |
| Report branding, client-sharing settings | |

## How it behaves

- Syncs when SustainHub opens, when you return to the tab, every 90 seconds, and about 15 seconds after a change. Offline work uploads when you reconnect.
- When another device's changes arrive, the page reloads to show them, and a message says so.
- If two devices change the same record between syncs, the cloud copy is kept. This device's copy is saved as a backup, and **Restore my version** brings it back.
- Deleting a client on one device deletes it on the others.
- **Optional end-to-end encryption:** set a passphrase (10+ characters) and every record is encrypted with AES-256-GCM in the browser before upload. Use the same passphrase on each device. If you lose it, the cloud copy can't be recovered, but the data in your browsers is unaffected.

## Checks

- `src/utils/__tests__/cloud.test.ts` covers sync both ways, deletions, conflicts, first sign-in, user isolation, encryption and error messages against an in-memory Supabase.
- `scripts/cloud-e2e.mjs` drives two browsers ("laptop" and "phone") through account creation, sign-in, automatic reload and a round-trip edit against a stand-in Supabase. It runs in CI.
