# CLAUDE.md: Parish Christmas crib archive (2023 → 2026 and onward)

Read this file first in any new chat. It carries everything decided so far, so work can continue without the old conversation.

## What this project is
A parish builds a large Christmas crib on a stage inside the church every year. This repo is the archive and working folder: layouts, references, blueprints, prompts, build packs, costs and the showcase site (`index.html`, served by GitHub Pages).

## How to work with the user
- Keep replies short. Put the effort into the output, not the explanation.
- Money is in rupees (₹), Indian digit grouping (₹1,50,535).
- Use they/them for the user unless they say otherwise.
- The user generates photoreal images with other models. Claude writes prompts and layouts; Claude cannot produce photoreal images itself.
- The 2023 layout and the user's sketches are reference only. Do not repeat the 2023 theme.
- Show a result, then ask only what is genuinely blocking.

## Years
| Year | Theme | Status | Files |
|---|---|---|---|
| 2023 | The neighbourhood in miniature: church at 45°, with local landmarks (temple, courts, apartment, father's house, Asha Nivas, shops, skywalk, park, a statue) | Built | `2023/final-layout-crib-2023.pdf`, `2023/layout-page.jpg` |
| 2026 | **That Night in Bethlehem** | Planned; opens 24 Dec 2026 | `2026/` |

Missing from this repo (not saved in the chat): the 2023 final crib photo and the user's two hand sketches (3D view and top view with 16 ft × 9 ft). Ask the user to add them to `2023/` as `final-photo.jpg`, `sketch-3d.jpg`, `sketch-top.jpg`.

## 2026 theme: "That Night in Bethlehem"
The Nativity as it most likely happened: a limestone village in Judea at night. A crowded guest room (kataluma) sits above a cave where the animals are kept; the birth is in the cave under it. The Roman census is on; shepherds are in terraced fields below, a far village and a tiny Magi caravan are on the ridge. Daylight: museum-quality diorama with forced perspective. Dark: a 4-minute light show.

### Stage and viewing geometry (confirmed by the user)
- Stage 8 ft (was 9 ft until 16 Dec) along the back (altar) wall × 16 ft along the right wall, in the right-hand corner of the church at the end of the altar wall. Altar at the centre of the front wall (assumed, to confirm).
- Open sides: left and front, covered by black pleated skirting. Deck assumed 2 ft (to confirm). The stage is rented.
- Public viewing spot V = 3 ft left of and 3 ft in front of the front-left corner. Eye height 5.2 ft above the floor.
- Cave and house turned about 32.5° toward V.
- Ceiling assumed about 15 ft (to confirm); star hook position and ceiling type unknown.
- TWO LAYERS ONLY, NO SLOPE (user, 18 Nov): the flat deck, and a second layer +1.5 ft high across the full 8 ft width for the back 4.5 ft (it starts 11.5 ft from the front), with a dry-stone wall face. Cave and rock hill stand on the lower layer, backs against the step (cave floor at deck level; arch 2.5 ft; the hill top and house floor are at +3.3 ft so about 10 in of rock sits above the arch; room 1.5 ft, roof +4.8 ft); shepherds, sheep and campfire on the lower layer; sheepfold, watchtower and the pipe-cleaner angel choir on the upper layer; street and village houses flat at deck level; far village on a 3 ft rock ridge. All updated on 19 Nov: blueprint, views, guides, owner guide, crew pack, prompts.
- Scale tiers by distance from V: A under 11 ft (1:3, 2 ft hero figures), B 11–15 ft (1:6), C 15–18 ft (1:12), D over 18 ft (1:24). Farther is paler, cooler and less saturated.

### The 32 numbered items (the same numbers on every sheet)
1 path of light · 2 cave · 3 Holy Family, ox, donkey, manger · 4 house with upper guest room · 5 rock hill · 6 cloud and angel spiral · 7 star burst with bead strands · 8 shepherds, sheep, campfire · 9 floating angel (Pepper's ghost) · 10 rock ridge with mist tray · 11 sheepfold · 12 second layer (upper level, +1.5 ft) · 13 watchtower · 14 far village · 15 Magi caravan (wall shelf) · 16–18 village houses · 19 cobbled street · 20 well · 21 census table, soldier, scribe · 22 donkeys and travellers · 23–24 olive trees · 25 "find 12 details" plaque · 26 backdrop (hills print, blue drape, gold stars, fibre-optic stars, UV angel choir) · 27 control box · 28 speakers · 29 UV bars · 30 public view spot and rope · 31 pond · 32 selfie mirror (block M, church floor only; the pond 31 moved into block N on 20 Nov because it must be part of the crib, set into the scene between the field and the front rocks) · 33–36 foreground (block N, 20 Nov): rock outcrop, shepherd boy with lamb, front wall, dog/jar/herbs.

Coordinates and checks live in `source/blueprint.py` (no overlaps, nothing outside 8 × 16 ft, path of light clear of solids).

### A fix worth remembering
From V the cave's house hid the Magi caravan and far village completely (they sat at bearings 21–36°, the house covers 25–41°). They now sit on the right-wall crest and a wall shelf (bearings 38–49°). Always run a sightline check from V before placing a new item.

### The 4-minute show
0:00 dusk amber wash · 0:30 night, oil lamps and campfire · 1:00 fibre-optic stars, mist, ambient sound · 1:40 "Glory to God": field flood and the floating angel · 1:50 UV angel choir appears · 2:30 star brightens, path of light chases to the cave · 3:00 cave glow and the 8-second cross-shadow · 3:30 everything warm, Magi lanterns · 3:55 fade and loop. Runs on an ESP32 with relay and MOSFET boards and a DFPlayer for sound.

### Colour and composition (twelve colours, no more)
Hero (complementary): Lamp gold `#F2B84B`, Warm white `#FFF1CF`, Mary blue `#3A5BA8`. Cool family: Midnight blue `#1F2F66`, Dusk violet `#5B4A9A`, Mist blue `#AEBBD9`. Earth family: Limestone `#EDE3CB`, Sand `#D2BC8C`, Ochre `#B98A3E`, Olive `#7D8A4A`. Tiny accent: Terracotta `#A5583A`. Neutral: Near-black `#15151A`.
Rules: gold only in five places (cave, star, path, lamps, Magi lanterns); about 60% cool, 30% earth, 10% gold; focal point is the cave and star at the centre of the view; leading lines are the path and the cascade spiral; no Christmas red, bright green, pink, primaries, colour-cycling or strobing.

## Costs (rough, ±25%, 10% contingency included)
| Tier | Total | What it counts |
|---|---|---|
| Prop-only | ₹69,520 | Prop materials only. Figures reused from 2023, stage rented, lights rented. Half the 2023 plywood reused. Smaller rock, painted hills, simpler backdrop and cascade. |
| Lean | ₹1,30,295 | Reuse and DIY where possible, own lights, own electrics |
| Full | ₹2,27,590 | Everything bought new |
Totals as rebuilt on 1 Dec for the COST-CUT plan: lights without the box, trunks and speaker (block H ₹7,250 / ₹14,950 / ₹23,600), borrowed ladder, spare mirror, half the skirting reused (they replace ₹74,250 / ₹1,43,495 / ₹2,40,020 and every earlier set). Per block: owner guide start page. All costs are estimates; get quotes. The interactive pack, `build-pack.pdf` and `index.html` still show the old plan and numbers.

## Schedule (today when written: 16 Nov 2026)
Week 1 (16–22 Nov): measure on site, order long-lead items, start frame and backdrop. 23 Nov → 13 Dec: build in the workshop. 14–17 Dec: install in the church. 18–23 Dec: wire, aim, rehearse. 24 Dec: open. About 80 person-days with 6–8 volunteers.

## Crew (set 18 Nov 2026; names are in `TEAMS` in `source/make_blocks.py`)
Team 1 Rufus, Sanjeetha, Andrew, Samuel: E · Team 2 Lenin, Runo, Aarthi, Milton, Monus: C, N · Team 3 Austin Joel, Richard, Allwyn: H, I, F · Team 4 Janet, Mithul, Yugesh, Stephen, Alvin: B, K · Team 5 Jino, Shibi, Suja, Adrian, Deric, Vk: G · Stage team Vk, Samuel: A, J, L, M (M assigned 20 Nov; J banners moved from Team 3 on 16 Dec). Vk is in teams 5 and stage; Samuel is in team 1 and stage. Block M (pond and selfie mirror, approved 18 Nov): pond 1.6 × 3 ft along the left edge, long side front to back (x 0.35–1.95, y 10.3–13.3), blue cloth under a clear sheet (no water on the deck); selfie mirror 2 × 5 ft acrylic on the church floor at x −6, y 19, faces the queue, turned about 23° toward the crib. Built by the Stage team (assigned 20 Nov). The speaker and hatch C are at the front-left corner (x 0, y 15–16) and hatch A (the light box) is at the back-left of the upper layer.

## Still to confirm on site
Deck height (2 ft assumed) · ceiling height (about 15 ft assumed) and ceiling type · altar centred on the front wall and crib at its right end · power point and exit · deck load rating and work-at-height rules · how much of the 2023 plywood exists.

## Image work
- `2026/docs/image-prompts.md`: four whole-scene prompts. They need the grey block-outs in `2026/images/` (view1-visitor, view2-aisle) and `church-key-plan.png` attached, plus the style images in `references/`.
- `2026/docs/component-prompts.md`: one studio-shot prompt per component.
- The first prompts failed because they said "church hall" and never said where the altar is. Version 2 fixed that. If a generated image is wrong, compare it against the blueprint before changing the prompt.

## FINAL plan (19 Nov 2026, built into every guide)
- Two flat layers, no slope; craft props only (no screen, mist, resin, UV, microcontroller); pipe-cleaner angel choir is block F; lights are block H (1 Dec): ONE RCCB safety plug in the church socket (right behind the stage, back-left corner), a 5 m lead to hatch A at the back-left of the upper layer where three switched extension boards sit under a loose lid (Lamps, Night sky, Glory), one small 12 V adapter per light group, thin 12 V wires; NO distribution box, NO trunks, NO speaker, NO star-point strings; Austin Joel's team builds it. Colour rule: gold only in the cave, star, path, lamps and Magi lanterns; warm white, cool white and deep indigo otherwise; no red, bright green, pink, multicolour, flashing or UV.
- Approved looks (replaced 20 Nov with the fuller layout): `crib-final-3q.jpg` (day) and `crib-final-night.jpg` (night) from the public spot, plus one per block (stage-bare-3q, B-cave-holy-family, C-upper-house, E-shepherds-field, F-angel-choir, G-village-street, H-lights-control, I-sky-cascade, J-backdrop, K-far-village-magi, L-foreground-view-spot, N-foreground, N-pond, M-selfie-mirror); `crib-final-top.jpg` is still the old layout. Earlier: `2026/images/generated/crib-final-3q.jpg` and `crib-final-top.jpg` (the finished crib), `stage-bare-3q.jpg` and `stage-bare-top.jpg` (the empty stage). Reference drawings: `2026/images/top-view-reference.png`, `stage-only-reference.png`, `lighting-plan.png`.
- All-sides prompts (20 Nov): `2026/docs/all-sides-prompts.md`, one shared description of the fuller crib + 6 camera views (public spot, front, left side, above, cave close-up, night).
- Prompts: `2026/docs/final-prompts.md` (finished crib, night version, bare stage, top views). Plans: `craft-simplification-plan.md`, `lighting-plan.md`.
- Houses (C guest room, G houses A/B/C) are PLYWOOD (20 Nov, user): 4–6 mm walls and roof on 1 × 1 in corner strips, 9–12 mm base, screwed for reuse, putty + sand texture, whitewash. Guest room under 12 kg. Reuse first everywhere (2023 figures, plywood, LEDs).
- FULLER LAYOUT (20 Nov, user said the crib looked empty and out of scale): one size rule: Holy Family 2 ft (deliberate hero), 1:6 zone people 1 ft and houses 2.5–3.5 ft, 1:24 far zone; nearer = bigger and darker. G = five plywood houses 3.5/3.0/2.5/2.0/1.5 ft along the right wall (front to back), street narrowing 1.25 → 0.55 ft, market stall, palm, chickens. E = terrace wall, 3 shepherds, 14 sheep, goat-hair tent, boulders, thorn bushes, trough, fig tree. New block N (Team 2): front-left rocks with olive 23, shepherd boy 1.3 ft, front wall. J (changed 20 Nov night) = two printed banners 8 × 7 ft (back; 9 × 7 before 16 Dec) and 16 × 7 ft (right), one painted Bethlehem night across the corner with the palms, town and hills painted in (the plywood silhouette and palm cut-outs were dropped to save cost), drape from 7 ft to the ceiling (6 ft drop); print files in `2026/banners/` made by `source/make_banners.py` (PDF + JPG at full size, 100 px/in, photo zoomed so the hills fill the lower 60%; PNG preview; `banners-measured.png`). Base image: Pexels photo 9181823 "Starry Sky Above the Desert Land" by Bakr Magrabi (Pexels licence, free to print; `2026/banners/source/SOURCES.txt`), used AS IT IS (owner said no extra effects: no tint, no painted town/palms/glow): one copy across the 16 ft banner and its mirror on the 9 ft banner (the mirror line is the wall corner). The painted version is still in `scene()` if wanted. Use only free-licence images (Pexels/Unsplash/CC0/PD), never Pinterest, shown on the last page of block J; I adds 5 gold rays star → cave roof. Olive 24 moved to x 3.7, y 12.3. `source/check_layout.py` checks overlaps and sightlines from V; run it after any move.
- Team packs: `2026/crew/team-1..5.pdf`, `stage-team.pdf` (cover with a 1 ft-grid map of only that team’s objects, shopping list without prices, then its blocks). Every object card has a Box W × D × H in feet and a small drawing (`object_guide.BOX`, `source/team_pages.py`); 3 objects per page.
- Crew pack (84 pages, was 66): per block pages 1–4 plus "Every object, one by one" pages (size, materials, reuse tip, simple steps; 6 objects per page) from `source/object_guide.py`. No prices anywhere in the crew pack (`nop()` strips ₹ from "before").
- Outputs to send: crew = `2026/crew/crew-pack.pdf` (no prices). Keep: owner = `2026/owner/owner-guide.pdf`.
- Regenerate everything: `make_views.py`, `make_topview_ref.py`, `make_lighting.py`, `make_stage_ref.py`, then `make_crew.py` and `make_crew_pack.py` (block data in `make_blocks.py`, steps in `crew_steps.py`, image looks in `make_prompts.py`).
- `2026/blocks/` and `2026/share/` (older block sheets and share pack) were removed because they showed the old plan.

## Three-crew tracking (1 Dec 2026, new, separate from the block guides)
`2026/crews/`: `card-build.pdf`, `card-craft.pdf`, `card-lights.pdf` (people, order of work, shopping list without prices, tools), `board.pdf` (one row per piece, 76 pieces, ticks MADE / PLACED / LIT, fixed dates, check-ins Mon/Thu/Sat) and `pieces-build.pdf` (36), `pieces-craft.pdf` (34), `pieces-lights.pdf` (6): ONE PAGE PER PIECE with what the finished piece looks like, a drawing with exact size in feet and inches, place, materials, 3-6 plain steps and a check list. Pictures: `2026/docs/piece-prompts.md` has an image prompt for every piece (made by `source/make_piece_prompts.py`); the user generates them and saves each as `2026/images/pieces/<KEY>.jpg` (KEY like B3); `make_pieces.py` then shows it at the top of that piece's page (needs a rebuild). Rule from the user: simple words, only doable tasks (no sewing machine, no hot-wire cutter, mains only by the electrician). Plain steps live in `source/piece_text.py` (`S` and `simple()`); finished-look text in `source/make_pieces.py` (`LOOK`). BUILD = wood, thermocol, plaster (12 people); CRAFT = hand-made, placed last (8); LIGHTS = Austin Joel, Richard, Allwyn. Made by `make_crews.py`, `make_pieces.py`. The older team packs, crew pack and owner guide are rebuilt with the same cuts. Crew leads are blank.

## Statues already available (user, 2 Dec 2026)
The user already has these figures, so they are NOT made or bought and are off the shopping lists and budget: Holy Family (B6), ox and donkey (B7), sleeping travellers (C7), shepherds (E10), sheep (E11), census figures (G8), donkeys and travellers (G9), kings and camels (K4), shepherd boy (N2). Piece pages say ALREADY AVAILABLE, place only (`piece_text.AVAIL`). Piece pictures for 40 pieces are in `2026/images/pieces/`. New totals (reuse / lean / all new): ₹69,190 / ₹1,07,855 / ₹1,74,020.

## 2 Dec 2026 changes
- BACKDROP = TWO PRINTED BANNERS ONLY (user): no drape, no gold stars, no backdrop angels, no light pocket, no curtain track. Banners hang from a rope or batten at 7 ft. Block J is now 3 pieces; the pieces total is 72 (Build 36, Craft 30, Lights 6).
- HOUSES: replaced on 14 Dec by the 2 mm printed foam-board kit (see below). `make_housekits.py` and the 5 mm house sheets are retired.
- Totals now (reuse / lean / all new): ₹66,110 / ₹1,03,565 / ₹1,67,750.
- WEBSITE: `2026/site/index.html` (also `2026/crib-site.zip`): landing = top-view blueprint (hover a part for its name, click to open its block); block page = menu of its pieces with picture, exact size, steps and checks; no prices. Built by `source/make_site.py` from the same data as the piece pages. Rebuild after saving new piece pictures in `2026/images/pieces/`.
- Pieces with pictures: about 60 of 72; missing: B7, C5, H1-H4, I6, J1, L3, M1, M2, N2, N5.

## Website link (3 Dec)
Published with GitHub Pages: https://roosewelt-nacth.github.io/Crib2k26/2026/site/ (public repo; pushing main republishes). Show lights layer and a lights card per block. Pieces still without a picture: B7, C5, H3. Finished-look picture: `2026/images/generated/crib-final-lit.jpg`.

## Files
- `index.html`: the showcase site (GitHub Pages). `2026/pack/index.html`: the full interactive build pack.
- `2026/images/`: blueprint, two block-outs, church key plan, "Book of Bethlehem" concept render.
- `2026/docs/`: build pack PDF, 23 concepts, final theme, prompts, the first five concepts page.
- `references/`: three AI style images (daylight diorama, night show, a real cascade with blue drape) and two UI references for the site design (glass folders, dark moss course).
- `2026/share/`: `final-blueprint-3-views.png` (front, side, top and the tilted view from V), made by `source/make_views.py`.
- `2026/crew/`: the CREW pack, no prices (`crew-pack.pdf`, `<letter>-crew.pdf`, `crew-prompts.md`): per block 4 pages (card with picture and image prompt, full-page blueprint drawing, parts table with exact size and place plus cut list, exact numbered build steps). Made by `source/make_crew_pack.py`; build data in `source/crew_steps.py`.
- `2026/owner/`: the OWNER guide with prices, dated steps, shopping lists and budget (`owner-guide.pdf`, `<letter>-card.pdf`, `owner-prompts.md`). Keep this one for the project owner; send the crew `2026/crew/`. Made by `source/make_crew.py`. 12 blocks: A, B, C, E–M (no D: rock hill merged into B). Generated photos are in `2026/images/generated/`.
- `source/`: Python that generates everything: `blueprint.py` (geometry, plan, section, schedule), `persp.py` (grey block-outs), `church.py` (key plan), `drawkit.py`, `drawings.py`, `drawings_fix.py` (part sheets), `pack.py` (PDF), `build_html.py` (web pack). Needs Python 3, Pillow, pypdfium2 and Chrome for rendering. Some paths are absolute to the original machine and need adjusting.

## Adding a new year
1. Make `20XX/` with `images/` and `docs/`; copy the 2026 structure.
2. Add a folder card in `index.html` (copy the 2026 card).
3. Add a row to the Years table above and update the status.
4. Keep the stage geometry and the 30-item numbering if the stage is the same.

## Foam-board kit (14 Dec 2026)
- ONE material for all built pieces: 2 mm white PVC foam board (Sunboard) 8 × 4 ft, UV-printed full size with the face already on it (whitewashed limestone, stacked stone, cobbles, wood, rock, water, earth floor; textures drawn in code in the twelve colours, no downloads). Teams only cut and glue.
- NOT on foam board (user): Stage team and Team 3 work (hatch lids, plaque, mirror, signs, star, bead ring, lights), figures, angels, the rock outcrop (real rocks), trees, the plywood upper box, hill frame and base and house bases (they carry weight), banners, skirting.
- On foam board: Team 5 G1–G5 houses, G6 street, G7 well, G10 stall · Team 2 C1 tray floor and rim, C2 post faces (on a wood batten core), C3 walls, C4 roof, C6 stair, N3 front wall, N4 pond water and rim · Team 1 E1 step-wall face, E2 sheepfold, E3 watchtower, E6 terrace, E7 tent, E8 trough · Team 4 K1 rock ridge, K2 20 far-village fold-up houses, K3 Magi shelf.
- Saving rules: 9 boards since 15 Dec (T5-1..3, T2-1..3, T1-1, shared S1, S2), 82 % of the board area becomes parts. Hidden house and tower backs are open (2 braces instead), thin identical strips are ganged with shared cut lines, stair sides and triangles are cut in pairs, small parts are printed inside the cave arch, guest-room roof is one layer + 5 ribs. Shared boards: every part's label starts with its team name and has a team-colour square.
- Dress-up PRINTED IN (user 14 Dec: nothing to cut or paste): jars, pots, plants, baskets, sacks, bench, ladder, bread oven, firewood, hay, bucket, rugs, shutters, vines, niches, door frames are painted into the wall/roof/floor prints with cast and contact shadows for a 3D look (`board_props.py`, marks 'paint' and 'top' set at the end of `board_parts.py`).
- Files (kept SHORT, user 14 Dec: few words, max 4 steps, no big files): `2026/boards/print/<team>/*.pdf` (96 × 48 in, print at 100 %), `print-shop-order.pdf` (1 page), `T1/T2/T4/T5-*-sheet.pdf` (2 pages: picture, parts, boards, 4 steps per piece), `boards.json`. No zip, no long pack. Website: Foam boards page (`#boards`); piece pages show a one-line foam-board card, size, steps, check, and the rest folded under More. Made by `source/make_boards.py` (parts and the short steps at the end of `board_parts.py`, textures in `board_tex.py`); then run `make_site.py`.
- REAL-ROCK CAVE (15 Dec, user: the cave must look realistic, not foam board): B2 hill, B3 cave and B4 manger are OFF the foam boards. Hill and cave = 2 × 2 in batten frame + chicken mesh + crumpled newspaper + old cloth strips dipped in plaster of Paris, real stones at the foot; painted dark brown, dry-brushed sand and cream, olive-grey in the cracks, smoky roof; floor real soil and straw. Manger = old wood offcuts, wire-brushed, brown wash. Lighting made realistic (H3/H4 steps): hidden sources only, warm 2200–2700 K, one cool moon from high left, flicker only in flames, cave brightest. Video `2026/boards/video/cave-and-lights.mp4` by `source/make_cave_video.py` (3D build of frame, mesh, paper, plaster, paint; lights marked on the night view); linked on the site's Foam boards page. 'crag' texture in board_tex (stages plaster/dark/final). Kit now 9 boards (T5-1..3, T2-1..3, T1-1, S1, S2; Team 4's ridge, far village and shelf are on the shared boards). Totals (reuse / lean / all new): ₹57,585 / ₹84,315 / ₹1,40,855.
- 3D finished view (15 Dec): `2026/images/final-3d/final-3d-day.jpg` and `-night.jpg`, from the public spot V, made by `source/make_final3d.py` from the real printed board faces, the real banner prints and the blueprint geometry (make_views.E); figures, trees and angels are simple stand-in shapes. Cave and hill shown as hand-sculpted rock ('crag' texture).
- Step videos (14 Dec): `2026/boards/video/<T#>-Team-#-steps.mp4`, one per team (MP4 1280×720, WhatsApp-friendly): title, cutting rules, boards, then per piece the picture, its parts lit up on each board, the steps (every foam-board piece builds itself in a 3D animation from the real printed parts: houses/tower/guest-room walls in `make_videos.Box`, all other pieces in `source/video_models.py` MODELS), and a check. Made by `source/make_videos.py` after `make_boards.py`; linked on the site's Foam boards page.
- Costs: about ₹1,800 per printed board (board ₹550 + UV print about ₹40/sq ft), ₹2,300 in the all-new tier; get quotes.
- 15 Dec (user: use this method for the cave and the rest, cut cost everywhere): (Hill and cave part SUPERSEDED the same day: see REAL-ROCK CAVE.) ROCK HILL B2 was 4 printed rock walls ('cliff' print: layered limestone with ledges, joints, moss; broken top edge cut as a poly) bent round a 2 × 2 in batten frame with a 12 mm ply top for the guest room; no thermocol, plaster, mesh or PVA. ROCK RIDGE K1 = printed pale cliff front + front end + top, back end and braces from old cardboard. TENT E7 = printed goat-hair foam board + 2 skewers. Rock outcrop N1 = real rocks over old boxes or bricks (no thermocol; it is nearest the visitor, so it stays real). Obsolete rows removed (cork cobbles, clay props, putty, PoP, field thermocol, pale paint). 13 boards (T5-1..3, T2-1..3, T1-1, T4-1..4, S1, S2; make_boards prefers own boards: 12 was possible only with 6 shared boards). `board_parts.OWN_FIRST` packs the hill and ridge panels first. Totals now (reuse / lean / all new, with tools and 10 % contingency): ₹62,865 / ₹88,440 / ₹1,45,255 (were ₹75,185 / ₹1,09,175 / ₹1,73,910).

## Stage now 16 × 8 ft (16 Dec 2026, user)
- Width along the back wall cut 9 → 8 ft. The 1 ft came out of the free back space (upper layer, x 3.5–8) and the gaps by the street and houses; NO piece changed size. Moves in `make_views.E` (`SW = 8.0`): houses, street, ridge, Magi shelf −1 ft; cave/hill centre C = (4.1, 7.4); star HANG (6.8, 1.2); well, census, donkeys, stall, palm, front wall, plaque, herbs, jar, front olive, path re-placed; `check_layout.py` 0 problems.
- Dimensioned layout: `2026/layout/layout-16x8.png` and `.pdf` (drawing + schedule of all 72 pieces: size, place, foam board by team or other work) by `source/make_layout8.py`. 24 pieces foam board, 48 other.
- Rolled out 16 Dec: site positions (`make_site.POS`), lighting plan, 3D view, cave video light marks, team maps, piece and crew texts, prompts, stage refs, E1 step-wall foam panels (3 × 32 in), upper boxes U1/U2 now 4 × 4.5 ft each, skirting and banner rope 24 ft, back banner `2026/banners/back-banner-8x7ft.*` (96 × 84 in). The old 9 ft banner files were deleted.

## Plan review, 16 Dec 2026 (user, team by team)
- Banners (J) moved from Team 3 to the Stage team (Vk, Samuel). Team 3 kept angels F, lights H, star I (user declined dropping the spiral/beads and fewer lights).
- Team 4: chicken mesh + plaster cloth on the hill's FRONT and LEFT faces only (seen from V); back and right are old cardboard. Mesh 20 ft, plaster 2 bags.
- Dropped: the "find 12 details" plaque (old L2; the rope barrier is now L2) and the selfie mirror (block M removed, `_renum` at the end of piece_text / make_pieces / make_site, `object_guide` deletes them). Rope barrier uses borrowed church queue stands (₹0).
- 69 pieces. Totals (reuse / lean / all new): ₹54,340 / ₹77,825 / ₹1,26,225. Block date windows in make_blocks are still the old (past) ones.
- Block A (16 Dec, user): the upper level is a RENTED riser 8 × 4 ft, 1.5 ft high, 6 in off the back wall (wires in the gap); no box building, no plywood step face (E1 foam covers it); hatches A and B are loose cover boxes on the riser, C a loose lid. Lean ₹73,315 total after this.
- Block explainer videos (16 Dec): `2026/boards/video/blocks/<letter>.mp4`, one per block (title, where on the stage with top view + 3D ring, every piece with picture/size/place/materials and FOAM/MAKE/HAVE/RENT, steps with the 3D build animations, "done when"). Made by `source/make_block_videos.py`; linked as "▶ Block video" on each block page of the site.
- Block K (16 Dec, user): Magi shelf DROPPED (no drilling the church wall); the Magi caravan (now K3) stands in the middle of the ridge top (x 7.3–7.9, y 6.3–7.1), far houses either side. 68 pieces; 9 boards. Totals (reuse / lean / all new): ₹51,315 / ₹73,205 / ₹1,20,230.
- Walkthrough 16 Dec, rest of the blocks (user): B, E, N, F, H, J, L kept. C: balsa beams and door dropped (printed), C5 wall texture merged into C3 (paint-pen touch-up step); stair is now C5, inside dressing C6. G: house bases are 3 layers of foam board (no plywood): kit is now 10 boards (T5-4 added). I: 12 spiral angels instead of 30. Pond lights sit in the reeds at the edge (the printed water is not see-through). 67 pieces. Totals (reuse / lean / all new): ₹52,800 / ₹73,865 / ₹1,20,230.


## Trial house (19 Dec 2026)
A separate texture and finish test, not part of the block plan: one complete 1:12 flat-roofed house (24 × 18 × 33 cm: walls, roof, roof room, outside stair, props) cut from ONE 20 × 30 in, 5 mm PVC foam board (sunboard). Files in `2026/test-house/`, numbered 0–5 for sharing with the group (README.txt explains them).
- One matte photo-real print laid out exactly like the cutting plan (`2 - Send to print shop…pdf`, 762 × 508 mm), pasted on sunboard by the print shop. Doors, windows, beams and weathering are printed; only outlines are cut.
- PVC is glossy: matte vinyl only, sand and paint the white edges Limestone, matte medium + sand on the base band, matte spray. Glue with Fevibond or superglue gel (PVA will not hold on PVC).
- Generated by `source/textures.py` (procedural lime plaster, stone patches, wood, mud roof, props) → `source/onesheet.py` (board print) → `source/assemble.py` (48 s assembly video + stills) → `source/assembly_page.py`; `source/testhouse.py` makes the build sheet. Scripts use paths from the original machine.
- It was designed on the older 9 × 16 ft layout at 1:12 on a 5 mm board; the block plan uses 2 mm printed boards. Next: print, build, photograph under church lights, then decide whether this print-and-paste method should be used for the block houses.


## Trial board T0 (19 Dec 2026)
ONE 2 mm, 8 × 4 ft printed foam board to test print, finish and fit before the rest of the kit is ordered. Six COMPLETE kit pieces (same parts, sizes and steps as `board_parts.py`): G4 House 4, G7 well, G10 market stall, E2 sheepfold, E7 shepherds' tent, E8 trough; 40 parts, 76 % of the board. Chosen with `make_boards.best_pack(..., maxbins=1)`; option with more pieces (G5 instead of G4 + E6 + N3, 8 pieces) and two-house option (G4 + G5 + G10 + E7 + E8) also fit.
- Realism layer `source/realism.py` (from the one-board trial house): `pre` after the base texture (lime-plaster relief and stains, plaster fallen off in patches showing the wall's own stone, cracks, rain streaks, dirty base; stone relief, dark joints, moss; wood grain relief, greyed, darker foot; mud and straw on roofs), `post` after the props (soot over doors and windows, contact shadows, beam ends with stain streaks on house fronts, wood grain on shutters, one shared grain). Not yet applied to the full kit: decide after the trial.
- `source/make_trial_board.py` → `2026/trial-board/`: `T0-trial-board-print.pdf` (96 × 48 in, 100 dpi), preview, `parts.tsv`, `T0-trial-board-sheet.pdf` (A3: board, print-shop line, cut/glue, report-back checklist, steps per piece).
- Next: print matte, build, photograph under church lights, report the six checks; then fix textures/sizes and re-run make_boards with realism (wrap tx.render and part_image as make_trial_board does) for the remaining boards.
