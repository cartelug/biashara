# Festive pack 2026: Biashara and Caretaker

| Folder | What is in it |
|---|---|
| `biashara/`, `caretaker/` | One folder each for Christmas, Boxing Day and New Year |
| `source/` | The code that makes everything. Wording is in `source/content.js` |

Each occasion folder holds:

| File | Size | Use |
|---|---|---|
| `…-post.png` | 1080 × 1350 | Instagram and Facebook feed |
| `…-square.png` | 1080 × 1080 | WhatsApp, LinkedIn |
| `…-story.png` | 1080 × 1920 | WhatsApp Status, Stories |
| `…-wide.png` | 1920 × 1080 | X, website, TV screen |
| `…-poster-A4-print.pdf` | A4 + 3 mm bleed | Office wall, gate, reception |
| `…-flyer-A5-print.pdf` | A5 + 3 mm bleed | Hand-outs. The QR opens WhatsApp (Biashara) or a call (Caretaker) |
| `…-video-9x16.mp4` | 1080 × 1920 | Status, Reels, TikTok |
| `…-video-1x1.mp4` | 1080 × 1080 | Feed, WhatsApp groups |

## Posting plan (Kampala time)

| When | Biashara | Caretaker |
|---|---|---|
| Wed 23 Dec, 9:00 | Send both Christmas flyers and posters to print | Post the Christmas flyer (gate checklist) |
| Thu 24 Dec, 17:00 | Christmas video | Christmas video |
| Fri 25 Dec, 8:00 | Christmas post and story | Christmas post and story |
| Sat 26 Dec, 9:00 | Boxing Day post and video | Boxing Day post and video |
| Mon 28 Dec, 9:00 | Boxing Day flyer (documents checklist) | Boxing Day flyer (business services) |
| Thu 31 Dec, 18:00 | New Year video | New Year story |
| Fri 1 Jan, 0:00 | New Year post | New Year video, at midnight |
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

1. **Licences.** Both the Biashara licence (1451/ML) and the Caretaker licence (A0115/2026) run to 31 December 2026. No licence number is printed in this pack. Confirm both renewals before the two 4 January flyers go out.
2. **Monday 28 December.** The Biashara Boxing Day line says plans can wait "until Monday". This follows the normal Monday to Friday hours. Confirm the office is open.
3. **Images.** The officer at the gate (Boxing Day) and the control-room officer (New Year, Christmas video) are the generated illustrations already used on the Caretaker website, not photographs.

Music: Jingle Bells, Silent Night, Good King Wenceslas and Auld Lang Syne are public-domain tunes, synthesised for these films (`source/audio/make.py`).

## Change something

Edit `source/content.js`, then from `source/` run:

```bash
python3 audio/make.py
```

```bash
node render.mjs stills && node render.mjs print && node render.mjs video
```
