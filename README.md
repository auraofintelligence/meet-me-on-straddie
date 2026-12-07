# A Fair Go in the Age of Superintelligence

A university invitation from Luke Nathan Hayes, with the Meet Me on Straddie tourism and events thread of his Strange but True sole trader business on Minjerribah / North Stradbroke Island.

The website contains the complete 59-chapter invitation, introduction and prologue, 12 expanded topic guides, 18 possible experience formats, group gatherings, holiday-rental coordination and an enquiry planner. The clubs and community page connects suitable options with the proposed Sandy Sports Club, its developing internal Film Club and Point Lookout Fishing Club, where Luke is Secretary. Club involvement requires the relevant club's agreement. Original manuscript links are retained. Proposed organisations, facilities and partnerships must remain identified as proposals.

## Website addresses

| Address | Role |
| --- | --- |
| https://strangebuttrue.xyz/ | Existing Strange but True business website, separate repository |
| https://meetmeonstraddie.strangebuttrue.xyz/ | This university invitation and Meet Me on Straddie website |
| https://meet-me-on-straddie.auraofintelligence.workers.dev/ | Working Cloudflare address for this website |
| https://github.com/auraofintelligence/strange-but-true | Existing business website source |
| https://github.com/auraofintelligence/meet-me-on-straddie | Standalone source repository |

The Cloudflare zone and Worker custom domains have been created. Luke saved `colin.ns.cloudflare.com` and `shaz.ns.cloudflare.com` at GoDaddy on 5 December 2026. The apex, www and invitation custom domains have active TLS certificates, verified on 6 December 2026. The previous GoDaddy DNS record list has not been compared with Cloudflare. Recheck live state before making changes and preserve existing DNS records.

## Build and edit

Run `python build.py` from this directory. Python's standard library is sufficient. The generated website is in `public/`.

- `build.py` generates the shared layout and all HTML pages.
- `chapters.json` contains the reading sections, with source hyperlink markup.
- `manuscript.json` retains the complete extracted manuscript and its structure.
- `content.json` contains the expanded topic and experience material.
- `clubs-content.json` records the club connections and suggested programme options.
- `public/styles.css`, `public/family.css` and `public/app.js` are maintained directly. The generator preserves them. `family.css` aligns the typography, buttons, header and spacing with Strange but True.
- `public/assets/` contains production artwork, approved photographs and the original brand assets.
- `worker.js` is the minimal assets-binding Worker.

Changes to generated HTML should be made in the generator or content source first, then rebuilt. The default build does not download assets or require API keys.

## Personal imagery

Luke supplied the portrait, travel, creative and beach photographs used here. The main gathering illustration was revised using his supplied photographs as identity references. See `AGENTS.md` before changing any host imagery. Preserve the complete logo and the natural proportions of photographs and sprite atlas cells.

## Enquiries

The visitor form submits a single enquiry directly to the existing Strange but True Apps Script service. It records a request and does not charge or confirm a booking. Visit questions and booking requests use the existing `Meet Me on Straddie` category. Submission uses the established `form_type`, `name`, `reply_to`, `topic` and `message` fields.

All business-site links and the enquiry handoff use `https://strangebuttrue.xyz/`. Links to separate Aura of Intelligence projects retain their own addresses.

## Source import and deployment coordination

Imported from Luke's supplied `meet-me-on-straddie-source.zip` into `G:\GithubLocal-PC\meet-me-on-straddie` on 5 December 2026. Archive SHA-256: `ebc5b5816a5dbca3abd68e815717ae661f90ae1e821a7a04df768c5e79800d90`. Source content and supplied assets are preserved. The generator explicitly reads and writes UTF-8 so it works on Windows.

Coordinate with Luke before future deployments or enabling automatic deployment while ChatGPT updates live imagery. Luke authorised deployment on 5 December and requested the revised manuscript, card imagery, header and domain links on 6 December.

## Cloudflare deployment

Account: `8ec4bbe64bddc4086162119149e37ef8`. Worker: `meet-me-on-straddie`. Zone: `2b87ad79f8d1d4c3ca7672fedc57c9c4`.

The live deployment uses Workers Static Assets, an `ASSETS` binding and `html_handling: auto-trailing-slash`. This serves the root homepage and the flat chapter pages correctly. Use the authenticated Cloudflare connection or an already authorised local session. No credentials or upload tokens belong in this repository.

`tools/deploy-static-assets.py` can prepare a complete asset manifest and upload the buckets requested by a Cloudflare assets-upload session. It requires only Python's standard library. Keep the returned session and completion JWT files outside the repository, and attach the completion JWT when deploying the Worker. Follow the official direct-upload guide: https://developers.cloudflare.com/workers/static-assets/direct-upload/.

## Validation reported in the supplied package

All 52 chapter bodies and their embedded source links were checked against the extracted document. Local paths, fragments and duplicate IDs were checked. The live chapter search, experience shortlist and existing-form category/brief handoff were exercised without sending a test enquiry. Header branding uses the complete original logo, and sprite cells retain square proportions.

The website uses the Strange But True Public Source Licence in `LICENCE.md`. Existing universities, agents, local organisations and service providers are not presented as contracted partners.

## Local import checks

The Windows build passed after adding explicit UTF-8 encoding. All 96 generated HTML pages, including 52 chapter pages and the 404 page, passed local file, fragment and duplicate-ID checks. The generated pages contain no em dashes. Rebuilt output matches the supplied public files apart from platform line endings, all supplied JSON source files and assets are unchanged, and a repeat build produces identical files. JavaScript syntax checks passed for `public/app.js` and `worker.js`.

The local browser preview connection timed out, so interactive search, shortlist and enquiry behaviour has not been independently retested during this import. No deployment or automatic deployment integration was performed.

## Strange but True styling alignment

The shared page generator loads Nunito Sans and Atkinson Hyperlegible, matching the original business website. The header uses the complete original banner as a single logo linked to the main business website. Purple primary buttons, cyan secondary buttons, content width and heading spacing follow the original identity. Three existing sprites illustrate the homepage entry cards, and section sprites remain visible on mobile. No manuscript, photograph or artwork files were changed.

Validation for this styling update: all 96 pages passed local link, fragment and duplicate-ID checks; repeated builds were identical. The homepage and sprite cards were inspected at desktop and 390-pixel mobile widths, and the mobile menu was exercised through the Meet on Straddie page. The local preview worked for this update. Deployment remains subject to coordination with Luke.

## Revised narration and visual update, 6 December 2026

Imported `aFGiTAoSI_University_Invitation_Narration_Linked_8.docx`: 59 chapters across 12 parts, plus introduction and prologue. Seven new chapters cover relationships and families, film worldbuilding, and an invitation to everyday people. Another 46 existing chapters have revised text. The source filename and SHA-256 are recorded in `manuscript.json`.

To import a future revision, run `python tools/import-manuscript.py "path/to/document.docx"`, then `python build.py` and `python tools/check-site.py`. Unsupported content stops the importer for review. Word cross-chapter bookmarks become working page links. Chapter counts and the audience starting point are derived from the imported content. Numbered chapter URLs follow the current document's numbering.

The 103-page build preserves all 737 reading paragraphs and 377 embedded links, including eight Word bookmarks. Every one of the 110 cards has an appropriate sprite from the supplied atlases. The single-logo header, mobile menu, chapter search and square sprite proportions were checked in the browser. All photographs and artwork files remain unchanged.

Published the revised site to the existing Cloudflare Worker on 6 December 2026 (Brisbane time), from source commit `96e8f36`. The custom domain was checked live: the new chapter search, single-logo header, eight illustrated gathering cards and 59-chapter homepage count all passed. The enquiry category and full brief reached the existing form on `strangebuttrue.xyz` without sending an enquiry. Existing DNS records and all ten image assets were retained. Both GitHub repository website fields now point to their custom domains.

## Clearer navigation, 6 December 2026

The main menu now has four plain destinations: Home, Read the invitation, Visit Straddie and Enquire. The reading index groups chapters into the twelve manuscript parts, with direct links to the introduction, prologue and audience invitations. Chapter, idea, experience and main pages have named previous and next links above the footer. A back-to-top control appears after scrolling.

Sprite artwork is now used as a landmark on selected cards. The reading index uses compact text links, the experience index uses each category illustration once, and gatherings use two distinct illustrations. The site now shows 24 illustrated cards across its pages, down from 110. The original image atlases and Luke's photographs are unchanged. Local validation passed for all 103 pages, all 737 manuscript paragraphs and 377 links. The reading list, mobile layout, footer links and back-to-top control were checked in a browser.


## Visitor invitation copy, 8 December 2026

Luke requested a concise, playful and sincere invitation for adults from all walks of life, grounded in Joyful Responsible Abundance. Updated the welcome, visitor pages, all 19 experiences, gatherings, stays, camping, club connections and enquiry wording. Hosted visits are adults only, 18 and over. The first gatherings are described as early editions, with availability agreed directly.

The booking form submits directly to the existing inbox and Google spreadsheet, without a second form or personal details in a URL. Each request carries a unique reference, preferred date, adult group size, picked ideas and optional stay details. Wrapping help text remains visible on mobile. All manuscript text and embedded source links remain unchanged.

## Focused booking journey, 8 December 2026

Visitor navigation now follows Visit Straddie, Find your day and Request a date. Supplementary reading remains accessible in an optional footer, and the visitor pages no longer force a previous/next tour. The booking form posts one request to the existing Strange but True Apps Script enquiry service. Email is required because that service uses it as the reply-to address. The form includes a Brisbane-dated MM reference, date, adult group size, picked activities and optional notes. Native submission uses the existing field contract; no customer details are placed in a redirect URL.

The privacy page explains the actual email and spreadsheet handling, booking confirmation, photo choices and correction/removal requests. Its saved-list clearing button works locally. Customer data and private register links are excluded from this repository.

DOM integration checks exercised required fields, the age confirmation, payload construction, reference generation, question intent, duplicate-submit prevention and list clearing. The service submission was intercepted during testing, so no test email was sent.


## Purpose-led Straddie invitation, 8 December 2026

Luke clarified the audience: adults already interested in the grand narrative and connected systems, seeking deeper investigation, contributions and continuing relationships. The visitor overview now explains the connected work and Build/Screen relationship, with prominent manuscript and project links. Three meeting formats replace the generic leisure catalogue. Stays, existing detail pages and club connections support that purpose. The direct enquiry asks which work draws the visitor in, without requiring a university affiliation or reading the entire document.

Linked 8 remains the approved source while Luke develops later drafts. The manuscript text and source links are unchanged. The earlier content.json summary has been corrected to 59 chapters and the imported manuscript word count. Existing booking delivery and the private 9 am admin summary are unchanged.


## Guided visitor journey and readable typography, 8 December 2026

The visitor route is now a three-step journey: the invitation, choosing a meeting format, and arranging the session. The three format choices use native radio controls and one Continue button, passing the selection directly into the existing enquiry form. Reading, stays, club links and practical details remain available in optional disclosures. The visitor footer is compact. Standalone links and footer copy use readable sizing, link arrows stay with their labels, and long bright-blue link lists have been replaced with quiet panels inside the optional reading areas. No manuscript content or enquiry delivery service was changed.


## Local participation lane, 8 December 2026

Island residents and working holiday makers living here can enter through join-in.html, reached from the main invitation and meeting-format page. The three preferences are a volunteer contribution, paying for hosted time, or discussing a mix. The copy keeps generosity and a sustainable income together, with the actual contribution, hosted time and any cost agreed individually.

The same enquiry form receives the preference, shared interests and island availability. Messages retain the existing Meet Me on Straddie topic and reference, with Local participation in the message, so they enter the existing private inbox/register workflow. No separate booking service, public volunteer register, pricing schedule or automatic commitment was created.


## Clearer local invitation

The local route now introduces concrete ways to join in: building and testing, making films and music, and bringing people together. A single Say hello action opens the local enquiry. Payment-category radio cards and the required preference have been removed. Volunteering and paid workshops or one-to-one sessions are explained briefly, with any cost agreed before starting. Local introductions ask for interests and availability; dates and group-size fields remain available for the booking route.

The local invitation now leads with casual catch-ups for readers and project followers: coffee, a beer, a bite or a relaxed chat. Project involvement and paid sessions sit in an optional disclosure. The local enquiry welcomes a social message and availability, without requiring an offer of work or a payment preference.


## Purpose-specific initial enquiry

The enquiry now adapts its wording and fields to a working session, casual catch-up or question. It asks for contact details and a message, with flexible timing for meetings and group size for working sessions. Initial accommodation questions have been removed. Optional meeting-place/access notes ask for actionable venue preferences. The attendance confirmation applies when arranging a meeting, while questions can be sent without it.

A plain text timing field accepts dates, several possible days or a rough timeframe without the intrinsic sizing of the iPhone date control. Form copy, inputs, selection rows and actions use an 18px scale. Controls and grid tracks are constrained to their available width. The existing enquiry endpoint, private inbox/register contract, references and duplicate-submit protection are preserved.
