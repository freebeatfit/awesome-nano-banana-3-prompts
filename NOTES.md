# Sources & Sync Notes

Updated on 2026-12-09 for `awesome-nano-banana-3-prompts` (covering Google's Nano Banana 3 / Gemini Nano Banana 3 image model launched on 2026-12-08 — pre-launch nickname "Neon Banana 3" — alongside verified creator prompts from Nano Banana 2.1, Nano Banana Pro, Nano Banana 2, and Nano Banana that run on it).

## Published Summary

- **Total verified prompts:** 340
- **Unique creators:** 142
- **Modes:** 284 text-to-image (`t2i`), 56 photo edit (`edit`)
- **Models posted for:**
  - Nano Banana 2.1: 131
  - Nano Banana Pro: 106
  - Nano Banana 2: 81
  - Nano Banana: 22
  - Nano Banana 3: 0 (launched 2026-12-08; launch-day sync on 2026-12-09 found 0 verified posts yet under existing rules; daily sync watches for `"nano banana 3"` and `"neon banana 3"` posts automatically)
- **Per category:**
  - `portraits-fashion` (Portraits, Selfies & Fashion): 131
  - `anime-illustration` (Anime, 3D & Illustration): 55
  - `posters-infographics` (Posters, Infographics & Typography): 44
  - `product-ads` (Product, Food & Ads): 42
  - `scenes-architecture` (Scenes, Architecture & Interiors): 36
  - `photo-editing` (Photo Editing & Restoration): 17
  - `more` (More): 15

## Active Sources in `scripts/sync.py`

### Public GitHub feeds (verified via FxTwitter)
1. `mofa-si/awesome-nano-banana-2-1-prompts` (`data/collection.json`) — 145 candidates (Nano Banana 2.1)
2. `tong0619453646-dev/awesome-nano-banana-2.1-prompts` (`data/library.json`) — 120 candidates (Nano Banana 2.1)
3. `ych-chen/awesome-nano-banana-prompts` (`data/prompts.json`) — 253 candidates (Nano Banana Pro / 2 / 1)
4. `EvoLinkAI/Awesome-Nano-Banana-2-prompt` (`README.md`) — 76 candidates (Nano Banana 2)
5. `ZeroLu/awesome-nanobanana-pro` (`README.md`) — 50 candidates (Nano Banana Pro)
6. `ZizheRuan/awesome-nanobanana2` (`README.md`) — 34 candidates (Nano Banana 2)

### Daily live discovery for Nano Banana 3 / Neon Banana 3
1. **Reddit search** (`https://www.reddit.com/search.json?q="nano banana 3" OR "neon banana 3" prompt&sort=new&limit=25`) — currently returned `HTTP 403: Blocked` without OAuth from this host; `sync.py` logs and skips gracefully so daily runs continue cleanly.
2. **Web search** (`https://html.duckduckgo.com/html/` querying `("nano banana 3" OR "neon banana 3") prompt site:x.com`) — loaded cleanly, 0 candidates yet on launch-day sync (2026-12-09).
3. **Optional X Search API v2** (`https://api.x.com/2/tweets/search/recent`) — reads `X_BEARER_TOKEN` if configured as a GitHub Actions secret; skipped cleanly when unset. No other secrets are used.

### Verification rules applied to every entry
- Every X post is verified live via `https://api.fxtwitter.com/status/<post_id>` (and same-author `promptSourceUrl` reply when provided).
- Post author handle must match the candidate creator.
- At least one creator image on `pbs.twimg.com` must exist on the post; preview saved to `previews/<id>.jpg` (`name=small`, verified valid JPEG `<= 800 px` wide and `<= 250 KB`).
- Prompt text must match the verified post text (or verified same-author reply text).
- Prompts containing web links (`https://`, `www.`, `t.co/...`, or bare `.ai/.com/.io/...` domains) or tool ads (`@platform` handles, promo/referral codes, `tutorial below` teasers) are rejected.
- Twitter snowflake timestamp guard: posts created before `2026-12-01` calling Gemini 3 Pro Image `"Gemini Nano Banana 3.0"` are not mislabeled as `"Nano Banana 3"`.

## Skipped Items (Initial Sync)

Across 678 total candidates (582 unique X posts, 96 cross-source duplicates):

| Reason | Count | Notes |
| --- | ---: | --- |
| `no full prompt` | 92 | Upstream entry had no prompt body, fewer than 60 chars, or fewer than 14 Latin alphanumeric words (e.g., short tool-credit captions like `Midjourney + NanoBanana + Ps`) |
| `missing post` | 67 | Original X post returned 404/410 or null tweet from FxTwitter (deleted or protected account) |
| `prompt does not match post` | 43 | Upstream prompt text did not appear in the verified X post or same-author reply (e.g., prompt only in an unlinked reply or paraphrased by aggregator) |
| `prompt contains tool ad` | 22 | Contained `@tool` platform promo handles (e.g., `@Lart_AI`, `@higgsfield`, `@Skywork_ai`, `@openart_ai`, `@ImagineArt_X`), `tutorial below` teasers, or promotional CTAs |
| `author mismatch` | 11 | Upstream credited a different handle than the verified X post author |
| `no creator image` | 6 | Verified X post contained no `pbs.twimg.com` photo attachment (video-only or text-only post) |
| `prompt contains web link` | 1 | Prompt text contained an external URL or domain |

## Evaluated Public Repos Not Included as Feeds

- `BeatAPI/awesome-nano-banana-3-prompts` (`data/cases.json`) — 60 entries, but no original X/Reddit post URLs (`sourceUrl` absent), so posts could not be verified against creator originals.
- `YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill` (`references/*.json`) — rehosted `cms-assets.youmind.com` media without original X status URLs.
- `fujc683/awesome-nano-banana-2-prompts` — no X post URLs in `README.md`.
- `glidea/banana-prompt-quicker` (`prompts.json`) — primarily self-hosted Chinese prompts/ads without original X post URLs.
