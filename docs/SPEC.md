# Stuffie Studio — Product Specification & Implementation Plan

| | |
|---|---|
| **Status** | M0–M3 built, and M4 done as far as it can be on a simulator (see §12). G1 approved 2026-12-24. Still open: G2 (play-test), G3 (art review), listening to the sounds, and the run on a real iPad (§7.4, G4). |
| **Date** | 2026-12-24 |
| **Working title** | Stuffie Studio (repo / Xcode target codename: `Build A Bear`) |
| **Platform** | iPadOS 27.0+, iPad only, SwiftUI + SwiftData, fully offline |
| **Audience for this doc** | (1) a human reviewer approving scope and look, (2) coding agents implementing the work packages in §9 |

**How to read this.** §1–§5 say *what* the game is and how it should look and feel. §6–§8 say *how* it is built. §9 breaks the build into work packages an agent can pick up independently. §11 lists the decisions that still need a human answer — each has a default, so work is not blocked.

Priority tags used throughout: **P0** = required for the first playable release, **P1** = should ship in v1, **P2** = later / nice to have.

---

## 1. Overview

### 1.1 What it is

Stuffie Studio is a cozy, pressure-free iPad game for a young child. She walks into a pretend stuffed-animal workshop, picks a plush friend off the shelf, brings it to life, dresses it in outfits and accessories, gives it a name, and puts it on her own shelf of friends that she can visit and re-dress any time.

There is no score, no timer, no currency, no locked content, and no way to lose. Every item is available from the first launch.

### 1.2 Who it is for

- **Player:** one child, assumed age 4–8, who may not read fluently. Everything must be usable from pictures alone; text is a bonus, never a requirement.
- **Parent:** installs the app, occasionally adjusts sound, and may help type a name.

### 1.3 Goals

1. Picking a friend feels like choosing a real plush from a shop shelf: lots of choice, including several bears.
2. Dressing up is instant and forgiving: one tap puts something on, one tap takes it off, and nothing ever looks broken.
3. Finished friends are kept. She can come back days later, find them on her shelf, mark favorites, and change their outfit.
4. It is safe to hand over: no network, ads, purchases, accounts, links, or data collection.

### 1.4 Non-goals (v1)

- 3D rendering or AR. (Considered and rejected: fitting clothes to 3D bodies is high-risk for little gain at this age.)
- Multiplayer, sharing to social apps, cloud sync, user accounts.
- Earning or unlocking items, shops, coins, daily rewards.
- Mini-games beyond the short workshop steps in §2.
- iPhone layout.

### 1.5 Originality and branding guardrails

This is an **original game in the stuffed-animal dress-up genre**, inspired by the general experience of a make-your-own-plush shop. "Build-A-Bear Workshop" is someone else's trademark, so:

- The home-screen name, in-app title, icon, and all UI text use the working title, never "Build-A-Bear".
- Do not reproduce that brand's logo, store design, color scheme, named characters, or its signature ceremony wording. The workshop steps here (fluff, wish charm, friendship card) are our own take.
- All animals, outfits, and scenes are original designs made for this project.
- `Build A Bear` remains only as the internal repo and target name. Renaming the target is optional and not part of this plan.

---

## 2. Player experience

### 2.1 Core loop

```
            ┌────────────────────────── Home (shop front) ──────────────────────────┐
            │                                                                        │
      Make a Friend                                                             My Friends
            │                                                                        │
   Pick ─► Fluff ─► Wish ─► Dress ─► Name ─► Ta-da! ──── put on shelf ────►   Shelf (gallery)
   (P0)    (P1)     (P1)    (P0)     (P0)    (P0)                                    │
                              ▲                                                 Visit a friend
                              └──────────── Change outfit ◄──────────────────────────┘
```

Until the P1 steps exist, the flow is Pick → Dress → Name → Ta-da.

A row of five picture "stepping stones" at the top of the creation flow shows where she is. A large back arrow is on every screen; going back never loses work.

### 2.2 Screens

Each screen lists its purpose, what is on it, and acceptance criteria (AC) that an implementing agent must demonstrate.

#### S1 — Home (P0)

- Shop-front scene: striped awning, window with a few plush silhouettes, the game title.
- Two very large buttons: **Make a Friend** (plush with a plus) and **My Friends** (shelf icon, with a count badge).
- If an unfinished friend exists, a third card **Keep Going** shows its thumbnail.
- Small gear in a corner opens Settings behind the parent gate (S10).

AC: From a cold launch, either main button is reachable with one tap. With no saved friends, My Friends still opens (to the empty state in S8).

#### S2 — Pick a Friend (P0)

- A wall of wooden shelves, horizontally scrollable, with all 12 animals sitting on them (§3.1). Bears are grouped first.
- Tapping an animal makes it hop off the shelf onto a spotlighted pedestal in the foreground, do a little wiggle, and show its kind ("Honey Bear"). Tapping another swaps them.
- **Pick Me!** button under the pedestal confirms.
- P1: she can also drag an animal from the shelf to the pedestal.

AC: All 12 animals are visible by scrolling. Selecting and confirming an animal creates a draft friend and moves to the next step. Selecting a different animal before confirming replaces the preview without creating extra drafts.

#### S3 — Fluff Station (P1)

- The chosen friend starts floppy and flat (drawn by transforming the normal art; no extra art needed — see §4.7).
- A big round **pump** button. Holding it blows fluff puffs into the friend, which plumps up while a three-zone meter fills: *Soft*, *Cuddly*, *Firm*. Tapping repeatedly also works (each tap adds 10%).
- Once at least *Soft* is reached, **Next** appears. She can stop anywhere; the zone she stops in is saved as the friend's `fluff` level and changes how squishy it is when tapped later.

AC: Reaching each zone is possible by hold and by taps. The saved fluff level visibly changes the tap-squish animation (§4.7).

#### S4 — Wish Charm (P1)

- A tray of six charms (§3.6). She taps or drags one to the friend's tummy; it glows, sinks in, and the friend does a happy hop.
- **Next** is always enabled; skipping means no charm.

AC: The chosen charm is stored and shown later on the friendship card.

#### S5 — Dressing Room (P0, the heart of the game)

Layout (landscape): the friend stands on a round pedestal on the left ~55% of the screen in front of the current place (background). The wardrobe fills the right ~45%. In portrait or a tall window the stage is on top and the wardrobe below (§5.4).

Wardrobe:

- **Category rail** with 11 picture tabs: Outfits, Tops, Bottoms, Dresses & Costumes, Shoes, Hats, Glasses, Necklaces & Scarves, Things to Hold, Wings & Capes, Places.
- **Item grid** of large tiles (3 columns in landscape). Each tile shows the item's picture. Items currently worn show a check badge and a colored ring.
- Tap a tile: put it on. Tap a worn tile: take it off.
- Tapping an **Outfit** puts on every piece of that outfit at once (§3.3); she can then swap individual pieces.
- Tapping a **Place** changes the background.

Stage controls (large round buttons along the stage edge):

- **Undo** (up to 20 steps), **Take everything off** (undoable), **Surprise me** (dice: random complete look), **Done** (check mark).
- Tapping the friend makes it squish and giggle.

Rules for what can be worn together are in §3.2. The game resolves conflicts silently — it never shows an error; the old piece simply comes off.

AC:
- Every item in §3 can be put on and taken off on every animal with no visual gaps, misalignment, or fur poking through clothing.
- Wearing a dress removes top and bottom, and vice versa.
- Undo reverses the last change, including an entire outfit or "take everything off", in one step.
- Leaving the screen any way (Done, back, app backgrounded, app killed) preserves the current look.

#### S6 — Name Your Friend (P0)

- The dressed friend with an empty name tag.
- A text field (max 20 characters, emoji allowed, leading/trailing spaces trimmed) and a big **dice** button that fills in a random cute name from the bundled list (§3.7). Rolling again gives a different name.
- **Done** is always enabled. If the field is empty, a random name is used.

AC: A pre-reader can complete this screen using only the dice and Done.

#### S7 — Ta-da! (P0 simple, P1 full)

- P0: confetti, the friend on the pedestal with its name tag, and one big button **Put on My Shelf**.
- P1: a **Friendship Card** slides in — name, kind of animal, "Made on" date, wish charm, fluff level — plus a **Take a Picture** button (§6.8).

AC: After Put on My Shelf, the friend is no longer a draft, appears first on the shelf, and the app navigates to S8 with the new friend bouncing.

#### S8 — My Friends shelf (P0)

- Rows of wooden shelves; each saved friend is shown as a thumbnail of its current look in front of its place, with a name tag underneath and a **heart** in the corner.
- Tapping the heart toggles favorite (filled/outline) without opening the friend.
- A **hearts only** toggle at the top filters to favorites.
- Order: newest first.
- Empty state: an empty shelf, a dotted plush outline, and an arrow pointing to a **Make a Friend** button.

AC: Friends persist across app relaunch and device restart. Favorite state persists. The shelf scrolls smoothly with 100 saved friends (§6.9).

#### S9 — Visit (P0)

- The friend, large, in its place. Tapping it plays a random reaction (squish, hop, wiggle).
- Buttons: **Change Outfit** (opens S5 on this friend), **Make a Twin** (duplicates it as a new friend and opens S5 on the copy), **Rename** (S6), **heart**, **Take a Picture** (P1), **Say Goodbye** (delete).
- Say Goodbye requires press-and-hold for 2 seconds on a second confirmation button ("Keep" is the big default choice). Deleting is permanent.

AC: Changes made through Change Outfit are reflected on the shelf thumbnail immediately on return. Make a Twin leaves the original untouched.

#### S10 — Settings (P0 minimal)

- Opened by pressing and holding the gear for 3 seconds (parent gate).
- Sound effects on/off, music on/off (P2 when music exists), **Delete all friends** (with typed confirmation), credits/licenses.

---

## 3. Content catalog (v1)

All content is data-driven (§6.4). IDs are lowercase kebab-case, permanent, and never reused, because saved friends refer to them.

### 3.1 Animals (12)

Every animal shares the exact same body pose and proportions (§4.3) so every piece of clothing fits every animal.

| ID | Display name | Look |
|---|---|---|
| `bear-honey` | Honey Bear | Golden tan, cream muzzle and tummy patch. The "classic teddy". |
| `bear-cocoa` | Cocoa Bear | Chocolate brown, tan muzzle, heart-shaped paw pads. |
| `bear-snowy` | Snowy Bear | White polar bear, pale-blue shading, black nose. |
| `bear-panda` | Panda | White with black ears, eye patches, arms, and legs. |
| `bear-cotton-candy` | Cotton Candy Bear | Pastel pink, lilac tummy patch, tiny sparkles on ears. |
| `bunny-clover` | Bunny | Soft grey and white, tall upright ears with pink insides, cotton tail. |
| `kitty-marble` | Kitty | Orange tabby stripes, pointed ears, whiskers, curled tail. |
| `puppy-patch` | Puppy | Cream with a brown eye patch and floppy brown ears. |
| `unicorn-star` | Unicorn | White, pastel rainbow mane and tail, golden horn. |
| `fox-maple` | Fox | Orange, white cheeks and tail tip, dark-brown paws. |
| `koala-gum` | Koala | Grey, big fluffy round ears, large oval nose. |
| `dino-sprout` | Dino | Leaf green, cream belly, orange back spikes, chunky tail. |

### 3.2 Slots and wearing rules

A friend has ten slots. Each slot holds at most one item.

| Slot | Wardrobe tab | Examples |
|---|---|---|
| `head` | Hats | hats, crowns, bows |
| `face` | Glasses | glasses, masks |
| `neck` | Necklaces & Scarves | scarf, necklace, bow tie |
| `top` | Tops | shirts, coats |
| `bottom` | Bottoms | pants, skirts |
| `fullBody` | Dresses & Costumes | dresses, one-piece costumes |
| `feet` | Shoes | shoes, boots, slippers |
| `heldLeft` | Things to Hold | item in the paw on the **screen's** left |
| `heldRight` | Things to Hold | item in the paw on the screen's right |
| `back` | Wings & Capes | wings, capes, backpack |

Rules (implemented once, as a pure function — §6.5):

1. Putting on an item removes whatever was in its slot.
2. `fullBody` and (`top`, `bottom`) are mutually exclusive: putting on a `fullBody` item removes both; putting on a `top` or `bottom` removes the `fullBody` item.
3. An item may declare `blocks: [slot…]` for special cases (the space helmet blocks `face`). Putting it on empties the blocked slots; putting an item into a blocked slot removes the blocker.
4. Applying an outfit puts on each of its pieces using rules 1–3 and leaves all other slots as they were.

### 3.3 Outfits (12 one-tap sets, 51 pieces)

| Outfit ID | Name | Pieces (`item-id` → slot) |
|---|---|---|
| `princess` | Princess | `princess-gown` → fullBody, `tiara` → head, `sparkle-slippers` → feet, `star-wand` → heldRight |
| `superhero` | Superhero | `hero-suit` → fullBody, `hero-mask` → face, `hero-cape` → back, `hero-boots` → feet |
| `pajama-party` | Pajama Party | `pj-top` → top, `pj-bottoms` → bottom, `fuzzy-slippers` → feet, `sleep-cap` → head, `storybook` → heldLeft |
| `ballerina` | Ballerina | `tutu-leotard` → fullBody, `ballet-slippers` → feet, `bun-bow` → head |
| `astronaut` | Astronaut | `space-suit` → fullBody, `space-helmet` → head (blocks face), `moon-boots` → feet, `toy-rocket` → heldRight |
| `rainy-day` | Rainy Day | `raincoat` → top, `jeans` → bottom, `rain-boots` → feet, `rain-hat` → head, `umbrella` → heldLeft |
| `baker` | Baker | `baker-apron` → top, `check-pants` → bottom, `chef-hat` → head, `cupcake` → heldRight |
| `animal-doctor` | Animal Doctor | `doctor-coat` → top, `scrub-pants` → bottom, `stethoscope` → neck, `doctor-bag` → heldLeft |
| `fairy` | Fairy | `petal-dress` → fullBody, `fairy-wings` → back, `flower-crown` → head, `flower-basket` → heldLeft |
| `birthday` | Birthday Party | `party-tee` → top, `tutu-skirt` → bottom, `party-hat` → head, `balloon` → heldLeft |
| `snow-day` | Snow Day | `puffy-coat` → top, `snow-pants` → bottom, `beanie` → head, `scarf` → neck, `snow-boots` → feet |
| `beach-day` | Beach Day | `swimsuit` → fullBody, `sun-hat` → head, `sunglasses` → face, `flip-flops` → feet, `ice-cream` → heldRight |

### 3.4 Mix-and-match extras (22 pieces)

| Slot | Items |
|---|---|
| top | `rainbow-tee`, `striped-tee`, `hoodie` |
| bottom | `leggings`, `polka-skirt`, `shorts` |
| fullBody | `overalls`, `sundress` |
| feet | `sneakers`, `mary-janes` |
| head | `bow-headband`, `baseball-cap`, `crown` |
| face | `round-glasses`, `heart-glasses` |
| neck | `pearl-necklace`, `bandana`, `bow-tie` |
| back | `backpack`, `butterfly-wings` |
| heldLeft | `purse` |
| heldRight | `lollipop` |

**Totals:** 73 wearable items — tops 9, bottoms 9, dresses & costumes 8, shoes 10, hats 13, glasses 4, neck 5, wings & capes 4, things to hold 11.

### 3.5 Places (6 backgrounds)

| ID | Name | Scene |
|---|---|---|
| `workshop` | Workshop | The shop interior: shelves, bunting, warm light. Default. |
| `bedroom` | Bedroom | Cozy bed, fairy lights, window with moon. |
| `garden` | Garden Picnic | Grass, flowers, picnic blanket, blue sky. |
| `castle` | Castle | Pastel castle hall with banners. |
| `beach` | Beach | Sand, sea, striped umbrella. |
| `space` | Space | Starry sky, planets, moon surface. |

### 3.6 Wish charms (6, P1)

`star`, `moon`, `rainbow`, `flower`, `butterfly`, `cloud`.

### 3.7 Random names (bundled list, ≥40)

Seed list: Biscuit, Maple, Pudding, Sprinkles, Clover, Pebble, Waffles, Marshmallow, Button, Peaches, Noodle, Twinkle, Bubbles, Cocoa, Daisy, Fudge, Pickles, Honey, Pumpkin, Snickerdoodle, Mochi, Poppy, Toffee, Jellybean, Muffin, Dumpling, Sunny, Pancake, Cupcake, Pepper, Nibbles, Truffle, Pip, Bean, Cinnamon, Tater Tot, Blossom, Snuggles, Ziggy, Olive.

---

## 4. Art direction

### 4.1 Style in one paragraph

**"Soft toybox."** Flat, rounded vector illustration that reads like felt and plush: chunky shapes, no sharp corners, pastel colors, visible stitching, glossy bead eyes, rosy cheeks. Big head, small body (the head is about 40% of total height). Nothing is outlined in black — outlines are a darker shade of the shape's own color. The world looks like a sunlit wooden toy shop with cream walls and pastel bunting.

### 4.2 Drawing rules (apply to every animal and item)

- **Outline:** 6-unit stroke, round caps and joins, colored as a darker shade of the fill. Never `#000`.
- **Shading:** at most one flat shadow shape and one flat highlight shape per form. No airbrushing.
- **Stitching:** dashed stroke (width 3, dash 10, gap 8) in the shade color, used sparingly — tummy seam, paw pads, hems.
- **Eyes:** dark-brown (`#3B2A20`) glossy ovals with two white highlights. **Cheeks:** pink circles at 40% opacity.
- **Patterns on fabric:** simple and large — polka dots, stripes, stars, gingham.
- **Expression:** every animal has the same gentle closed-mouth smile.

### 4.3 The rig (the single most important art constraint)

All plush art is drawn on one shared artboard so that layers stack with **no per-item positioning**: every animal layer and every item layer is a full-artboard image, and the app composites them by simply stacking them in z-order (§4.4).

- **Artboard:** `viewBox="0 0 1000 1500"`, origin top-left. Aspect ratio 2:3.
- **Pose:** standing, facing front, arms angled slightly out from the body, feet forward. Perfectly symmetrical about x = 500.

Nominal landmarks (the canonical version is `docs/art/rig.svg`, produced in WP-03 and frozen at review gate G1):

| Landmark | Coordinates |
|---|---|
| Head | ellipse center (500, 480), rx 270, ry 245 → spans y 235–725 |
| Crown point (where hats sit) | (500, 235) |
| Headwear zone | y 40–330 |
| Eye line / eye centers | y 465; (405, 465) and (595, 465) |
| Nose / muzzle center | (500, 535) / (500, 560) |
| Neck line | y 715 (head overlaps the top of the torso) |
| Torso | ellipse center (500, 930), rx 215, ry 245 → spans y 685–1175 |
| Shoulders | (345, 800) and (655, 800) |
| Arms | 120-wide capsules from each shoulder to the paw centers |
| Paw centers (held items attach here) | (215, 1010) and (785, 1010), radius 62 |
| Waist / hip line | y 990 / y 1100 |
| Legs | 140-wide capsules, (415, 1120) → (400, 1330) and mirrored |
| Feet | ellipses center (395, 1355) and (605, 1355), rx 105, ry 62 |
| Ground line | y 1420 |
| Tail zone | x 690–840, y 1040–1210, drawn behind the body |

Rules that follow from the rig:

1. **Every animal uses the identical head ellipse, torso, arms, legs, and feet silhouettes.** Animals differ only in color, markings, ears, muzzle, tail, and extras (horn, mane, spikes). This is what guarantees that hats, glasses, and clothes fit everyone.
2. **Clothing is species-agnostic.** It is drawn only against the shared body template and must overlap the body silhouette by at least 8 units on every covered edge so no fur shows through.
3. **Headwear sits in the headwear zone** and keeps its crown ≤ 340 units wide so it fits between side-mounted ears. Brims may be wider.
4. Nothing may extend outside the artboard.

### 4.4 Layers and z-order

Each animal is delivered as up to four layers; each item as one or more layers, each assigned to a named **band**. The app stacks bands in this fixed order, back to front:

| Order | Band | Contents |
|---|---|---|
| 10 | `back` | items in the back slot: wings, cape, backpack |
| 20 | `animalBack` | tail, back spikes, back of mane |
| 30 | `animalBody` | torso, arms, legs, feet |
| 40 | `feet` | shoes, boots |
| 50 | `bottom` | pants, skirts |
| 60 | `top` | shirts, coats |
| 70 | `fullBody` | dresses, costumes |
| 80 | `neck` | scarves, necklaces, cape clasps |
| 90 | `animalHead` | head, face, ears |
| 100 | `face` | glasses, masks |
| 110 | `head` | hats, crowns, bows, hoods |
| 120 | `animalFront` | optional: anything that must show in front of headwear — the unicorn's horn, the bunny's upright ears |
| 130 | `held` | items held in either paw |

Notes:

- The head sits **above** torso clothing so collars and scarves tuck under the chin naturally.
- An item may contribute to more than one band. Example: `hero-cape` has a cape layer in `back` and a clasp layer in `neck`; `hoodie` may add a hood layer in `head`.
- The place (background) and a soft ground shadow drawn in code sit behind everything and are not part of the plush composite.

### 4.5 Asset format and naming

- **Format:** SVG, stored in the asset catalog as single-scale vector image sets with *Preserve Vector Data* on. (Verified on iPadOS 27.3 in WP-01 — see §12.)
- **How art is made:** the SVGs **and the catalog JSON** are **generated by `Tools/art/make_art.py`**, not written by hand. Each animal, item and place is a small Python function in `Tools/art/content/` built from the shared rig (`Tools/art/rig.py`) and drawing helpers (`Tools/art/svgkit.py`, `Tools/art/plush.py`). The generator is the source of truth: change the function and re-run it; never hand-edit an SVG in the asset catalog. See §12.3.
- **Allowed SVG subset** (keeps Apple's renderer happy and files reviewable): `svg`, `g`, `path`, `rect`, `circle`, `ellipse`, `line`, `polyline`, `polygon`, `linearGradient`, `radialGradient`, `stop`, `defs`, plain presentation attributes, `transform`. **Not allowed:** `filter`, `mask`, `clipPath`, `pattern`, `text`, `image`, `use`, `style` blocks / CSS classes, blend modes, embedded fonts or rasters.
- **Naming:**
  - Animals: `animal-<id>-back`, `animal-<id>-body`, `animal-<id>-head`, `animal-<id>-front` (back and front optional)
  - Items: `item-<id>` for a single layer; `item-<id>-<part>` for multi-layer items
  - Places: `place-<id>` (artboard `0 0 1600 1200`, important content inside the central 1000×1000 so it survives aspect-fill cropping)
  - Charms: `charm-<id>` (artboard `0 0 200 200`)
  - UI icons: `ui-<name>`
- Catalog JSON names its assets explicitly (§6.4); nothing is inferred from file names at runtime.

### 4.6 Color and type

UI palette (define as named colors in the asset catalog, `Colors/`):

| Token | Hex | Use |
|---|---|---|
| `cream` | `#FFF6E9` | app background, cards |
| `peach` | `#FFD9C0` | secondary surfaces |
| `bubblegum` | `#FF8FB1` | primary buttons, selection ring |
| `berry` | `#D94F82` | pressed state, hearts |
| `sky` | `#9ED8F5` | accents |
| `mint` | `#A8E6CF` | success, Done |
| `lavender` | `#C9B6F2` | accents |
| `sunshine` | `#FFD76A` | stars, highlights |
| `cocoa` | `#5B3A29` | all text and icon strokes |
| `woodLight` / `woodDark` | `#E8C39E` / `#C99A6B` | shelves, pedestal |

Fur palettes (base / shade / light):

| Animal | Colors |
|---|---|
| Honey Bear | `#E2A85C` / `#C4873D` / `#F6DDB0` |
| Cocoa Bear | `#8B5A3C` / `#6E4329` / `#D9B08C` |
| Snowy Bear | `#F7F9FC` / `#D5E3F0` / `#FFFFFF` |
| Panda | `#FAFAFA` / `#E3E6EA` with `#3A3A44` patches |
| Cotton Candy Bear | `#F9B7D0` / `#E88DB3` / `#E3D4FA` |
| Bunny | `#D9D3CC` / `#B9B0A6` / `#FFFFFF`, inner ear `#F7B6C2` |
| Kitty | `#F4A64A` / `#D9812A` / `#FFF1DC` |
| Puppy | `#F2E2C4` / `#D9C29A`, patch and ears `#A9714B` |
| Unicorn | `#FFFFFF` / `#E6E0F5`; mane `#FF9EC4` `#FFD76A` `#9ED8F5` `#C9B6F2`; horn `#F5C84B` |
| Fox | `#EE7B30` / `#C95E1C` / `#FFFFFF`, paws `#4A3228` |
| Koala | `#A9B0B8` / `#868E97` / `#EDEFF2`, nose `#3D3D45` |
| Dino | `#7CCB7A` / `#57A85A`, belly `#F7E7A6`, spikes `#FF9E57` |

**Type:** the system rounded design (`.fontDesign(.rounded)`), heavy weights, `cocoa` color. No custom fonts. The app is locked to light appearance.

### 4.7 Motion

| Moment | Animation |
|---|---|
| Idle | "breathing": vertical scale 1.0 → 1.012, 2.4 s ease-in-out loop, anchored at the feet |
| Tap on friend | squish: x-scale 1.08 / y-scale 0.92, spring back (response 0.35, damping 0.45). Amplitude ×1.3 for Soft fluff, ×1.0 Cuddly, ×0.7 Firm |
| Put item on | the item's layers pop in (scale 0.6 → 1.0, spring) with ~8 sparkle particles |
| Take item off | scale down and fade, 0.15 s |
| Pick animal | hop: 40 pt up with a bounce, then a ±4° wiggle |
| Unfluffed look (S3) | whole composite at x-scale 0.55, rotated −6°, 15% desaturated; interpolates to normal as the meter fills |
| Ta-da | confetti, ~120 pieces over 2.5 s |
| Screen change | 0.35 s slide with cross-fade |

With **Reduce Motion** on: no particles, no loops; pops and slides become cross-fades.

### 4.8 Sound (P1)

Short, soft, toy-like effects. No speech, no music in v1. Cues: `tap`, `equip`, `unequip`, `pop` (animal chosen), `fluff` (loopable), `sparkle` (charm), `tada`, `giggle` (squish), `shutter`.

Audio files must be CC0 or generated for this project; record each file's source and license in `docs/art/CREDITS.md`. A missing sound file must never crash or block — the cue is silently skipped.

---

## 5. Interaction rules for a young child

### 5.1 Principles

1. **Picture first.** Every control has an icon. Labels are short and optional to understanding.
2. **Big targets.** Minimum 64×64 pt for any control; primary buttons at least 88 pt tall; item tiles at least 110×110 pt.
3. **No dead ends, no errors.** Never show an alert that requires reading. Conflicts resolve automatically (§3.2).
4. **Nothing is lost.** Everything autosaves (§6.6). The only destructive action is Say Goodbye, which is deliberately slow.
5. **Messy hands.** Ignore extra simultaneous touches; a resting palm must not trigger actions or block taps elsewhere.
6. **No waiting.** No loading screens after launch. Any tap gives visible feedback within 100 ms.

### 5.2 Safety and privacy

- No network access of any kind; no third-party SDKs; no analytics; no ads; no purchases; no external links.
- The only personal data is what she types as a name, stored on the device.
- The only permission ever requested is add-only Photos access, when Take a Picture is first used (P1).
- Tip for the parent, shown in Settings: use Guided Access to keep her inside the app.

### 5.3 Accessibility

- VoiceOver: every tile and button has a label; worn items add the trait/value "wearing". The plush view exposes one combined label, e.g. "Biscuit the Honey Bear, wearing raincoat, rain boots, and rain hat".
- All text scales with Dynamic Type up to the point layouts allow; layouts must not clip at the largest standard size.
- Selection is never shown by color alone (ring **and** check badge).
- Respect Reduce Motion (§4.7).

### 5.4 Layout and windowing

- iPad only. Support all four orientations and arbitrary window sizes — current iPadOS lets apps be resized freely and the old "requires full screen" opt-out is being retired, so **do not rely on locking orientation or on a fixed screen size**.
- Choose layout from the container's shape, not from device orientation or size class: wide container → stage beside wardrobe; tall container → stage above wardrobe.
- Must be fully usable down to 500 pt on the short side. Below that, scale content down rather than reflowing.
- The plush composite always keeps its 2:3 aspect ratio and is never cropped.

---

## 6. Technical architecture

### 6.1 Project facts (verified against the repo on 2026-12-24)

- Xcode 27.3; deployment target iOS 27.0 (lowered from the template's 27.3 on 2026-12-24 — see §12.9); Swift language mode 5 with `SWIFT_DEFAULT_ACTOR_ISOLATION = MainActor` and approachable concurrency on the app target.
- Bundle ID `com.github.jkratz55.Build-A-Bear`; targets `Build A Bear`, `Build A BearTests` (Swift Testing), `Build A BearUITests`.
- The project file is the new folder-based format (`Build A Bear.xcodeproj/project.xcproj`): **every file placed under `Build A Bear/` automatically belongs to the app target.** Agents add files by creating them in the right folder and should not need to edit the project file except for build settings.
- The app currently contains only the SwiftData template (`Item.swift`, `ContentView.swift`), to be removed in WP-01.

### 6.2 Technology choices

| Concern | Choice | Why |
|---|---|---|
| UI | SwiftUI | Whole app is layered images, grids, and springs — SwiftUI's strengths. |
| State | Observation (`@Observable`) | Simple, no view-model boilerplate. |
| Persistence | SwiftData | Already in the template; one small model. |
| Rendering | Stacked vector images in a `ZStack` | The rig (§4.3) makes compositing trivial. No game engine needed. |
| Particles | `TimelineView` + `Canvas` | Avoids a SpriteKit dependency for confetti and sparkles. |
| Audio | AVFoundation (`AVAudioPlayer`), `.ambient` session | Mixes with other audio, respects mute. |
| Dependencies | **None** | No packages. Everything is first-party. |

Agents should confirm current API names with Apple documentation search before use, and must not use deprecated APIs.

### 6.3 Source layout

```
Build A Bear/
  App/             App entry, AppRouter, RootView
  Domain/          Pure value types and rules (no SwiftUI, no SwiftData)
  Catalog/         Catalog model, loader, validator
  Persistence/     SavedFriend model, FriendStore, thumbnail rendering
  Rendering/       PlushieView, PlushieStage, ItemThumbnail, ThumbnailCache
  DesignSystem/    Theme, BigButton, Tile, shelves, Confetti, Sparkles
  Features/
    Home/  Chooser/  Fluff/  Charm/  DressingRoom/  Naming/  Reveal/
    Shelf/  Visit/  Settings/  Debug/
  Services/        SoundPlayer, PhotoExporter, AppSettings
  Resources/
    Catalog/       animals/  items/  outfits/  places/  charms.json  names.json
    Sounds/
  Assets.xcassets/ Animals/  Items/  Places/  Charms/  UI/  Colors/
Build A BearTests/
Build A BearUITests/
Tools/art/         make_art.py, rig.py, svgkit.py, plush.py, content/ (one module per art batch)
docs/              SPEC.md (this file), art/rig.svg, art/CREDITS.md
```

`docs/` is outside the target folders on purpose so nothing in it is bundled.

### 6.4 Catalog (bundled content data)

One small JSON file per entity, so parallel content work never collides (the `// filename` comments in the examples below are illustrative; real files contain no comments):

- `Resources/Catalog/animals/<id>.animal.json`
- `Resources/Catalog/items/<id>.item.json`
- `Resources/Catalog/outfits/<id>.outfit.json`
- `Resources/Catalog/places/<id>.place.json`
- `Resources/Catalog/charms.json`, `Resources/Catalog/names.json`

The loader finds files by **suffix**, walking the whole bundle recursively, so it works whether the build flattens resource folders or preserves them (WP-01 records which it is).

```json
// bear-honey.animal.json
{
  "id": "bear-honey",
  "name": "Honey Bear",
  "sortOrder": 10,
  "layers": {
    "back": "animal-bear-honey-back",
    "body": "animal-bear-honey-body",
    "head": "animal-bear-honey-head",
    "front": null
  }
}
```

```json
// hero-cape.item.json
{
  "id": "hero-cape",
  "name": "Hero Cape",
  "slot": "back",
  "sortOrder": 20,
  "layers": [
    { "asset": "item-hero-cape-back",  "band": "back" },
    { "asset": "item-hero-cape-clasp", "band": "neck" }
  ],
  "blocks": [],
  "thumbnailCrop": null
}
```

```json
// superhero.outfit.json
{ "id": "superhero", "name": "Superhero", "sortOrder": 20,
  "items": ["hero-suit", "hero-mask", "hero-cape", "hero-boots"] }
```

```json
// castle.place.json
{ "id": "castle", "name": "Castle", "sortOrder": 40, "asset": "place-castle" }
```

Field notes:

- `layers[].band` defaults to the band matching the item's slot (`heldLeft`/`heldRight` → `held`).
- `thumbnailCrop` is `[x, y, width, height]` in artboard units; when null the slot default is used (defined in code: e.g. `head` → `[250, 20, 500, 400]`, `feet` → `[250, 1230, 500, 220]`, `fullBody` → `[200, 660, 600, 760]`).
- An item's wardrobe tab is derived from its slot (§3.2).

**Catalog validation** runs in unit tests and, in DEBUG builds, at launch (assertion failure with a readable message). It checks: IDs unique per type; every referenced asset exists; every outfit item exists; no outfit has two items in one slot or breaks the `fullBody` rule; every band name is valid; `sortOrder` present. In release builds invalid entries are skipped and logged, never fatal.

### 6.5 Domain model (pure Swift, unit-tested)

```swift
enum Slot: String, Codable, CaseIterable {
    case head, face, neck, top, bottom, fullBody, feet, heldLeft, heldRight, back
}

enum Band: Int, Codable {            // z-order, see §4.4
    case back = 10, animalBack = 20, animalBody = 30, feet = 40, bottom = 50,
         top = 60, fullBody = 70, neck = 80, animalHead = 90, face = 100,
         head = 110, animalFront = 120, held = 130
}

enum FluffLevel: String, Codable { case soft, cuddly, firm }

/// Everything needed to draw a friend. Small, Codable, Equatable.
struct PlushieDesign: Codable, Equatable {
    var schemaVersion = 1
    var animalID: String
    var equipped: [String: String] = [:]   // Slot.rawValue → item ID
    var placeID: String = "workshop"
    var charmID: String?
    var fluff: FluffLevel = .cuddly
}

enum Wardrobe {                       // all functions pure
    static func putOn(_ item: WardrobeItem, in design: PlushieDesign, catalog: Catalog) -> PlushieDesign
    static func takeOff(_ slot: Slot, in design: PlushieDesign) -> PlushieDesign
    static func toggle(_ item: WardrobeItem, in design: PlushieDesign, catalog: Catalog) -> PlushieDesign
    static func apply(_ outfit: Outfit, to design: PlushieDesign, catalog: Catalog) -> PlushieDesign
    static func clear(_ design: PlushieDesign) -> PlushieDesign
    static func surprise(for design: PlushieDesign, catalog: Catalog,
                         using rng: inout some RandomNumberGenerator) -> PlushieDesign
}

struct ResolvedLayer: Identifiable, Equatable { let id: String; let asset: String; let band: Band }

enum LayerResolver {
    /// Sorted back-to-front. Unknown animal or item IDs are skipped, never fatal.
    static func layers(for design: PlushieDesign, catalog: Catalog) -> [ResolvedLayer]
}
```

- `equipped` uses string keys so it encodes as a plain JSON object and tolerates future slots.
- `surprise` picks either a random outfit or a random item for each slot group (never both `fullBody` and `top`/`bottom`), plus a random place.
- Because the app target defaults to main-actor isolation and the test target does not, annotate test suites `@MainActor` (or mark Domain types `nonisolated`) — decide once in WP-02 and apply consistently.

### 6.6 Persistence

```swift
@Model final class SavedFriend {
    @Attribute(.unique) var id: UUID
    var name: String
    var designJSON: Data                 // JSON-encoded PlushieDesign
    var isFavorite: Bool
    var isDraft: Bool
    var createdAt: Date                  // "Made on" date
    var updatedAt: Date
    @Attribute(.externalStorage) var thumbnailPNG: Data?
}
```

- `design` is exposed as a computed property that decodes/encodes `designJSON`. Storing the design as one JSON blob keeps schema migration trivial; evolve it with `schemaVersion`.
- `FriendStore` (main-actor, wraps `ModelContext`) is the only type that touches SwiftData: `createDraft(animalID:)`, `update(_:design:)`, `rename`, `finish` (draft → saved), `toggleFavorite`, `duplicate`, `delete`, `deleteAll`, plus fetches for the shelf and the current draft.
- **Autosave:** every design change is written through immediately and saved (debounced 0.5 s; flushed when the scene goes inactive). There is no "discard changes".
- **Drafts:** at most one. Starting a new friend deletes any existing draft at the moment the new animal is confirmed. A draft with no changes for 30 days is deleted at launch.
- **Thumbnails:** regenerated with `ImageRenderer` (friend + place, 600×800 px PNG) whenever a design editing session ends, and stored in `thumbnailPNG`. The shelf displays only these bitmaps.
- **Missing content:** if a saved design refers to an unknown item or place it is skipped/defaulted. If the animal is unknown, the friend is shown as Honey Bear with a log entry. Never crash on old data.
- Failure to open the store must not `fatalError` in release: fall back to an in-memory store and show a gentle picture-only "something went wrong" card for the parent in Settings.

### 6.7 App state and navigation

- `AppRouter` (`@Observable`) owns a typed path for a single `NavigationStack` with the system bar hidden; screens draw their own back button.

  ```swift
  enum Route: Hashable {
      case chooser
      case fluff(UUID), charm(UUID), dressing(UUID), naming(UUID), reveal(UUID)
      case shelf, visit(UUID), settings
  }
  ```

- `WorkshopSession` (`@Observable`, main actor) is created per editing session with a `SavedFriend`. It holds the current `PlushieDesign` and the undo stack (max 20), exposes `toggle(item)`, `apply(outfit)`, `setPlace`, `clear`, `surprise`, `undo`, and writes through to `FriendStore`. Views never mutate SwiftData objects directly.
- `Catalog`, `FriendStore`, `AppRouter`, `SoundPlayer`, and `AppSettings` are created once in the App and injected through the SwiftUI environment. Previews and tests use an in-memory store and a small fixture catalog.

### 6.8 Rendering and services

- **`PlushieView(design:)`** — resolves layers and draws them in a `ZStack`, each `Image(asset).resizable()` filling the same 2:3 frame. Layers are keyed by `ResolvedLayer.id` so SwiftUI animates insertions and removals (§4.7). This is the only place the plush is composited; stage, thumbnails, shelf rendering, and photo export all reuse it.
- **`PlushieStage`** — place background (aspect-fill), ground shadow, pedestal, `PlushieView`, idle and tap animations.
- **`ItemThumbnail`** — draws an item's own layers cropped to its thumbnail rect on a soft tile. Rendered once per item to a bitmap and kept in `ThumbnailCache` (`NSCache`). Outfit tiles composite all pieces of the outfit, uncropped, with no animal.
- **`SoundPlayer`** — `play(_ cue:)`; preloads players; honors the sound setting; silent no-op for missing files.
- **`PhotoExporter` (P1)** — renders stage + name tag at 2048×1536 with `ImageRenderer` and saves with add-only Photos permission. Requires an `NSPhotoLibraryAddUsageDescription` string set through an `INFOPLIST_KEY_…` build setting (the Info.plist is generated). If permission is denied, show a picture-based hint and do nothing else.
- **`AppSettings`** — `soundEnabled`, backed by `UserDefaults`.

### 6.9 Performance budgets

- Cold launch to interactive Home: under 1.5 s on the oldest iPad that runs iPadOS 27.
- Putting on an item: visual response within one frame of the tap; 60 fps throughout the pop animation.
- Dressing Room memory: under 300 MB.
- Shelf with 100 friends: smooth scrolling (lazy grid, bitmap thumbnails only).
- If stacked vector layers prove too slow, the contingency is to rasterize each layer once at stage size into `ThumbnailCache` and draw bitmaps; `PlushieView`'s interface does not change.

### 6.10 Build settings to change (WP-01)

- `TARGETED_DEVICE_FAMILY = 2` on all three targets (iPad only).
- `INFOPLIST_KEY_CFBundleDisplayName = "Stuffie Studio"`.
- Keep all four iPad orientations.
- Light appearance only (`.preferredColorScheme(.light)` at the root).
- Do not change the bundle IDs or team. The deployment target is iOS 27.0 on all three targets; do not raise it without a reason.

---

## 7. Testing and verification

### 7.1 Unit tests (Swift Testing, `Build A BearTests`)

| Area | Must cover |
|---|---|
| `Wardrobe` | each rule in §3.2, including both directions of the `fullBody` rule and `blocks`; outfit application leaves other slots alone; `clear`; `surprise` never produces an invalid combination (run 1,000 seeded iterations) |
| `LayerResolver` | band ordering; multi-layer items; optional animal layers; unknown IDs skipped |
| Catalog | the real bundled catalog passes the validator; the loader rejects each kind of malformed fixture |
| `PlushieDesign` | JSON round-trip; decoding tolerates unknown slots and missing optional fields |
| `FriendStore` | create draft → edit → finish → fetch; favorite; duplicate is independent; delete; single-draft rule; all with an in-memory container |
| `WorkshopSession` | undo restores exact previous design; undo depth cap |

### 7.2 UI tests (`Build A BearUITests`)

One golden-path test, launched with a `-uiTesting` argument that uses an in-memory store and disables animations: Home → Make a Friend → pick Honey Bear → apply Rainy Day outfit → Done → dice name → Done → Put on My Shelf → friend is on the shelf → open it → heart it → Change Outfit → take off hat → back → relaunch-equivalent reload → state persisted → Say Goodbye → shelf empty.

Every interactive element gets a stable accessibility identifier: `home.make`, `home.friends`, `chooser.animal.<id>`, `chooser.pick`, `wardrobe.tab.<category>`, `wardrobe.item.<id>`, `wardrobe.outfit.<id>`, `stage.undo`, `stage.clear`, `stage.surprise`, `stage.done`, `naming.field`, `naming.dice`, `naming.done`, `reveal.save`, `shelf.friend.<index>`, `shelf.heart.<index>`, `visit.<action>`.

### 7.3 Art verification

A DEBUG-only **Contact Sheet** screen (`Features/Debug/`) renders a grid of every animal × every outfit, plus every single item on Honey Bear, using the real `PlushieView`. Agents verify art by rendering this screen (Xcode preview or simulator screenshot) and inspecting it; a human reviews the same sheet at the art gates. It is reachable from Settings in DEBUG builds only.

### 7.4 Manual check before calling v1 done

On a real iPad, with the actual player if possible: complete the loop without adult help; rotate mid-flow; resize the window; kill the app mid-dressing and confirm nothing is lost; create 30 friends; turn on VoiceOver and Reduce Motion once each.

---

## 8. Definition of done for v1

1. All P0 and P1 items in §2 work as specified with all content in §3.
2. All acceptance criteria in §2.2 pass; unit and UI tests in §7 pass; the build has no warnings.
3. The contact sheet shows no clipping, gaps, or fur showing through on any animal × outfit combination.
4. No network entitlement or usage; only the Photos add-only usage string is present.
5. Nothing in the app, icon, or metadata uses third-party brand names, logos, or characters (§1.5).

---

## 9. Implementation plan

### 9.1 Milestones and gates

| Milestone | Outcome | Human gate at the end |
|---|---|---|
| **M0 Foundation** | Clean project, domain logic, one fully drawn animal, compositing proven | **G1 — approve the art style and rig** using Honey Bear plus one placeholder item per slot. All later art copies this. |
| **M1 Core loop** | Pick → Dress → Name → Ta-da → Shelf → Visit playable with M0 art | **G2 — play-test** the flow |
| **M2 Content** | All 12 animals, 73 items, 6 places | **G3 — art review** on the contact sheet |
| **M3 Workshop magic** | Fluff, Wish Charm, Friendship Card, photos, sound, motion polish, settings | — |
| **M4 Hardening** | Accessibility, UI test, performance, device pass | **G4 — hand it to the player** |

M1 and M2 can run in parallel once G1 passes. Within M1 and M2, packages marked ∥ can run in parallel with each other.

### 9.2 Work packages

Each package lists what it owns. A package may create and edit files only inside its owned paths, plus additions (not rewrites) to shared files where noted.

**M0 — sequential**

| WP | Scope | Owns | Done when |
|---|---|---|---|
| **WP-01 Project setup** | Remove template code; apply §6.10; create the folder skeleton in §6.3; add color tokens and `Theme`; empty `RootView`. **Spikes:** (a) add a test SVG to the asset catalog and confirm it renders crisply at several sizes on the iPadOS 27 simulator, trying each element in the allowed subset; (b) confirm how nested resource folders are bundled. Record both results in an "Implementation notes" section appended to this file. | `App/`, `DesignSystem/Theme.swift`, `Assets.xcassets/Colors/`, build settings | App builds and launches to a cream screen with the title; spike results written down; if SVG fails, the chosen fallback format is stated |
| **WP-02 Domain + catalog** | Everything in §6.4–§6.5 with tests; fixture catalog for tests and previews | `Domain/`, `Catalog/`, matching tests | §7.1 rows for Wardrobe, LayerResolver, Catalog, PlushieDesign pass |
| **WP-03 Rig + first art + compositor** | `docs/art/rig.svg` (landmarks from §4.3 drawn as guides) and a shared body template; full art for `bear-honey`; one finished item per slot (`rainbow-tee`, `leggings`, `sundress`, `sneakers`, `baseball-cap`, `round-glasses`, `bandana`, `backpack`, `purse`, `lollipop` — all from §3.4) and the `workshop` place, with their catalog JSON; `PlushieView`, `PlushieStage`, `ItemThumbnail`, `ThumbnailCache`; the DEBUG contact sheet | `docs/art/`, `Rendering/`, `Features/Debug/`, the listed assets and JSON | Contact sheet renders Honey Bear wearing each item correctly → **G1** |

**M1 — after M0**

| WP | Scope | Owns | Depends on |
|---|---|---|---|
| **WP-10 Persistence** ∥ | §6.6 complete with tests, including thumbnail rendering | `Persistence/` | WP-02, WP-03 |
| **WP-11 Shell + design system** ∥ | `AppRouter`, `RootView`, environment wiring, `BigButton`, `Tile`, shelf and pedestal visuals, back button, step indicator; Home (S1) | `App/`, `DesignSystem/` (except `Confetti` and `Sparkles`), `Features/Home/` | WP-01 |
| **WP-12 Chooser** ∥ | S2 | `Features/Chooser/` | WP-10, WP-11 |
| **WP-13 Dressing Room** ∥ | S5 and `WorkshopSession`, adaptive layout per §5.4 | `Features/DressingRoom/` | WP-10, WP-11 |
| **WP-14 Naming + Ta-da** ∥ | S6, S7 (P0 version), `Confetti` | `Features/Naming/`, `Features/Reveal/`, `DesignSystem/Confetti.swift` | WP-10, WP-11 |
| **WP-15 Shelf + Visit** ∥ | S8, S9 | `Features/Shelf/`, `Features/Visit/` | WP-10, WP-11 |

**M2 — after G1; all parallel, each owns only its own new module in `Tools/art/content/`, the assets that module generates, and its own JSON files**

| WP | Content |
|---|---|
| **WP-20 Bears** | `bear-cocoa`, `bear-snowy`, `bear-panda`, `bear-cotton-candy` |
| **WP-21 Friends A** | `bunny-clover`, `kitty-marble`, `puppy-patch`, `koala-gum` |
| **WP-22 Friends B** | `unicorn-star`, `fox-maple`, `dino-sprout` |
| **WP-23 Outfits A** | Princess, Superhero, Pajama Party, Ballerina (all pieces + outfit JSON) |
| **WP-24 Outfits B** | Astronaut, Rainy Day, Baker, Animal Doctor |
| **WP-25 Outfits C** | Fairy, Birthday Party, Snow Day, Beach Day |
| **WP-26 Extras** | The remaining items in §3.4 not already made in WP-03 |
| **WP-27 Places + UI art** | Five remaining places, six charms, wardrobe tab icons, Home shop-front art, app icon |

Done for every M2 package: art is added as a new module in `Tools/art/content/` (not by editing another package's module) and generated with `make_art.py`; assets follow §4.2–§4.5; catalog JSON added; catalog validation test passes; the package's rows on the contact sheet look correct on **all animals available at the time**; a screenshot of those rows is included in the hand-back.

**M3 — after G2**

| WP | Scope | Owns |
|---|---|---|
| **WP-30 Fluff Station** ∥ | S3 | `Features/Fluff/` |
| **WP-31 Wish Charm** ∥ | S4 | `Features/Charm/` |
| **WP-32 Friendship Card + photos** ∥ | S7 P1, `PhotoExporter`, Take a Picture on S9 | `Features/Reveal/` (card), `Services/PhotoExporter.swift` |
| **WP-33 Sound** ∥ | `SoundPlayer`, source or generate the cues in §4.8, wire cues into screens (small additive edits in each feature) | `Services/SoundPlayer.swift`, `Resources/Sounds/`, `docs/art/CREDITS.md` |
| **WP-34 Motion polish** | Everything in §4.7 not yet present, `Sparkles`, Reduce Motion variants, drag-to-pedestal on S2 | `DesignSystem/Sparkles.swift`, additive edits |
| **WP-35 Settings** ∥ | S10, parent gate, `AppSettings` | `Features/Settings/`, `Services/AppSettings.swift` |

**M4 — sequential**

| WP | Scope |
|---|---|
| **WP-40 Accessibility pass** | §5.3 across all screens |
| **WP-41 UI golden path** | §7.2 |
| **WP-42 Performance + device pass** | Measure §6.9 budgets on device; apply the rasterization contingency if needed; run §7.4 |

### 9.3 Rules for implementing agents

1. Read this whole document first. If something here is ambiguous or seems wrong, stop and raise it rather than guessing — especially anything touching the rig (§4.3) or saved-data format (§6.5–§6.6), because those are expensive to change later.
2. Stay inside your package's owned paths. Shared files (`RootView`, `Route`, `Theme`) may be extended, not reorganized.
3. No third-party dependencies. No network code. No new permissions beyond §6.8.
4. Check Apple's current documentation for any API you have not verified against iOS 27; do not use deprecated APIs.
5. Every new view has a `#Preview` using the fixture catalog and an in-memory store.
6. Before handing back: the app builds with no new warnings, all tests pass, and you have looked at your work running (preview render or simulator screenshot) — include the screenshots and a short note of anything unfinished.
7. Content IDs in §3 are fixed. Do not rename them.
8. Follow §1.5: nothing that imitates an existing brand's name, logo, characters, or store design.

---

## 10. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Agent-drawn SVG art is not charming enough | The game lives or dies on cuteness | Gate G1 on a single animal before any volume work; tight style rules (§4.2); contact-sheet review at G3. Fallback: the same rig and layer scheme accepts PNG layers from an illustrator or image generator with no code changes. |
| Asset-catalog SVG rendering differs from browsers | Art looks wrong on device | Conservative SVG subset (§4.5); spike in WP-01; verify only through the app's own renderer (§7.3) |
| Headwear looks odd on unusual heads | Bunny, unicorn, koala | Shared head ellipse; `animalFront` band; contact sheet covers every animal × every hat |
| Stacked vectors too slow | Janky dressing | Budget and contingency in §6.9 |
| Child deletes a favorite by accident | Tears | Hold-to-confirm with "Keep" as default (S9); option to move delete behind the parent gate (§11 Q4) |
| Scope creep in content | Never ships | Catalog is data-driven; ship with fewer outfits if needed — the code does not care how many exist |

---

## 11. Decisions for the reviewer

Each has a default so implementation can start; changing one later is cheap unless noted.

| # | Question | Default in this spec |
|---|---|---|
| Q1 | How old is the player, and can she read? | Age 4–8, pre-reader friendly: pictures first, labels optional |
| Q2 | App name? | "Stuffie Studio" (working title; pick anything that is not an existing brand) |
| Q3 | iPad only? | Yes |
| Q4 | Can she delete friends herself? | Yes, with a 2-second hold. Alternative: only inside the parent-gated Settings |
| Q5 | Must-have animals, colors, or outfits? | The lists in §3. Swap any entry before G1; **animal additions after G1 are easy, rig changes are not** |
| Q6 | Include the Fluff and Wish Charm steps? | Yes, as P1 after the core loop |
| Q7 | Photos: save to the library, share sheet, or neither? | Save to Photos only (add-only permission) |
| Q8 | How will it get onto her iPad? | Direct install from Xcode. Note that builds signed with a free Apple account stop launching after about a week; a paid developer membership gives year-long installs and TestFlight |

---

## 12. Implementation notes

Facts learned while building, recorded so later work packages do not have to rediscover them.

### 12.1 M0 status (2026-12-24)

| Package | State | Evidence |
|---|---|---|
| WP-01 Project setup | Done | App builds with no warnings and launches on the iPad (A16) simulator, iOS 27.3. iPad-only, display name "Stuffie Studio". |
| WP-02 Domain + catalog | Done | 54 unit tests pass (`WardrobeTests`, `LayerResolverTests`, `CatalogTests`, `PlushieDesignTests`). |
| WP-03 Rig + first art + compositor | Done, **awaiting G1** | Honey Bear, one item per slot, the Workshop place, `PlushieView`, `PlushieStage`, thumbnails and the contact sheet all render correctly in the simulator in portrait and landscape. |

Not done in M0, by design: persistence, navigation, and every real screen (M1); the other 11 animals, 63 items, 12 outfits and 5 places (M2). The root screen is a stand-in that shows the bear with a "surprise me" button.

### 12.2 Spike results (WP-01)

- **SVG in the asset catalog works.** Every element in the allowed subset (§4.5) renders correctly on iPadOS 27.3 and stays crisp at any size: `rect` (with and without `rx`), `circle`, `ellipse`, `line` with round and butt caps, dashed strokes, `polyline`, `polygon`, `path` with arcs and curves, linear and radial gradients, `g` with `transform`, `opacity` and `fill-opacity`. No fallback format is needed. The test image stays in the project (`Assets.xcassets/Debug/spike-svg-subset`); launch a DEBUG build with `-svgSpike` to see it.
- **Resource folders are flattened.** Files under `Resources/` are copied to the root of the app bundle, so two resource files may never share a file name. The `<id>.<kind>.json` naming already guarantees that. The loader walks the bundle by suffix and is tested against both flattened and nested layouts.
- **Adding files needs no project edits.** Anything created under `Build A Bear/` or `Build A BearTests/` is picked up automatically.

### 12.3 The art pipeline

```
python3 Tools/art/make_art.py                     # regenerate every image, all catalog JSON and docs/art/rig.svg
python3 Tools/art/make_art.py --only bears,extras # just these content modules (safe while others are mid-edit)
python3 Tools/art/preview.py DIR --look "bunny-clover: hero-suit hero-mask" --tiles --animals --places
python3 Tools/art/make_icon.py                    # regenerate the app icon
```

Content modules **declare** what exists with `plush.animal`, `plush.wearable`, `plush.outfit`, `plush.place` and `plush.charm`. From those declarations the generator writes both the image sets and the catalog JSON, so the two cannot disagree; a full run also checks that every outfit refers to real items that can be worn together. `preview.py` stacks layers in the app's band order and writes contact-sheet PNGs (looks, wardrobe tiles, bare animals, places).


- `rig.py` holds the landmark numbers from §4.3 and the functions that build the body silhouette and the standard clothing shapes (`torso_cover`, `sleeve`, `trouser_leg`, `pelvis`, `foot_cover`). Clothes built from these fit every animal automatically, with the required overlap (`FIT = 14`: the body's 6-unit outline plus 8).
- `svgkit.py` has the drawing helpers. `blob([...shapes], fill)` draws several shapes with one shared outline; `lune` draws flat shading; `stitch` draws plush stitching.
- `plush.py` has the palette, `Fur`, and `standard_body` / `standard_face`, which every animal must use so that bodies and face landmarks are identical.
- `content/` holds the art itself, one module per batch. **Each M2 package adds its own module** (for example `content/outfit_princess.py`) and never edits another package's module. Asset names must be unique; the generator stops if two modules register the same name.
- To add an animal: write a function like `bear()` in `content/bears.py` that draws only what is unique (ears, tail, markings) around `standard_body` and `standard_face`, then add its `.animal.json`.
- Previews are only for fast iteration — the contact sheet in the app is the real check (§7.3).

### 12.4 Decisions made during M0

- **Domain and catalog types are `nonisolated`.** The app target defaults to main-actor isolation; marking the pure value types and rule functions `nonisolated` lets tests and any future background work use them directly. Test suites therefore need no `@MainActor`.
- **`Band` is a string enum with a `zOrder` property** (rather than the integer raw values sketched in §6.5), because catalog JSON names bands by string. The order and numbers match §4.4 and are locked by a unit test.
- **Colours are namespaced.** Colour assets live under `Colors/` with "provides namespace" on (`Color("Colors/mint")`, wrapped by `Theme`), because bare names like `mint` collide with SwiftUI's built-in colours.
- **Tile crops are square.** `Slot.defaultThumbnailCrop` and per-item `thumbnailCrop` should be square regions so tiles fill evenly.
- **Debug launch arguments:** `-contactSheet` and `-svgSpike` open those screens directly (DEBUG builds only).
- **`Catalog.fixture`** (DEBUG only) is a made-up catalog for logic tests. Its assets do not exist; previews that need to show art use `CatalogLoader.loadBundled()`.

### 12.5 M1 status (2026-12-24)

| Package | State | Evidence |
|---|---|---|
| WP-10 Persistence | Done | `SavedFriend`, `FriendStore`, shelf pictures; `FriendStoreTests` |
| WP-11 Shell + design system | Done | `AppRouter`, `RootView`, `Controls.swift`, `Confetti`, Home (S1) |
| WP-12 Chooser | Done | S2 |
| WP-13 Dressing Room | Done | S5, `WorkshopSession`; `WorkshopSessionTests` |
| WP-14 Naming + Ta-da | Done | S6, S7 (P0 version) |
| WP-15 Shelf + Visit | Done | S8, S9 |

83 unit tests pass. The whole loop was played through by hand on the iPad (A16) simulator, iOS 27.3, in portrait and landscape: make a friend → pick → dress (including a dress replacing a top, and undo) → force-quit mid-dressing and resume from Keep Going → name with the dice → Ta-da → shelf → heart → visit → make a twin and change its outfit → rename → say goodbye (a short tap does nothing; a 2-second hold deletes). Not yet done: the automated UI test (WP-41), a run on a real iPad, and a play-test with the player (G2).

Things M1 settled that later packages should follow:

- **Screens take what they need from the environment:** `AppRouter`, `FriendStore` (both `@Observable`), `\.catalog`, plus the model container for `@Query`. Previews use `.previewEnvironment()`, which supplies all of them with an empty in-memory store.
- **Lists are read with `@Query`; every change goes through `FriendStore`.** Views never set properties on a `SavedFriend`.
- **Creation versus editing is decided by `friend.isDraft`.** The Dressing Room and Naming screens move forward through the flow for a draft and simply go back for a finished friend. New flow steps (Fluff, Wish Charm) should do the same.
- **Wardrobe tabs show a picture of their first item** instead of a drawn icon, and tabs with nothing in them are hidden (Outfits appears once outfits exist; Places once there is more than one). WP-27 can still supply drawn tab icons if these prove unclear.
- **Tapping a fully worn outfit takes its pieces off**, matching how single items toggle. Not stated in §2.2; added for consistency.
- **Launch with `-uiTesting`** to start from an empty in-memory store (for WP-41).
- **Not built yet from the M1 screens:** the Settings gear on Home (WP-35), drag-to-pedestal in the Chooser and the hop/wiggle reactions (WP-34), sounds (WP-33), the friendship card and photo button (WP-32).
- The Xcode build log sometimes replays an out-of-date error for a file that has since been fixed while still reporting "build succeeded"; a command-line `xcodebuild` confirms the real state.

### 12.6 M2 status (2026-12-24)

| Package | State | Module(s) in `Tools/art/content/` |
|---|---|---|
| WP-20, 21, 22 Animals | Done — all 12 | `bears.py`, `bears_more.py`, `friends.py` |
| WP-23, 24, 25 Outfits | Done — all 12 outfits, 51 pieces | `outfits_a.py`, `outfits_b.py`, `outfits_c.py` |
| WP-26 Extras | Done — all 22 | `starter_items.py`, `extras.py` |
| WP-27 Places + UI art | Places (6), charms (6) and app icon done. **Not done:** drawn wardrobe-tab icons and Home shop-front art — the app uses item pictures for tabs and the Workshop scene for Home instead. | `places.py`, `places_more.py`, `charms.py`, `make_icon.py` |

The catalog now holds 12 animals, 73 items, 12 outfits, 6 places and 6 charms (126 images; the built app is about 13 MB). The five art batches were drawn in parallel, one module each.

How it was checked: the generator's own outfit check and the 83 unit tests pass against the full catalog (every asset exists, every outfit is valid and can be put on every animal). Reviewed by eye on preview sheets: all 12 animals bare; all 12 outfits, each on a different animal; the extras in mixed looks; all 6 places; all 73 wardrobe tiles. Checked in the real app on the simulator: the Chooser with all 12 animals, the Dressing Room's Outfits and Places tabs, Surprise me, and the renderer-sensitive pieces (the mask's eye holes, tilted props, the translucent helmet, the tilted beach umbrella). **Not done:** looking at every one of the 144 animal × outfit combinations — that is what gate G3 and the in-app contact sheet are for.

Where the art departs from §3–§4, on purpose:

- **Flip-flops** have a second layer (the sole) in the `back` band so the foot stands on it. A floor-length cape can cover the sole's rim.
- **Hero suit** legs stop about two-thirds down so the boots show; with other shoes a band of fur shows above the shoe.
- **Swimsuit** has a scooped neck and armholes (bare shoulders), and the **slippers** have an opening that shows the foot, so these read as what they are.
- **Raincoat and doctor coat** are A-line and hang over the top of whatever bottom is worn; the **baker's apron** hangs slightly outside the torso.
- **Snow boots** are ankle booties and **snow pants** stop short of the ankle, so the fluffy cuff shows.
- **Space helmet** is far bigger than the headwear zone so it encloses the head and side ears.
- Several hats are a little wider than 340 at ear height (350–390), as the approved baseball cap is (348).
- **Koala** has no tail (no `back` layer). **Panda** has a dark shoulder band. The **dino's** head crest hides under hats. Kitty, dino and fox tails are larger than the tail zone but stay inside the artboard.
- Colours beyond the §4.6 palette are used where the subject needs them (denim, straw, sand, sea, watermelon, the space sky, outlines for the white animals).

### 12.7 M3 status (2026-12-24)

| Package | State | Where |
|---|---|---|
| WP-30 Fluff Station | Done | `Features/Fluff/`, `FluffLevel.level(forProgress:)` |
| WP-31 Wish Charm | Done (tap to choose; **dragging a charm is not built**) | `Features/Charm/` |
| WP-32 Friendship Card + photos | Done | `Features/Reveal/`, `Services/PhotoExporter.swift` |
| WP-33 Sound | Done — but see the note on sound below | `Services/SoundPlayer.swift`, `Tools/audio/make_sounds.py`, `Resources/Sounds/` |
| WP-34 Motion polish | Done: hop, wiggle and squish reactions, sparkles on putting something on, the floppy unstuffed pose, drag-to-pedestal, Reduce Motion variants. **Not built:** the custom 0.35 s slide between screens — the system push transition is used. | `Rendering/PlushieStage.swift`, `DesignSystem/Sparkles.swift` |
| WP-35 Settings | Done | `Features/Settings/`, `Services/AppSettings.swift` |

The creation flow is now Pick → Fluff → Wish → Dress → Name → Ta-da, with five stepping stones. 92 unit tests pass. Played through by hand on the iPad (A16) simulator: pumping fluff through the zones, choosing a charm, the friendship card, saving a picture (the saved file was opened and is a correct 2048 × 1536 image with the name tag), the three-second gear hold, the sound switch, the typed delete-all confirmation (cancelled, not run), the picture button on Visit, and dragging an animal from the shelf onto the pedestal.

Things M3 settled:

- **Sound has not been heard.** The nine effects are synthesized by `Tools/audio/make_sounds.py`; the tests prove every file exists, loads and plays without error, but nobody has listened to them. Listen before giving the game to the player, and adjust the script (or switch sound off in Settings) if any are unpleasant.
- **Fluff is time-based:** holding the pump fills at 30% per second of real time and each press adds 10% at once, so three seconds of holding or ten taps fills it. "Next" appears from Soft upward.
- **"Keep Going" always resumes in the Dressing Room.** A draft abandoned in the Fluff or Wish step keeps the default Cuddly fluff and no charm; nothing records which step a draft had reached.
- **Photos** use add-only access; the usage text is the `INFOPLIST_KEY_NSPhotoLibraryAddUsageDescription` build setting. If access is refused the button says so and nothing else happens.
- **Sounds and settings are optional in the environment** (`@Environment(SoundPlayer.self) var sound: SoundPlayer?`), so a view still works in a preview or test that does not supply them.
- **Keyframe closures run off the main actor.** Copy any `Theme` colour or static value into a local before a `keyframeAnimator` and use the local inside it.
- **Home shows its cards side by side only when they fit;** with a draft there are three, sized to fit an 820-point-wide iPad in portrait.

### 12.8 M4 status (2026-12-24)

| Package | State | Notes |
|---|---|---|
| WP-40 Accessibility pass | Done on the simulator | See below. Not tried with real VoiceOver speech or by a person. |
| WP-41 UI golden path | Done | `Build A BearUITests/GoldenPathUITests.swift`, about a minute to run |
| WP-42 Performance + device pass | **Simulator part only** | Nothing has been installed or measured on a real iPad. |

Accessibility (§5.3):

- **Text scales.** All text uses `.themeFont(size)`, which grows with the text-size setting. The root view caps the setting at `Theme.largestTextSize` (XXX-Large, the largest standard size). Home, the shelf, Visit, the Fluff Station and the Ta-da card were looked at at that size; two clipping problems found there (the friend-count badge and two meter labels) were fixed.
- **Spoken descriptions.** A named friend reads as "Toffee the Panda, wearing Heart Glasses, …" and can be activated to play. Symbols inside buttons are hidden from VoiceOver, which stops a tick icon making a button read as "selected". Place tiles say "chosen" rather than "wearing".
- **One motion switch.** Views read `\.motionReduced` (set at the root from the system Reduce Motion setting, or by a UI test) instead of the system value.
- **Checked by reading the accessibility tree** on Home, Pick a Friend, the Fluff Station, the Dressing Room, Naming, Visit and the goodbye confirmation: every control there has a label, and worn, selected and favourite states are exposed. The Wish Charm, Ta-da and Settings screens were checked by eye only.

The golden-path UI test launches with `-uiTesting -resetStore`, makes a Honey Bear, pumps fluff, picks a charm, applies Rainy Day, names it with the dice, saves it, hearts it, takes its hat off, **quits and relaunches** to check everything was kept, then checks that a quick tap on Goodbye does nothing and a hold deletes. `-uiTesting` gives the app its own store file (so tests never touch real friends) and calms its animation.

Performance, **simulator only** — these are not the §6.9 device measurements:

- A DEBUG build launched with `-seedFriends 100` fills the shelf with 100 random friends. With that shelf scrolled, the app used about 134 MB (budget: 300 MB in the Dressing Room).
- The confetti used to keep redrawing forever after it had finished; its timeline now stops.
- Launch time, frame rate while dressing, and scrolling smoothness were **not** measured. The rasterization contingency in §6.9 has not been needed so far, but that is a simulator impression, not a device result.

Still to do by a person, on a real iPad (§7.4): finish the loop without adult help, rotate and resize mid-flow, force-quit mid-dressing, try VoiceOver and Reduce Motion once each, and listen to the sounds.

### 12.9 Minimum iOS version (2026-12-24)

The deployment target is **iOS 27.0**, so the game installs on any iPad running iPadOS 27. It is set on each of the three targets; the project-level default in the project file still reads 27.3 and is overridden by them.

How it was checked: the app compiles for 27.0 with no availability errors or warnings, and all 92 unit tests plus the golden-path UI test pass on an **iOS 27.2** simulator as well as on 27.3. iOS 27.0 and 27.1 themselves were **not** run — no simulator for them is installed on this Mac — so those two rest on the compiler's availability checking.

### 12.10 Known rough edges

- The backpack is mostly hidden behind the body; it reads mainly through its straps and the corners above the shoulders.
- Held items are drawn in front of the paw rather than gripped by it. A species-coloured "thumb" overlay is not possible while items stay species-agnostic.
- The sundress hides the inner edge of each paw where the skirt flares.
- The template UI test file (`Build A BearUITests`) is untouched; WP-41 replaces it.
- In landscape the stage stops at the safe area, leaving a thin cream strip above and below the scene.
- The Fluff Station's first meter zone (too flat to continue) has no picture, so it is not obvious why "Next" has not appeared yet until the fluff reaches Soft.
- **Upright ears and the horn poke through the space helmet.** The bunny's ears and the unicorn's horn are drawn in front of all headwear, which is right for hats but wrong for a bubble helmet.
- Weakest individual pieces, by their artists' own account: rain hat (reads as a bucket hat), umbrella (small), hoodie (reads a little like a poncho), sparkle and fuzzy slippers (vague on the tile), hero boots, snow boots, the fox's dark paws (read slightly as boots), and the dino in a hat (reads as a generic green friend).
- In a tall window the beach umbrella is partly cropped and the castle's windows fall outside the view.
- The tall-eared bunny overlaps the stepping stones at the top of the stage.
- The content modules each define similar small helpers (heart, bow, sparkle, outlined star, torso band, fluff). They should be merged into `svgkit.py` / `plush.py` before more art is added.

