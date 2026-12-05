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

The planner prepares a brief locally and forwards the visitor to the existing Strange but True contact form. It does not submit, charge or confirm a booking. Academic enquiries use `University invitation and collaboration`; island visits use `Meet Me on Straddie`. The existing site's shared script supports recognised `topic` and plain-text `message` query parameters.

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

