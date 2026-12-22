# Festive pack 2026: Biashara and Caretaker

Calm, simple ads for Christmas, Boxing Day and New Year, with posters and greeting pictures. **Use parts 1 to 3.** Part 4 is older work.

## 1. The six videos

Real pictures, one message at a time, normal text size, slow and smooth movement. The logo has no background box. The phone number and address are on screen the whole time, and the last screen with all contact details stays for more than 7 seconds.

| | Biashara says | Caretaker says |
|---|---|---|
| Christmas | Merry Christmas. Enjoy this time with your family. In January, school fees are due. A school fees loan can help: UGX 1 million to 50 million. | Merry Christmas. Travelling for Christmas? We can guard your home. Guards on duty, day and night. |
| Boxing Day | Happy Boxing Day. Is your business short of cash? A business loan can help you restock. 2.8% interest per month, up to 6 months to pay. | Happy Boxing Day. Planning an event? Our guards are trained and ready. Every guard passes seven checks. |
| New Year | Happy New Year 2027. What is your plan this year? Loans for school fees, business, salary and assets. UGX 1 million to 50 million. | Happy New Year 2027. Keep your family and home safe. Guards, alarms, cash transport and fire safety. |

In each holiday folder:

| File | Size | Use |
|---|---|---|
| `…-video-9x16.mp4` | 1080 × 1920, 26 to 29 s, sound | WhatsApp Status, Reels, TikTok, Stories |
| `…-video-4x5.mp4` | 1080 × 1350, 26 to 29 s, sound | Facebook and Instagram feed, WhatsApp groups |

**Checks.** Every message stays long enough to read: about 1.2 seconds plus a third of a second for each word, or longer. `ads/clean/check.py` tests this, and also the facts, the sound level, the file size, and that there are no sudden flashes.

**Licences.** Every clip and song is free for online ads and needs no credit line. The songs may **not** be used on TV or radio. The source of every clip, song and photo is in `ads/clips.json`, under `new_videos`. The people in the stock clips are not staff or customers: do not say they are. The guards are Caretaker's own photos.

## 2. The six posters

Facts from the two company profiles, with the companies' own team photos. They are not about a holiday, so they can be used all year.

| Biashara (`biashara/posters/`) | Caretaker (`caretaker/posters/`) |
|---|---|
| **Our loans.** How much, interest, time to pay | **Our services.** Guards, alarms, cash, fire safety, cameras |
| **How to get a loan.** Four steps, and the papers you need | **Seven checks.** How each guard is checked |
| **What a loan costs.** Interest each month for four amounts | **How we watch.** Radio check every hour, and more |

Each one comes as `…-A4-print.pdf` (A4 with 3 mm bleed, for the print shop), `…-post.jpg` (1080 × 1350, for the feed) and `…-story.jpg` (1080 × 1920, for Status and Stories). The QR code opens WhatsApp (Biashara) or a phone call (Caretaker).

## 3. The greeting pictures

`…-greeting-9x16.jpg` and `…-greeting-4x5.jpg` in each holiday folder: the first screen of each video as a picture. Post it on the day, or use it as the cover of the video.

## 4. Older work

**First ads with real video** (`…-ad-9x16.mp4`, `…-ad-4x5.mp4`). Five of them show Kampala video by Uganda Stock Footage Hub. One of those clips is marked Creative Commons on YouTube. For the other two, the permission is only written in the video's description. Before paid use, ask the owner for a written yes, or use the new videos in part 1. If you post them, put this at the end of the caption for every ad except Biashara Boxing Day:

> Kampala video: Uganda Stock Footage Hub (YouTube), CC BY

**3D street set** (`…-film-…`, `…-post.jpg`, `…-square.jpg`, `…-story.jpg`, `…-wide.jpg`, `…-poster-A4-print.pdf`, `…-flyer-A5-print.pdf`). One small Kampala street, three days. These films, posters and flyers come from the same 3D set, built for this pack.

| | Biashara | Caretaker |
|---|---|---|
| Christmas | A red thread runs up the street, lights every bulb and climbs into a tree | The street goes to sleep; one light, and one guard, stay on |
| Boxing Day | The shutter comes down and the shop is tied up like a present | A box opens, a football flies out, the gates close behind it |
| New Year | Fireworks, sunrise, the shutter goes up, the thread writes 2027 | The clock strikes twelve; the guard is still on post |

## Folders

| Folder | What is in it |
|---|---|
| `biashara/`, `caretaker/` | One folder each for Christmas, Boxing Day, New Year and the posters |
| `ads/clean/` | The maker of the new videos, posters and greeting pictures |
| `ads/` | The first ads, and the list of sources for all ads |
| `film/` | The 3D set, camera shots, titles, music and layouts |
| `source/` | Wording (`content.js`), fonts, logos and base styles. `source/assets/logos/` has the logos with no background |

## Posting plan (Kampala time)

| When | Biashara | Caretaker |
|---|---|---|
| Wed 23 Dec, 18:00 | **Christmas video** | **Christmas video** |
| Fri 25 Dec, 8:00 | Christmas greeting picture | Christmas greeting picture |
| Sat 26 Dec, 8:00 | **Boxing Day video** | **Boxing Day video** |
| Mon 28 Dec, 9:00 | Poster: How to get a loan | Poster: Seven checks |
| Wed 30 Dec, 9:00 | Poster: What a loan costs | Poster: Our services |
| Fri 1 Jan, 0:00 | New Year greeting picture | New Year greeting picture |
| Fri 1 Jan, 9:00 | **New Year video** (licence check first, see below) | **New Year video** (licence check first, see below) |
| Mon 4 Jan, 9:00 | Poster: Our loans | Poster: How we watch |

## Captions

**Biashara**

- *Christmas:* Merry Christmas from Biashara Trading Company. In January, school fees are due. A school fees loan can help. Applying is free. Call or WhatsApp +256 702 634 848. All loans are subject to assessment and approval.
- *Boxing Day:* Happy Boxing Day. Is your business short of cash? A business loan can help you restock. 2.8% interest per month, up to 6 months to pay. Call or WhatsApp +256 702 634 848. All loans are subject to assessment and approval.
- *New Year:* Happy New Year 2027. What is your plan this year? Talk to us about a loan from UGX 1 million to 50 million. Applying is free. Call or WhatsApp +256 702 634 848. All loans are subject to assessment and approval.

**Caretaker**

- *Christmas:* Merry Christmas from Caretaker Security Services. Travelling? We can guard your home. Call us, day or night: +256 772 634 848.
- *Boxing Day:* Happy Boxing Day. Planning an event? Our guards are trained and ready. Every guard passes seven checks. Call +256 772 634 848.
- *New Year:* Happy New Year 2027. Guards, alarms, cash transport and fire safety, day and night. Call +256 772 634 848.

## Check before posting

1. **Licences.** The Biashara licence (1451/ML) and the Caretaker licence (A0115/2026) both run to 31 December 2026. No licence number is printed in this pack. Confirm both renewals before the New Year videos and any January posts go out.
2. **Listen once.** The loudness is measured, but a person should listen to each video before it is posted.
3. **Older work.** In the 3D set, the street, the shop and the people are illustrations. Its music (Jingle Bells, Silent Night, Good King Wenceslas, Auld Lang Syne) is public-domain, made for these films in `film/audio/score.py`.

## Change something

**New videos.** Words, clips and times are in `ads/clean/story.json`; text styles are in `ads/clean/text.html`. Put the clips from `ads/clips.json` into `<work>/raw4/` and the songs into `<work>/mus/`, then from `ads/clean/`:

```bash
node text.mjs <work> b-xmas && python make.py <work> b-xmas && python check.py <work> b-xmas
```

The six names are `b-xmas`, `b-box`, `b-ny`, `c-xmas`, `c-box`, `c-ny`. `python make.py <work> b-xmas still 2.4` makes one test picture. Needs `ffmpeg`, Playwright, and Python with `numpy` and `opencv-python`.

**New posters.** Words are in `ads/clean/posters.json`; the layout is in `ads/clean/posters.html`. From `ads/clean/`:

```bash
node posters.mjs -
```

**First ads.** Words are in `ads/ads.js`; crop and colour of each clip are in `ads/clips.txt`; cut times are in `ads/music.json`. Download the files listed in `ads/clips.json` into `<work>/raw/` and `<work>/mus/`, then from `ads/`:

```bash
bash prep.sh <work> && python mix.py <work>
```

```bash
for k in b-xmas b-box b-ny c-xmas c-box c-ny; do node ad.mjs <work> $k 9x16; node ad.mjs <work> $k 4x5; done
```

Needs `ffmpeg`, Python with `numpy`, and Playwright. Set `PW_CHANNEL=chrome` to use the Chrome already on the computer.

**3D set.**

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
