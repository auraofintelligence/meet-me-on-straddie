# Meet Me on Straddie

Standalone repository for Luke Nathan Hayes' university invitation and Meet Me on Straddie experiences, connected with Strange but True.

## Source handover

Repository prepared on 5 December 2026. The website source package is still being prepared in ChatGPT and has not yet been imported here. This repository does not contain a replacement website.

- Existing preview: https://meet-me-on-straddie.auraofintelligence.workers.dev/index.html
- Intended domain: https://meetmeonstraddie.strangebuttrue.xyz/
- Existing Cloudflare Worker: `meet-me-on-straddie`
- Related repository: https://github.com/auraofintelligence/strange-but-true
- Local project folder: `G:\GithubLocal-PC\meet-me-on-straddie`

Import the supplied source package, including its assets and original build configuration. Preserve the full university invitation and Meet Me on Straddie experiences. Do not reconstruct the website from its preview or copy the Strange but True homepage into this repository.

The related repository's commit `da9e4bc27753f33575bc42c4220bad254f9e52d4` adds navigation and enquiry categories. It links to this separate website; it does not contain its source.

## Deployment coordination

ChatGPT is updating the live imagery. Coordinate with Luke before deploying, connecting an automatic deployment trigger or changing the existing Worker's source. No deployment workflow has been added here.

Once the source arrives, inspect its instructions and configuration, check local asset and page links, verify the invitation and experiences pages, and confirm the intended image revision before deployment. Use Australian English, avoid em dashes, and use Luke's actual photos or recognisable likeness wherever he is depicted.

## Domain arrangement

| Hostname | Existing Worker |
| --- | --- |
| `strangebuttrue.xyz` | `strange-but-true` |
| `www.strangebuttrue.xyz` | `strange-but-true` |
| `meetmeonstraddie.strangebuttrue.xyz` | `meet-me-on-straddie` |

These mappings were verified in Cloudflare on 5 December 2026. At that check, the zone was pending and GoDaddy still used `ns09.domaincontrol.com` and `ns10.domaincontrol.com`.

Required nameservers are `colin.ns.cloudflare.com` and `shaz.ns.cloudflare.com`. Before changing them, export or record the full GoDaddy DNS zone and preserve any required records in Cloudflare. Cloudflare currently contains three Worker-managed records, one for each hostname above. The registrar records have not yet been compared, so DNS preservation and the nameserver change remain outstanding.
