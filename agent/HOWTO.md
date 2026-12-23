# HOWTO: Patriot social media (agent files)

These are the working files for the hands-off social media setup for Patriot Water Mitigation Specialists.

> **Dec 22 2026:** build new reels with `scripts/reels_v9.py` (Dec 20 rules: 2.8 s per photo, 300 px corner logo, 900 px end-card logo, new end-card text, continuous sound; Dec 22 evening: logo, wording and end card stay inside the area the apps leave clear, solid navy behind the wording, no haze over the photo). Where the notes below differ on layout, end card, sound or posting days, reels_v9.py and the task's rules win.

## What's here
| Path | What it is |
|---|---|
| `captions.md` | Every caption written so far: Facebook and Instagram versions of each reel, plus Google posts. |
| `photo_log.md` | Every photo that has been used, where it was used, and the Buffer post IDs. Check it before using any photo. |
| `scripts/` | Python scripts that build the reels and the Google post cards. |
| `assets/logo.png` | The Patriot logo on a transparent background. |
| `assets/patriot-reel-beat-60s-loop.mp3` | The reel sound (cut from the owner's own reel). Every reel uses it. |

## How posting works
- **Tool:** Buffer (free plan) posts to Facebook, Instagram and the Google Business Profile.
- **Queue limit:** 10 scheduled posts per channel. When a channel is full, wait for something to publish, then add the next post.
- **Reels:** weekly, Tuesdays at 11 a.m. Central, on both Facebook and Instagram.
- **Google posts:** one photo each, Thursdays and Saturdays at 10 a.m.
- **Media files:** Buffer pulls them from this repo's `media` branch. Use raw.githubusercontent.com links pinned to a commit.
- **Approval:** nothing new is scheduled until the owner approves it.

## Making a reel
1. Pick about 3 photos from the **same room** and the **same job**. They must come from the Dropbox folder "Best Photos For Social Media Posts".
2. Check each photo against `photo_log.md`. A photo can be reused 3 months after its last post.
3. Privacy check. Skip or crop out:
   - faces and people
   - house numbers, street signs and license plates
   - personal items that identify the homeowner
   - other companies' logos or brand names
   - **palm trees, including through windows**
4. Edit the `REELS` list in `scripts/reels_v7.py` (photo codes, focus `fx`, text, end-card lines). Then run `python3 reels_v7.py <reel-name>`.
   - Scripts must sit in one folder. Each one loads the one before it: reels_v7 → reels_v6 → reels_v2 → make_five.
   - make_five expects `media/logo.png` next to the scripts. Copy `assets/logo.png` there.
   - Paths at the top of the scripts point to the original working folders. Change them to match your setup.
5. Re-saving through PIL strips EXIF and GPS data.

## Reel layout (owner's rules)
- **Photos:** full screen with a slow zoom. Use the whole-photo (boxed) layout only when photos are too small or too wide.
- **Text and logo:** text at the bottom over the navy gradient, Patriot logo top-left.
- **Filtering:** light autocontrast only (cutoff 0.3). No tint or brightening on the photo itself; heavy filtering makes photos look hazed.
- **Real photos only:** they may be enhanced, but nothing added or removed. No fake water drops.
- **End card:** the logo, a topic-specific line (not "On-site in 60 minutes" every time), the phone number, and "Father & son owned · Manvel, TX".
- **Sound:** `assets/patriot-reel-beat-60s-loop.mp3`, fading out over the last 1.6 seconds.

## Wording rules
- Say "we bill your insurance directly". Never say "no upfront cost".
- Write the website as www.patriotwms.com.
- Never name a job's city or details unless the owner confirms them.
- Never use customer names, addresses, claim numbers, insurance carriers or dollar amounts.
- Don't promise specific trades, like roofing or tarping, unless the owner confirms them. Reconstruction is confirmed.
