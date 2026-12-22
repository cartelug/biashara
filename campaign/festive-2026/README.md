# Festive pack 2026: Biashara and Caretaker

One small Kampala street, three days. Every film, poster and flyer comes from the same 3D set, built for this pack.

| | Biashara | Caretaker |
|---|---|---|
| Christmas | A red thread runs up the street, lights every bulb and climbs into a tree | The street goes to sleep; one light, and one guard, stay on |
| Boxing Day | The shutter comes down and the shop is tied up like a present | A box opens, a football flies out, the gates close behind it |
| New Year | Fireworks, sunrise, the shutter goes up, the thread writes 2027 | The clock strikes twelve; the guard is still on post |

| Folder | What is in it |
|---|---|
| `biashara/`, `caretaker/` | One folder each for Christmas, Boxing Day and New Year |
| `film/` | The 3D set, camera shots, titles, music and layouts |
| `source/` | Wording (`content.js`), fonts, logos and base styles |

Each occasion folder holds:

| File | Size | Use |
|---|---|---|
| `…-film-9x16.mp4` | 1080 × 1920, 13 s, sound | Status, Reels, TikTok |
| `…-film-4x5.mp4` | 1080 × 1350, 13 s, sound | Feed, WhatsApp groups |
| `…-post.jpg` | 1080 × 1350 | Instagram and Facebook feed |
| `…-square.jpg` | 1080 × 1080 | WhatsApp, LinkedIn |
| `…-story.jpg` | 1080 × 1920 | WhatsApp Status, Stories |
| `…-wide.jpg` | 1920 × 1080 | X, website, TV screen |
| `…-poster-A4-print.pdf` | A4 + 3 mm bleed | Office wall, gate, reception |
| `…-flyer-A5-print.pdf` | A5 + 3 mm bleed | Hand-outs. The QR opens WhatsApp (Biashara) or a call (Caretaker) |

## Posting plan (Kampala time)

| When | Biashara | Caretaker |
|---|---|---|
| Wed 23 Dec, 9:00 | Send both Christmas flyers and posters to print | Post the Christmas flyer (gate checklist) |
| Thu 24 Dec, 17:00 | Christmas film | Christmas film |
| Fri 25 Dec, 8:00 | Christmas post and story | Christmas post and story |
| Sat 26 Dec, 9:00 | Boxing Day post and film | Boxing Day post and film |
| Mon 28 Dec, 9:00 | Boxing Day flyer (documents checklist) | Boxing Day flyer (business services) |
| Thu 31 Dec, 18:00 | New Year film | New Year story |
| Fri 1 Jan, 0:00 | New Year post | New Year film, at midnight |
| Mon 4 Jan, 9:00 | New Year flyer (loan products) | New Year flyer (Deploy, Verify, Respond) |

## Captions

**Biashara**

- *Christmas:* Merry Christmas from all of us at Biashara. To every client, family and business we worked with in 2026: thank you for your trust.
- *Boxing Day:* You worked hard this year. Today, take it slow. Happy Boxing Day from Biashara.
- *Documents checklist:* Planning to apply in January? Use the quiet days to find your papers. A complete file moves faster. WhatsApp us on +256 702 634 848.
- *New Year:* Happy New Year. What is your goal for 2027? Tell us in the comments.
- *Loan products:* School fees, salary, asset and business loans from UGX 1M to 50M. 2.8% interest per month, up to 6 months, subject to credit assessment and approval. Applying is free. +256 702 634 848

**Caretaker**

- *Gate checklist:* Going away for Christmas? Six things to do before you lock the gate. Need cover while you are away? Call +256 772 634 848.
- *Christmas:* Silent night. Kept that way. Merry Christmas from Caretaker. Our control room is on, day and night.
- *Boxing Day:* Boxes open. Gates closed. Expecting visitors? Give your guard a short list. Happy Boxing Day.
- *Business services:* Busy season for your business? Guarding, alarm response, cash management and fire safety from one team. Call +256 772 634 848.
- *New Year:* 00:00. Still on post. To our clients and our officers: thank you. Happy New Year 2027.
- *Start 2027 protected:* Tell us what you need to protect, where it is and when cover should begin. +256 772 634 848

## Check before posting

1. **Licences.** The Biashara licence (1451/ML) and the Caretaker licence (A0115/2026) both run to 31 December 2026. No licence number is printed in this pack. Confirm both renewals before the two 4 January flyers go out.
2. **Images.** The street, the shop and the people in it are 3D illustrations. The team photo on the Biashara Christmas flyer is the company's own.

Music: Jingle Bells, Silent Night, Good King Wenceslas and Auld Lang Syne are public-domain tunes, synthesised for these films (`film/audio/score.py`), so there is no licence to clear.

## Change something

Flyer wording is in `source/content.js`; poster headlines are in `film/poster.html`; film titles are in `film/titles.html`. From `film/`:

```bash
node poster.mjs
```

The films need Blender's Python module (`bpy` 4.5), `ffmpeg` and Playwright:

```bash
python audio/score.py && python shots.py frames 720 5 15
```

```bash
for k in b-xmas b-box b-ny c-xmas c-box c-ny; do node comp.mjs frames work $k 9x16; node comp.mjs frames work $k 4x5; done
```

`bash shrink.sh masters <films>` makes the phone-friendly files. Key art for posters: `python hero.py key 32`.
