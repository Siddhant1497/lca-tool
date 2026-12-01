# Hosting SustainHub and sharing with clients

## 1. Put the app online (free, permanent link)

The app is a static website: no server or database. Your clients' data never goes to the host; it stays in the browser where you enter it.

1. Merge pull request #1 into the default branch (`claude/lca-analysis-tool-CQfCB`).
2. In the repository go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
3. The workflow in `.github/workflows/deploy.yml` builds, tests and publishes the app. After about 2 minutes it is live at:

   **https://siddhant1497.github.io/lca-tool/**

Every later merge to the default branch redeploys automatically (Actions tab shows progress).

> The repository is public, so the app's *code* is public. That is fine: no client data is in the code. Do **not** commit client files or backups to the repository.

Alternatives that work the same way (drag-and-drop the `dist/` folder after `npm run build`): Netlify, Cloudflare Pages, Vercel, or any company web server.

## 2. Keep each client separate

Use the **client switcher** (top right). Each client has its own inventory, factors, activities, levers, strategy and certification projects. Switching never mixes data.

Data lives in the browser you use. To move to another computer, or to keep a safe copy: **Data Manager → Export & backup → Download backup** (per client), then **Restore** elsewhere.

## 3. Share only what a client needs

**Client sharing** page (sidebar):

1. Switch to the client.
2. Tick the sections they should see: KPIs, pathway, scope split, Scope 3 hotspots, intensity, levers/MACC, strategy, disclosure frameworks (choose GHG Protocol / GRI / BRSR / IFRS S2) and specific certification projects.
3. Add cover details (title, prepared by, note) and **Preview**.
4. **Download client dashboard** → one `.html` file.

What the file contains is limited to the ticked sections (data minimisation). Activity data, your emission-factor library and other clients are **never** included. The file is read-only, works offline and needs no login. The client double-clicks it to open it in any browser.

How to deliver it:

| Option | Link? | Who can open it |
|---|---|---|
| Email / WhatsApp attachment | No | Recipient |
| Google Drive / OneDrive / SharePoint, shared with the client's email | Yes | Only people you grant |
| Claude artifact (ask Claude to publish the file) | Yes | Private until you share it from the artifact page |
| Upload to a public website | Yes | **Anyone with the link**, so avoid for confidential figures |

Each file is a dated snapshot. When numbers change, generate a new one.

## 4. Live client portal (real-time tracking)

`portal/client-portal.html` is published as a private claude.ai page: **https://claude.ai/artifact/Hb25XVyroYcQDrnHLARkaW** (the first portal; ask Claude to publish one copy per client).

1. In SustainHub, switch to the client → **Client sharing** → tick sections (add **Documentation progress** for credit tracking) → **Download portal update (.json)**.
2. Open the client's portal and use **Import update from SustainHub**. Every open client view refreshes immediately.
3. Credits set to **Awaiting client** in Documentation become requests on the portal's **Documents we need from you** board (optional tick box). In Client sharing you can also tick an EDGE project: each claimed measure still missing evidence for the current stage becomes a request (ref `EDGE EEM01` and so on). Requests already on the board are not added twice.
4. Invite the client from the portal's **Share** menu: *Contributor* to answer requests (attach files up to 20 MB, mark as sent, add notes), *Viewer* for read-only.
5. Changes made by the other side since your last visit are marked **New**, counted in the header and in the browser tab title, and announced live while the page is open. **Mark as seen** clears them.
6. Overdue requests are flagged and listed first. **Copy reminder email** (only you see it) copies a ready-to-paste chaser listing overdue and open items.

Access rules (enforced by the platform): everyone invited can read; only you (and Editors) can change the dashboard data; Contributors can update requests and upload files against them; a client upload marks the request as sent. The portal holds the same minimised data as the client file, never activity data, emission factors or narrative text. Clients need a claude.ai sign-in.

## 5. When you'd need a server

Live, always-up-to-date client portals with client logins (each client signs in and sees only their own dashboard) need a backend with authentication, e.g. Supabase or Firebase with row-level access rules. The data model is already separated per client, so this is a natural next step.
