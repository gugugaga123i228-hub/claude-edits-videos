## RESERVED (2026-12-14): the user will give a song for an Invincible (Неуязвимый) edit. The automatic task must NOT make Invincible itself; it gets made by hand in chat.

## SCHEDULE (2026-12-13, user): ONE video per day at 15:00 Kyiv, every day, made by the trig_018G task on Sonnet to save limits. The 19:00 task and the Fri/Sat skit tasks are OFF.

# Playbook: @claude.edits2 (TikTok account connected in vidIQ as "minecraftserver985")
Owner: Prompt (Russian). Text on videos and captions in Russian, <=5 hashtags.
Schedule: Sun-Thu 12:30 and 19:00 Europe/Kyiv. NO posting Fri/Sat. Publicly, comments allowed, music usage confirmed, isAiGenerated true.
Pipeline per run:
1. Pick a NEW non-cartoon (live action) character/movie not yet in videos/ (see list). Search ideas with WebSearch; vidIQ credits for search are out, free tools only.
2. Footage + song: find a public YouTube scenepack and a song video via WebSearch (youtube.com), import with vidiq_video_upload(url) -> vidiq_job_poll -> curl signed videoUrl. Song: extract audio from a YouTube video the same way (pick a trending sound, 20-27 s section).
3. Edit with scripts/edit29.py (config-driven: python3 edit29.py cfg.json out.mp4 [preview]; see configs/*.json for examples; 'lb' trims letterbox; s0 = song offset so the drop lands at a0). Older template scripts/edit28.py (PIL+numpy+OpenCV frames piped to ffmpeg, 1080x1920, beat grid from kick onsets, flashes/zoom/whip transitions, end card "ИИ-ЭДИТЫ @claude.edits2"). Reference style: fast beat-synced cuts, white flashes, meme-like inserts. Text overlays: only ONE at a time, never overlapping. Check a contact sheet of frames before rendering; drop clips with gray/black/credit cards.
4. Commit mp4 to videos/<name>.mp4 and push to main (releases are blocked). URL: https://raw.githubusercontent.com/gugugaga123i228-hub/claude-edits-videos/main/videos/<name>.mp4
5. vidiq_video_upload(url) -> vidiq_social_post_draft_create (TIKTOK, platformAccountId _0006fSz6eYpBAcoC72Bz2Te9kilRSbMXwqG, PUBLIC_TO_EVERYONE, allowComment true, musicUsageConfirmed true, isAiGenerated true) -> vidiq_social_post_publish -> vidiq_social_post_status.
Limits: no tool to reply to TikTok comments or DMs; reading comments costs vidIQ credits.
Published: jack_v1 (Jack Sparrow), walter_v1 (Walter White, 2026-11-26 12:30, postId 4e9d7e19-25c4-4a94-8013-168e9a0c0f35, edit32, pack YT aqImaO460I4, audio YT mw7R4RLmBg4 @384-404.5s), paul_v1 (Paul Atreides, Dune, 2026-11-29 12:30, postId 65d24ebd-1b28-4e74-9199-201e18bedd4d, edit32, packs YT GLgNtlHvPjs + gdqPg8Dj9fc, audio YT ynB2FD3OzeQ phonk mix @407.5s, drop 413.0), tony_v1 (Tony Montana, Scarface, 2026-11-29 19:00, postId c9ce1b32-50be-4488-979e-d15170b4b9f4, edit32, packs YT c-TFOI81XSA + 2Y-pwZ8Ax6o, audio YT 7W92VzcfFyY phonk playlist s0 224.83, drop 230.33, 129 BPM), logan_v1 (Wolverine, Deadpool & Wolverine, 2026-11-30 12:30, postId 0d367844-6c10-4953-82d9-9c622610d16d, edit32, pack YT yNvr0GVkBBY, audio YT cRq6QGp1CDQ (top phonk Nov 2026, track 1) s0 24.098, drop 29.598, 132 BPM), superman_v1 (Superman, Henry Cavill, 2026-11-30 19:00, postId 6a81e407-ce0f-4b94-ba6a-ecf589b16fbb, edit32, packs YT R0bINNR2fN0 + ThVJAJZtDGY, audio YT ONVptJhngls phonk mix s0 141.296, drop 146.796, 136 BPM), gihun_v1 (Seong Gi-hun / Player 456, Squid Game, 2026-12-01 12:30, postId 9fcdda39-438f-45d4-8c57-c36c64521975, edit32, pack YT sA-MadWZn0M (lb 0.07 hides watermark), audio YT oarl1KLH1-w AURA phonk mix s0 365.71, drop 371.21, 143 BPM), maximus_v1 (Maximus, Gladiator, 2026-12-01 19:00, postId de97377b-7816-4283-995a-6d2f951ab838, edit32, packs YT W3ZD9vifmDk + UMcU9fUnnf0 (lb 0.13), audio YT H18VNvupx88 TOP PHONK 2026 s0 95.40, drop 100.90, 136 BPM).
## STATS SOURCE (2026-12-11): Windsor reads are paused (the free plan covers only 1 account). Use vidiq_tiktok_my_post_analytics(platformAccountId, period last_30_days, limit 30) for per-video numbers and vidiq_tiktok_profile('claude.edits2') for followers and total likes. Each call costs 5 vidIQ credits.

## Pre-made queue
- 2027-01-03 (SUN) 15:00 Kyiv: donk_v4 (donk, CS2; scheduled through PICSART, postId 6b37bb869d0415fc2e3fdc15; the vidIQ one 3d03fb37 is cancelled to a draft, never publish it; do NOT repost), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2027-01-02 (SAT) 15:00 Kyiv: kurkupa_v3 (Куркупа; scheduled through PICSART, postId 6b37b991ab4f96fad790f3a5; the vidIQ one 362bb574 is cancelled to a draft, never publish it; do NOT repost), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2027-01-01 (FRI) 15:00 Kyiv: vasya_v2 (Вася, Судная ночь; postId 033cb31d-b85e-46cc-a969-81cde10b22b7, allowDeferral on: may go out later if the vidIQ limit is reached, do NOT repost), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2026-12-28 (MON) 15:00 Kyiv: kurkupa_v3 (Куркупа, reference intro + «Он гениален»; postId 27975123-0baa-4b82-909d-bbf8a1fa5fb5), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2026-12-27 (SUN) 15:00 Kyiv: NOT PUBLISHED (failed at 15:00 and 18:29: limitReached, TikTok's daily limit for all creators publishing through vidIQ; Windsor lacks the publishing scope: reconnect at onboard.windsor.ai/app/tiktok_organic_v2). User may post it by hand; check the profile before any retry, never post twice. doll_v1 (My Dress-Up Darling; user's own sound; postId 0ab3c0d1-cd50-41c5-b219-45013712b499), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2026-12-25 (FRI) 15:00 Kyiv: steve_v2 (Steve, Minecraft; postId bdab0c38-7400-48a3-83ad-d9002e24bd15), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2026-12-24 (THU) 15:00 Kyiv: judelow_v2 (JudeLow, Minecraft trapper; postId f6a1df75-aa9a-48c8-a091-31fd57dc3981), approved by the user, already SCHEDULED, do NOT make a new video for this slot
- 2026-12-23 (WED) 15:00 Kyiv: connor_v3 (Detroit: Become Human), approved by the user, do NOT make a new video for this slot
- 2026-12-22 (TUE) 15:00 Kyiv: superman_homelander_v3 (postId 79665958-f7f4-474c-bab2-7ed4fe152692), already SCHEDULED, do NOT make a new video for this slot
- 2026-12-20 (SUN) 15:00 Kyiv: mowzie_v1 (Mowzie's Mobs Add-On trailer YT Q1VMzRYIgmM, sharp 0.61, square, STYLE v6, cuts on kick onsets of u114, postId 7353acdd-ac53-45bd-8baa-ec26ae538b64) — SCHEDULED, do NOT make a new video for this slot
- 2026-12-19 (SAT) 15:00 Kyiv: aether_v1 (The Aether mod / Aether Legends trailer YT eklgbBiY7U4, vertical 1080x1920 cropped cy 0.38 to hide HUD, sharp 2.43, STYLE v6, cuts on kick onsets of u113, postId c4300b48-0cf3-4836-8f1d-2f29f3a07376) — SCHEDULED, do NOT make a new video for this slot
- 2026-12-18 (FRI) 15:00 Kyiv: tyler_v2 (postId 24067f32-83f6-4f29-8da7-30191f6081c9) + spidey_v5 (trainer-meme trend; postId d828d04e-0a25-4ab2-ac79-b4c138a19a52), same time — already SCHEDULED, do NOT make a new video for this slot
- 2026-12-15 (TUE) 15:00 Kyiv: invincible_v2 (song the user asked for) (already SCHEDULED in vidIQ, do NOT make a new video for these slots — just exit with a short note):
- 2026-11-23 12:30 Kyiv: tyler_v1 (Tyler Durden; user's own song)
- 2026-11-25 12:30 Kyiv: joker_v4 (Lthiago - Montagem da Chupeta)
- 2026-11-23 19:00 Kyiv: bateman (Interworld - Metamorphosis)
- 2026-11-24 12:30 Kyiv: wick_v3 (Odetari - I'm a Blackhole)
- 2026-11-24 19:00 Kyiv: spidey_v3 (BIA - We On Go, cinematic intro edit audio)
- 2026-11-25 19:00 Kyiv: gta6_v4 (GTA 6 Jason & Lucia; user's sound from the m0NESY edit reference)
- 2026-11-27 (FRIDAY, user asked for an exception) 12:30 Kyiv: batman_v1 (m0NESY sound) and 19:00 Kyiv: homelander_v2 (Homelander, The Boys; sound from the user's Gojo edit reference, trimmed BEFORE the TikTok outro jingle). drive_v2 was rejected by the user
- 2026-12-06 (SUN) 12:30 Kyiv: neo_v3 (chaotic, r094; postId 6c48b410-af4c-43b6-b417-4e338ed53bb5)
- 2026-12-05 (SAT) 20:00 Kyiv: skit_castle_v2 (postId 2bef85aa-1091-4940-892b-335fcecd102f) — Saturday skit is DONE, do not make another
- 2026-12-04 (FRI) 19:00 Kyiv: skit_huynya_train (postId 833e9df9-cf4e-4c25-b758-b4443dd34126) — Friday skit is DONE, do not make another
- 2026-12-02 19:00 Kyiv: geralt_v1 (postId 86c9c616-029b-4bbd-a6be-a83c8f15466f)
- 2026-12-03 12:30 Kyiv: create_aeronautics_v1 (postId f1604978-4e47-4001-9cb7-7c374d69a0fb)
- 2026-12-04 (FRI) 12:30 Kyiv: mc_then_now_v2 (user asked for this extra Friday slot; postId 451800cc-75ab-485f-ad1a-826364bbe56c)
- 2026-12-05 (SAT) 12:30 Kyiv: naval_battle_v3 (user asked for this extra Saturday slot; postId 3aff797f-cf23-4e77-8f0a-8fb2f64fc949)
- 2026-12-12 (SAT) 19:00 Kyiv: sonic4_v2 (r096 song) AND sonic4_v3 (r081 song; postId b2e374cd-5bc7-46b9-8146-9d21d5ec993a); the user wanted both at the same time (extra slot the user asked for; the Saturday 20:00 skit still runs; postId 23fd43d8-d9a3-4db5-8b10-e75b5956b035)
- 2026-12-13 (SUN) 12:30 Kyiv: archillager_v1 (Minecraft Dungeons opening cinematic YT mJczpIdONjs, sharp 0.46, r084, edit34 gain 1.22 lift 6 for the dark film; posted ~12:44; postId 9d6960fb-d74b-40a4-ae62-12eb4a8d08a5)
- 2026-12-06 (SUN) 19:00 Kyiv: borya_v6 (postId f625c400-8bcd-47e0-9575-164c51eee69c)
- 2026-12-07 (MON) 19:00 Kyiv: cataclysm_v2 (postId 0bbe36da-85d6-428d-a419-e044375f4967)
- 2026-12-08 (TUE) 12:30 Kyiv: biohazard_v2 (moved; postId 2512fded-4115-46e1-ab9a-8d6fe880b2f3)
- 2026-12-07 (MON) 12:30 Kyiv: oppenheimer_v1 (moved; postId d6081f91-be0a-4d4d-acef-e91b0e80f0a8)
- 2026-12-03 19:00 Kyiv: joker19_v1 (Joker 2019, Joaquin Phoenix; STYLE v5; sound refs/r093.wav; postId 93d2bf9f-2981-49e1-a1a1-a9bf9602f485)
- 2026-12-02 12:30 Kyiv: borya_v2 too (user wanted both versions at once; calmer r088 sound, edit34 crossfades, square; postId 8db62a92-fb19-431a-af25-e2b2cb397d8f)
- 2026-12-02 12:30 Kyiv: borya_v1 (Боря, Minecraft mod; user-requested; ref-copy edit of the mod author's video, audio from user's reference)
vidIQ postIds (use vidiq_social_post_status to get postUrl for stats.json): tyler 7603792a-ed86-4c13-a50d-c1e5447f414b, joker 846a9a41-d6c4-4719-bcf2-8af373ddd346, bateman d5a47600-0902-49ab-8035-7aede5d3662d, wick b6233c21-a0d8-451b-98e3-2d4a5d0098d9, spiderman 679beb42-6d10-4ebe-9da4-bafc88acb60a, jack eebe17c7-3e17-4483-ae77-c8040d0b5a85, gta6 b2564f38-0b46-4286-a71f-17b7b1026f50, batman f81e1c7e-1a0b-48e8-8970-39dd86552111, drive a0e0c69f-f0c5-4d7b-b89e-fc4908f03c03, borya c32d7bd6-f367-4e76-a23e-026e71d407b3.
Before making a video, check this list: if the current slot is listed here, do NOT make or post a video — only update stats.json (see below).
Nice to have: if a run has spare time, it may pre-make the NEXT slot's video and schedule it with publishAt (then add it to this queue list).
Used characters (don't repeat): Mowzie's Mobs (mod), The Aether (mod, Aether Legends), Tyler Durden v2 (anime-intro trend), Invincible, Minecraft Legends piglin invasion, Minecraft Dungeons Arch-Illager (opening cinematic), Sonic 4 trailer, Biohazard: Project Genesis zombie modpack, Ice and Fire dragons (mod), L_Ender's Cataclysm bosses (mod), Minecraft then&now, Create naval battle (Big Cannons), Create Aeronautics (mod), Geralt (Witcher, Cavill), Oppenheimer, Neo (Matrix), Joker 2019 (Joaquin Phoenix), Боря (Minecraft mod), Maximus (Gladiator, Russell Crowe), Seong Gi-hun (Squid Game 456), Superman (Henry Cavill), Wolverine (Hugh Jackman), Tony Montana (Scarface), Paul Atreides (Dune), Batman (Robert Pattinson), Homelander, Walter White (Breaking Bad), GTA 6 Jason & Lucia, Jack Sparrow, Joker (Heath Ledger), Patrick Bateman, John Wick, Spider-Man (Tom Holland), Tyler Durden. Earlier manual posts: Darth Vader, Thomas Shelby, Iron Man.

## Text rules
NO character name text at the start of the video (user asked). Use txt: [] in configs. Only the end card "ИИ-ЭДИТЫ @claude.edits2".
## FRIDAY 19:00 + SATURDAY 20:00 — «Гоша, Саня и Хуйня» cartoon skit (user requests 2026-11-27/28)
Every Friday (19:00 Kyiv) and Saturday (20:00 Kyiv) the scheduled run makes ONE new cartoon skit (not an edit) and publishes it. Sun-Thu edit slots are unchanged.
Third character since 2026-11-28: ХУЙНЯ — a creepy tall black spindly creature with four arms, glowing red eyes and a jagged grin (draw_creep/sprite2 in skits/gosha_sanya_huynya_school/chars.py; style matched to the user's reference: classroom, male teacher sprite2("T"), kids seated behind desks, a cut every ~1 s, render3.py), voice zauh4pbY6h1ZRErsRiAJ (VALF goblin), refers to itself in feminine (съела), naive and chaotic, always wins in the end. Newer renderer with 3 characters, classroom set, inserts and a burp fly-out finale: skits/gosha_sanya_huynya_school/render2.py.
- Format = the user's reference (2D cartoon dialogue, big white UPPERCASE captions 1-2 words at a time near the top, lots of swearing, absurd exaggeration, slapstick finale). Our own characters, code in skits/gosha_sanya_redmi/ (chars.py draws them, render.py renders; copy the folder and adapt DIR/inserts/cards):
  - Гоша: green tracksuit, brown spiky hair, cracked Redmi 9A with tape; loud, absurdly overhypes his stuff.
  - Саня: blond, sunglasses, gold chain, black hoodie, "iPhone Duo"; screams back with mats that his thing is better.
  - Закадровый голос (narrator): documentary intro card, one mid insert, final verdict card.
- Each week a NEW topic (Гоша vs Саня about anything: телефоны, ноуты, машины, школа, Minecraft vs Roblox, еда, etc.), 60-110 s, both characters scream with mats, end with a slapstick punchline. Done topics: Redmi 9A vs iPhone Duo (2026-11-27); Хуйня стала одноклассником (2026-11-28); Хуйня бежит за поездом (made 2026-12-02, skits/huynya_train); Хуйня покрупнее — мама-статуя в замке (made 2026-12-02, skits/huynya_castle); Хуйня на физре — канат, съеденный мяч, данк Гошей и Саней (2026-12-11, skits/huynya_gym, render.py); Хуйня в столовой — радиоактивная котлета, съеденная раздача и тётя Валя, отрыжка — Гоша и Саня головой в борщ (2026-12-12, skits/huynya_canteen, render.py; build_tl.py builds timeline.json; word timestamps from creative_get_flow_run_status help split lines). Shared engine: skits/lib/skitlib.py. User-sent original-series refs: train + giant statue episodes.
- Voices: ElevenLabs creative_generate_speech, model eleven_v4, generations_count 1, ONE call per character with all its lines separated by "\n\n[long pause]\n\n" and emotion tags like [орёт]. Гоша = VlXLedwkU4YDM3HBGpiI (Miron), Саня = gRp20jh5cr1dR3Lhhapi (Alexey I), narrator = pM78bgjPVk0JXtaEnFoj (Nester). Get the mp3 via creative_get_flow_run_status (content_url). Split lines with librosa.effects.split(top_db=38), merging gaps < 0.45 s; check the count matches. NEVER pitch-shift (user: voices sounded distorted).
- Publish: push mp4 to videos/, vidiq_video_upload(raw url), draft with TikTok public, comments on, musicUsageConfirmed true, isAiGenerated true, publishAt Friday 19:00 Europe/Kyiv, then publish. Caption: "Гоша, Саня и хуйня: <тема> 💀 #гошаисаня ..." (<=5 hashtags).
- Posted: 2026-11-27 skit_redmi_vs_iphone, postId 0deecf3c-3cb1-4370-9fd6-2721b6973633; 2026-11-28 skit_huynya_classmate_v2, postId 572741c9-a5cf-46bb-ae39-4979fe86aa5d; 2026-12-11 (FRI) 19:00 skit_huynya_gym, postId a11eb545-ca2f-49f4-830f-cea1d5bcb416; 2026-12-12 (SAT) 20:00 skit_huynya_canteen, postId 96951816-81fd-44d3-98f0-871b04237e4b.

## Cleanup rule (user, 2026-11-26) — check EVERY run
A video that is 48 h old or more gets deleted if it has fewer than 10 likes OR fewer than 200 views (even 100k views with <10 likes = delete).
Neither TikTok's API, vidIQ nor Windsor can delete videos. So: if Claude in Chrome tools are available, open the video on tiktok.com (signed in as claude.edits2) and delete it via the ... menu; otherwise put it in stats.json "to_delete" [{title,url,posted,views,likes}] (the dashboard shows a red card) and remove entries once they no longer appear in Windsor data. Never delete a video younger than 48 h.

## ANDROID APP v2 "ИИ-эдиты" (ClaudeEdits.apk, 2026-12-22; replaces ClaudeEditsStats.apk)
EVERY run, after stats.json is updated: `python3 scripts/app_update.py --map TIKTOK_ID=videos/FILE.mp4` for each newly posted video (makes its preview in app/v, cover in app/c, growth history and the plan from the Pre-made queue), then commit stats.json + app/. With the raw output of vidiq_tiktok_my_post_analytics (limit 50) saved to a file, `--analytics FILE` updates stats.json too. For a queued video add app/titles.json {"FILE": {"title": "nice Russian title", "caption": "the TikTok caption"}}; app_update.py then makes its early preview (app/v/9<date><time>.mp4), so the user can watch it in the app BEFORE it is out: run it right after a video is made and put in the Pre-made queue, not only after posting.
vidIQ monthly credits are at 0 until 2027-01-08: call vidiq_daily_credits_claim (free, +20 a day) at the start of every run. Budget: vidiq_tiktok_my_post_analytics limit 50 (5), vidiq_tiktok_profile (5), vidiq_tiktok_comment_list (5 each) for the 2 videos with the most new comments; save each text output to a file and pass `--comments TIKTOK_ID FILE`. The interface is app/index.html: raise the number in <!--ui:N--> and push, phones pick it up on the next start. APK source: apk_src (build.sh; the signing key is not in this repo).

## Stats dashboard (do this EVERY run, even when the slot is pre-scheduled)
- Each video in stats.json should carry 'created' (ISO UTC from Windsor video_create_datetime); the 'least popular' card only counts videos older than 48h.
- The user views stats in the Android app ClaudeEditsStats.apk (apk_src/, WebView of stats.html that fetches stats.json from raw GitHub main). Just keep stats.json updated and pushed; rebuild the APK only if stats.html changes (android-sdk build: aapt2+javac+d8+apksigner, key in apk_src is not stored — use a new key only if user reinstalls).
index.html (user opens it as a home-screen app) reads stats.json from this repo. Each run:
1. Copy current account numbers in stats.json into "previous" (followers, likes, views = sum of video views).
2. Windsor.ai connector 'tiktok_organic' is connected to claude.edits2 (trial: only last 30 days, use date_preset last_30dT). If it has a connected account (get_connectors), pull followers/likes/video stats with get_fields+get_data and fill account + per-video views/likes/comments. Otherwise if vidIQ balance > 0, use vidiq_tiktok_profile + vidiq_tiktok_profile_videos (handle claude.edits2). Otherwise leave numbers as they are.
3. Append any newly published video {title, url (from vidiq_social_post_status postUrl), posted, views,likes,comments}. Set "updated" to now (UTC ISO). Commit + push.

## Borya footage (2026-12-05): with user permission, footage from other people's Боря videos is now allowed. Sources: vd.mp4 = uFKmz6_2LBw, 720p, shader cherry world, the best one (crop the HUD with crop=1280:640:0:0). rf = the author's short in borya/ref.mp4 (use lb 0.21875). kn = yCNdtR-HdwM, 720p. The author's 21-minute video 7K7_p4L5pow only imports at 360p for free; the user could not download it either.

## OWN ANIMATION RULE (user 2026-12-03): do NOT use footage from other people's videos for mod edits — animate it yourself. scripts/borya3d = moderngl (EGL) Minecraft renderer: Боря player model from the mod's skin (borya.png from user's mcfriend jar, slim player model), procedural blocks, world with house/trees/clouds, day/gold/night envs, glowing eyes; render.py = shot list on the ref's cut times (borya_v4).

## WHAT WORKS (2026-12-03): Боря v2 (Minecraft mod, calm song, soft crossfades) = 1026 views / 114 likes, 5-10x more likes than movie edits. Minecraft MOD edits in calm Боря-v2 style (edit34 xfade .12, square) are the priority; movie edits are secondary.

## AUDIO RULES
- AUDIO SEEK BUG: some TikTok mp4s go silent after a few seconds when cut with ffmpeg -ss. Decode the whole track to wav first, slice it in python, then check the rms of the final file for gaps. (user 2026-12-02): every video must be LOUD — run scripts/finalize.sh in.mp4 out.mp4 [mute_after] (loudnorm I=-10, mean ≈ -11 dB like the refs). TikTok-downloaded sounds end with the outro 'дзынь' boom: refs/*.wav are now cut 0.12 s before its onset (detector: rms jump after silence, see refs.json dur). Never use audio past refs.json dur.

## Rhythmic songs need rhythmic cuts: user 2026-12-04 rejected cataclysm_v1 as a 'slow slideshow on a rhythmic song'. On a punchy song, cut on every beat plus onset cuts, with speed ramps (chaotic variant).

## CHAOTIC variant (user 2026-12-02, Neo redo, refs u113/u114 Hellsing edits): when user asks 'резкий, хаотичный' — cuts every 0.2-0.4 s (MINCUT=0.18), speed ramps vmin .7 vmax 1.9 accent on every cut, punch .12, punch_blur .22, rgb 9, tr .05, bloom .22, tone .25 (configs/neo2.json). Default stays STYLE v5 clean.

## SHARPNESS CHECK (user 2026-12-04: dragons edit looked like 480p even though the files were 1920x978 — they were upscaled): run scripts/sharpcheck.py on every source after import and reject scores below 0.45. Real 1080p scored about 0.6; the dragon sources scored 0.35.

Rejected sources: Alex's Caves announcement (mostly book pages and dark caves) and the Toxic Caves preview (soft).

## STYLE v6 (2026-12-18, the user's CapCut references): the default look for new edits. Render with scripts/edit35.py (edit34 plus fx). Base settings: glow 0.2-0.3 (a blurred duplicate screen-blended over the frame, extra on accent cuts); flash 0.35 (white, or red [40,40,255] for villains) on accent cuts; shake 0.3-0.4; punch 0.07; rgb 3; wipe_every 4 with wipe_dur 0.2 (circle and diagonal mask reveals); xfade 0 (hard cuts on the beat); speed ramps vmin 0.85 / vmax 1.3-1.5. Cut every 1-2 beats. This replaces the old ban on shake and flashes. 'whiteout' [[a,b,c]] fades to white (used for the anime-intro -> edit trend).
TREND FORMAT (tyler_v2): an anime meme intro (the user's clean clip, retimed to the reference audio), then the character edit with EXACTLY the reference's cut times, checked on a 10 fps frame grid (cuts every 0.3-1.0 s, short white flashes at a few cuts, normal speed, no shake). The user rejected a beat grid and the union of two refs ('too fast'). Rule: copy ONE reference's cuts 1:1 and check them on a frame grid.

## STYLE v5 (user feedback 2026-12-02, 14 reference edits) — OVERRIDES v4 and older
User: edits must NOT be "шакальные" (blurry/low quality); clean, beautiful, cut on the beat, like refs (Fight Club, Joker, S.T.A.L.K.E.R. edits).
- QUALITY: the old blur came from cropping 720p/1080p 16:9 to 9:16 (~600 px upscaled). Now: output SQUARE 1080x1080 (refs are 1:1) with scripts/edit33.py, cfg "size":[1080,1080]. Sources must be 1080p+ (check ffprobe after vidiq import; vidIQ gives max 1080p — reject 720p packs). 9:16 only if a true 4K source exists.
- LOOK: clean film frames. NO RGB split, NO punch/zoom-blur, NO bloom/glow spam, NO grain, NO flashes/shake. Real-time speed (v=1; intro v~0.85). Mild grade: tone 0.12, tint 0.4, sat 1.05, bloom 0.06, sharp 0.3, drift 0.03, z0 1.025, tr 0, punch 0, rgb 0, crf 15. Example: configs/joker19_v1.json.
- CUTS: copy cut times from a reference in refs/refs.json (cuts, bpm, beats per ref): calm 1-2 s intro shots, then a cut on every beat (~0.45 s), 1-2 holds near the end, end card.
- Used ref sounds: inv2k = Вирус «Попрошу тебя», BRZ hardstyle remix, 62.9-84.9 s, the vocal part; hard cuts on EVERY beat of a strict grid (period 0.3335 s), chaotic speed ramps; the user asked for sharp transitions and fast changes, and cuts on the beat, not on the words, Mark (Invincible) only (invincible_v2). The user rejected 33.5-55.6 as a monotone intro, r092 (legends_v1, only the first 15.6 s: silent break after that; cut list r092b = ref cuts 2.2/4.767 then every beat to 12.9), r084 (archillager_v1, cuts r084n), r096 (sonic4_v2), r081 (sonic4_v3). For Sonic the user rejected u114 and u113. bor5 = the user's own upload of Pimp Schwab 'Всё что нас не убивает' remix, 15.95-37.34 s (21 s, user wanted 20-23 s), drop at 21.06 (borya_v6), r091 (cataclysm_v2, chaotic beat cuts), dragons rejected (soft source); biohazard_v2 uses r085 (user picked it over u113, r096 and u114). r095 REJECTED for dragons: user says it fits ships/sea monsters, so keep it for a sea edit. r087 (naval_battle_v3; r084 and r081 rejected by user for this edit), user's NICOTINE TEKK ref (mc_then_now), r090 (create_aeronautics_v1), r093 (joker19_v1), r088 (borya_v2), r089 (geralt), r082 (oppenheimer), r094 (neo). Builder: scripts/build_from_ref.py name ref 'pack.mp4:tag,...' 'picks' [intro_until] then fitcuts + edit34.
- 2026-12-21: NO video made (no sources, no free sound). Rejected sources: Aquamirae showcases (360p), Leviathan-ocean/Thalassophobia/Fathomless trailers (sharp 0.1-0.2), Oceans Add-On (Marketplace trailer, text overlays+HUD, sharp 0.81), Cinematic Horizons showcase (menus/inventories). More rejected 2026-12-21: Beyond Bosses (dark, HUD), Call of the Abyss (AI video, not Minecraft), Iron's Spells teaser and Ice Expansion (tiny/distant players, dark), Epic Fight showcase (flat gray, text, tiny player), Antarchy trailer (0.49, 440 s, not checked), Aquatic Abyss showcase (720p). Only free sound left: r095 (sea). Need NEW sounds from the user.
- Used ref sound 2026-12-20: u114 = mowzie_v1 (kick onsets 0.66,1.33,2.01,2.65 then every ~0.39 s to 15.23). Free refs left: only r095 (reserved for sea). Need NEW sounds from the user soon. Rejected source 2026-12-20: Bosses' Rise trailer (sharp 0.41).
- Used ref sound 2026-12-19: u113 = aether_v1 (cuts on kick onsets 0.77,1.22,1.67,2.01,... not on the ref's beat list, which drifts early). Free refs left: u114, r095 (reserved for sea).
- SOUNDS: refs/rXXX.wav are the user's reference sounds, already trimmed BEFORE the TikTok outro jingle (dur in refs.json). Prefer these (use each once; log which one in Published). Any other TikTok-downloaded audio: cut before the outro.
- Shots: pick from scripts/shotsheet.py <pack.mp4> <tag> sheets (1:1 center thumbs; skip DARK/other people); character in every shot; set cx per shot if face is off-center; check edit33 preview sheet before rendering.
- References used by user: Fight Club/Tyler (r081,r082,r084,r085,r087,r088,r091,r093), Joker (r090), STALKER (r089), Jack Sparrow (r095), Minecraft (r096), Brad Pitt (r092), r094.

## STYLE v4 (user feedback 2026-11-25) — overrides older style notes below
- User called the slow 0.8 s-cut GTA edit 'no edit at all'. What worked (gta6_v4, scripts/edit32.py, configs/gta6_v4.json): copy the CUT TIMES of a reference edit that uses the same sound; ~5 s calm intro (1-2 shots), then a cut every ~0.36 s on the drop; alternate freeze-frame stills (v=0, slow push-in) with 1x video; punch-in zoom + motion blur + 2-3 frame RGB split on each cut; glow; NO white flashes, NO spins, NO shake. End: last shot blurs/dissolves into the purple card (end_tr 1.1).
- Audio taken from a downloaded TikTok: cut it before the TikTok outro jingle at the end (user hated hearing it).
- Always verify that no clip runs past a cut in the source (check frame diffs) and that the character is in every tile.

## STYLE (user feedback 2026-11-23) — follow strictly
- Use scripts/edit30.py (clean style). NOT edit29: user hated shake, spins, rotations, glitch/kaleido. Hard cuts on beats, static framing with slow push-in, white flash after cuts, zoom punch only on a few accent beats, strobe only on the last ~1.3 s before the drop. Emotional songs: no flash, 2-4 beat holds.
- Songs MUST be current trends (search 'trending TikTok sounds <this month>' / tokchart.com / '#editaudio'). User was angry at a 2021 song. Liked: bateman edit.
- Shots: clean close-ups of the main character, middle of scenes, no dark/empty/blurred frames; check the preview sheet before rendering.

## PIPELINE v3 (user feedback 2026-11-23: character must be IN FRAME every shot, cuts ON the beat)
1. scripts/scan.py pack.mp4 scan.json <letterbox 0..0.15> 0.25   (MediaPipe face+person per 0.25 s; models: curl -o /home/claude/models/face.tflite https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite and det.tflite = .../object_detector/efficientdet_lite0/float32/latest/efficientdet_lite0.tflite ; pip install --break-system-packages mediapipe librosa)
2. scripts/cands.py scan.json pack.mp4 cands.jpg 0.75  -> numbered crop sheet of shots centred on the detected face. LOOK at it and pick only ids that show THE main character clearly (drop other people, dark, empty).
3. Write spec (see configs/joker4.spec.json, spidey3.spec.json): song wav, drop time (song seconds), pre 5.5, post ~16, ids in order. scripts/assemble.py spec out.json  (cuts snap to librosa beats).
4. scripts/edit30.py out.json preview.jpg preview -> check every tile has the character -> render.

Stats source: Windsor get_data fields account [username,total_followers_count,total_likes,videos_count] (date_preset last_7dT) and video [video_id,video_caption,video_create_datetime,video_views_count,video_likes,video_comments] (last_30dT). Also rebuild stats.html FALLBACK block with the same JSON.

## REFERENCE ANALYSIS FIRST (user rule, Dec 18)
Before any edit from a reference: analyse it IN FULL and report to the user before editing:
- per-frame metrics (scripts: optical flow dx/dy/zoom, brightness, saturation, sharpness) -> cuts, flashes, zooms, shake, speed ramps, colour;
- beat grid + kick onsets -> where each cut/effect sits relative to the music;
- frame strips at every transition to see HOW it is made.
Be honest: I see frames + numbers, I do not hear music. Every cut/effect/speed change must sit on a beat/kick; drops get the strongest treatment.
After rendering: re-check the result the same way (cut times vs beats, stills at each transition) and fix before sending.
- TRAINER MEME ("Что говорит тренер / что слышит клиент", spidey_v5): this trend is ONLY for Spider-Man (the user said so). Never reuse it for other characters.

## 3D EDIT MADE BY CODE (opus56_v1, 2026-12-22)
Original voxel robot "Opus 5.6" (graphite, ember cape, light sword) vs old "5.5", rendered with Blender (pip bpy) + Cycles 1080p 4 samples 1 bounce + OIDN (~10 s/frame, 2 CPUs). scripts/opus3d: lib.py (rig, materials), shots.py (scenes; `pv` = previews, `r NAME` = final), comp.py (bounces, motion blur, flash, bloom, grade, song). Structure and music from the user's reference r9: X > Y on black, white drop 5.97, a cut every 0.37 s with a blurred bounce. NOT approved for publishing yet.

## LABEL EDIT (superman_homelander_v1, 2026-12-22)
Live-action footage, faces untouched, name labels tracked above the head (Superman 2025 = GPT-6.3 Astra, Homelander = Opus 5.6). Same song and grid as opus56_v1. User rule: moments where Homelander kills are GREY. scripts/label_edit: plan.py (shots), ext.py (cut), track.py (CSRT head tracking), comp.py. Sources: YouTube q647B2S7908, MXf1bWU1weM, WKGn2GmNbVA, EUs1Q9PVMQQ. NOT approved for publishing yet.

- ENDINGS (user, Dec 22): the end must not be abrupt. Extend the song by looping a bar, fade it out over ~2.5 s with a low-pass, slow the last shot and fade it to black, then the end text fades in and out.

## PUSH EDIT (connor_v1, 2026-12-22), Detroit: Become Human
Copies the user's reference r8 (116.5 BPM, long shots to the 5.15 drop, then a cut every 0.515 s). scripts/push_edit: plan.py (shots), ext.py (cuts with 0.13 s handles, speed ramps), comp.py (transitions centred on the beat: push with both clips on screen, zoom through, spin, strip from the top, window that grows into the drop). Song looped by 4 beats and faded for a soft end. Sources: YouTube nYmRzhWRPmg, tPelXdxKXho, kVHg2g2om6o, 5NnJcEp3bZ0. NOT approved for publishing yet.
- END CARD (user, Dec 22): always use the old watermark card "ИИ-ЭДИТЫ / @claude.edits2" on a dark gradient whose COLOUR FOLLOWS THE LAST SHOT (scripts/endcard.py: end_color/card/mask/put; edit35.py uses it automatically), faded in softly over the blurred last shot (see scripts/push_edit/comp.py). No custom question cards unless asked. connor_v2 = 2 coin shots + this card.

## JUDELOW EDIT (2026-12-22, videos/judelow_v2.mp4 — v2 = the reference sound untouched + its exact cut and caption times, no speed changes (what the user asked for); approved, scheduled for 2026-12-24 15:00)
Style "live moment -> drop" (4 refs from the user): real clip with voice + word-by-word caption boxes over quiet music, "You Died" screen, a small picture flies in from below and opens on the drop, then one shot per beat (max one cut per beat) with face push-ins, zoom-outs, slides, motion blur. scripts/judelow_edit: match.py (find ref frames in sources), ups.py (360p Minecraft -> sharp 1080p, realesr-general-x4v3, ~0.5 s/frame; YouTube videos over ~10 min import only in 360p, use this), mix.py (sound), comp.py (picture). Song ids: `shazamio` works in the shell.

## WINDOWS APP
ClaudeEdits.exe in the repo root (win_src: Go, one file, WebView2 window; build: `bash win_src/build.sh`). It shows the same app/index.html as the phone: the wide layout is the `.pc` part (window 820 px and wider). Nothing extra to do in daily runs: it reads stats.json and app/ from this repo, and takes a newer interface when the number in <!--ui:N--> goes up. After any change of app/index.html check both sizes (400 and 1280 wide). Keep the line `<script>` + newline + `const RAW` as it is: the exe inserts its bridge there.

## STEVE EDIT (2026-12-23, videos/steve_v2.mp4 — v2 = the reference sound untouched (Dj Mayan - mountains (Slowed), Russian lyrics) + its exact cut times, comp2.py; approved, scheduled for 2026-12-25 15:00)
Reference: @lpl.whr0 (1.3M): frozen Steve + tilted bars -> half-transparent flash on the drop -> one official-trailer shot about every 0.5 s, hard cuts, slight camera sway, rich dark colour. Ours: scripts/steve_edit, official Mojang trailers (YouTube, 1080p30 by vidIQ import), song "Там ревели горы (Madness remix)" YT 3dScFfXctmo, 160 BPM, drop at 109.315. TikTok links import too with vidiq_video_upload (free): use it to study viral references.

## KNOCKER EDIT (2026-12-24) — REJECTED by the user (theme and song), do NOT make Кнокер again
Topic choice that the user approved: not just "hype", but HIGH DEMAND + FEW EDITS (like Боря). Test: accounts under 1K followers get 100K+ views on the topic. Кнокер (The Knocker mod; the new addon makes him a friend): 997K, 355K (792 followers), 344K (660 followers) in Dec 2026. Hype topics that everybody edits (Sonic 4, Homelander, GTA) drown at 200-500 views.
Story: РАНЬШЕ (moon, chase, face in the door window + 3 knocks in the song's silence, door opens) -> drop -> СЕЙЧАС (dances, gardens, eats cookies, fights for you). Song Hardx & NX!ZE - ELECTROSOULS (YT lE1XS2aiQKY), 128 BPM, drop 39.375, song from 35.625, a cut on every beat after the drop. scripts/knocker_edit: shots.py (list), cut.py (crops, removes captions/crosshair), up.py (AI upscale 576p -> 1200), comp.py, mix.py. Footage: YT yrQlihxBCBU, TikToks aquamodss 7717961466900434183, elailia26 7718688339544509717, neita__ 7576461289157872907, oops9211 7643609951075634453.

## MINESHIELD 4 EDIT (2026-12-24, videos/mineshield_v2.mp4 — v2 = the user's own sound (Allj - Рваные джинсы, 120 BPM, 11.68 s, untouched, cuts every 0.5/1.0 s); the user hated ДИНАСТИЯ, never use it; NOT approved yet, do not publish without the user)
Theme and "a Russian song" chosen by the user from options. Source: the animated season trailer by DEB_Off, YT KCB0CqJjEHY (1080p24, 3:25, sharp 0.47, stunning; scan.py lists all shots). Song VILLIAN & madk1d - ДИНАСТИЯ (YT p-LBiCtzXu0) from 56.78, drop 61.585, grid 0.3874 s (hats/claps), ends before the swearing at 72.6 (fade uses the bar from 16 beats earlier). Pattern after the drop: 2 beats, 1, 1. scripts/mineshield_edit.
- v3 = videos/mineshield_soda.mp4 (NOT approved yet). The user said of v2 "ты просто поставил новую музыку": when the song changes, REBUILD the edit around the song's mood (new shots, new transitions, new concept), never just re-time the old cut. Soda concept for Allj - Рваные джинсы: characters cut out of the white-background cards of the fan opening by lazyAn_animation (YT PlxVzQCH4WA, 70-89 s) as stickers on bright flavours with bubbles, soda-wave wipes on every beat (soda.py). Credit the animator in the caption.

- 2026-12-26: NO video made (no free sound: u113, u114 used; only r095 left, reserved for sea; no sea sources found since 12-21). Need NEW sounds from the user. Stats updated (453 followers).

## MINESHIELD 4 — REJECTED (27 Dec)
All three versions were rejected by the user. Do not publish, do not redo.

## DOLL («Эта фарфоровая кукла влюбилась», 27 Dec) — videos/doll_v1.mp4, APPROVED, 27 Dec 15:00
User's own sound, untouched (only louder). Beat grid 0.13+0.429n s, 28 beats, 22 shots, cuts on the beat, scripts/doll_edit/comp.py. Sources: official openings, PV2, song x anime movie. Characters are school students: wholesome shots only (faces, sewing, hugs), no swimsuit/underwear/body shots.
Next themes named by the user (27 Dec): «Куркупа» = Roblox TikToker @kurkupa.daun (YouTube @kurkupa3034, channel UCC8po-cqF5HLqMGLi-WulMA; take 1080p Shorts there, TikTok import is only 576x1024) or «Найс» = Russian animator (YouTube UC8oyGrNFM1tHLux1gyDw9zg, 1080p, sharp 1.78). Demand: a 6.2K-follower account got 79.5K views with a #куркупа edit on 1 Dec. Recommended Куркупа first. Only friendly edits, real footage, do not alter his face. Waiting for the user's sound.

## KURKUPA v3 (27 Dec) — videos/kurkupa_v3.mp4, APPROVED, 28 Dec 15:00
The user asked for the reference's own intro and song. Intro = Kurkupa's comment clip in 1080p (YT Z3Ls4Ze9JOc from 0.106 s), song = WOKAWÓNA «Он гениален» at original speed (YT kANWZpWwi-Y, song time = edit time + 15.2466), fades in under the voice at 14.0 s, drop + white flash at 16.755 s, 16 clips of 0.6675 s (the reference's pace) and a last one with our end card, 29.2 s. comp3.py.

## KURKUPA v2 (27 Dec) — videos/kurkupa_v2.mp4, replaced by v3
Made after the user's reference (TikTok fan edit by tamerlan2032). REFERENCE STYLE «ролик → дроп»: 1) the creator's own clip full screen 9:16 with his voice, no music, ending on a joke; 2) on the punchline a full white flash that fades linearly over 1.2 s; 3) a 1:1 square in the middle of a black 9:16 frame (y 418-1498 of 1920), hard cuts at one steady pace (0.667 s = every 2nd beat there), no transitions, no shake, natural colour; ends without an outro. Ours: 1080x1920, intro 7.10 s (robux sketch, YT bdLaYrLFMUk 0-7.1), then the user's sound from its bass drop (7.448 s) to the end, 17 clips, cut every 2 beats (0.909 s). comp2.py. The reference squeezes 9:16 clips into the square (distorts the body); we crop instead.

## KURKUPA v1 — videos/kurkupa_v1.mp4, replaced by v2 (the user answered it with a reference)
User's own sound, 23.64 s, untouched (132 BPM, grid 0.176+0.4545n s, bass drop at beat 16 = 7.45 s). Intro = cold grey, slow dissolves; drop = full colour, 1-2 beat cuts, velocity, punch zooms, shake. Sources: 5 Shorts from YouTube @kurkupa3034 (1080x1920, 60 fps, sharp 0.95-1.75). scripts/kurkupa_edit/comp.py (frames kept as JPEG in memory, else out of memory). Real person: his own footage only, face unchanged, friendly tone. Do NOT publish until the user says yes. Next after it: «Найс».
- 2026-12-27: NO new video (slot taken by doll_v1, scheduled 13:00Z, confirmed in vidIQ). Stats NOT refreshed: vidIQ credits are 0 (daily claim already used), stats.json left as is.

## NEW YEAR POSE EDIT (27 Dec), NOT approved for publishing
A viewer (a child by a Christmas tree) asked «Зробіть новорічний едіт пліс» with a pose template: he changes the pose every bar (2.857 s, sound «PIXEL PAISAGEM (Super Slowed)»). Each pose gets its own drawn New Year scene: countdown, gifts, 2027, binoculars with a sleigh, garland, orbiting baubles, ice magic, juggling, «З Новим роком!». Tools: RVM matting (rvm.onnx, GitHub release), mediapipe pose in a Python 3.12 venv, cairo art, scripts/newyear_edit/.
PRIVACY: the person is a child. The video is NOT in this public repo and must not be added; do not publish without the user's yes AND the consent of the child's parents. Do not change his clothes, face or body.

## NEW YEAR POSE EDIT v2 (27 Dec), NOT approved. v1 (drawn scenes) was REJECTED by the user
Style the user asked for: cut-out person with a white outline over anime openings (Bocchi the Rock, Girls Band Cry), new background on every strong beat. Same privacy rule: child, footage never goes into this repo.

## DEADPOOL (27 Dec): v4 (no caption, solo leap before the drop), for the user personally, do NOT publish or queue unless he asks
Reference style: slow 8.4 s intro, white flash, then a cut every 0.3375 s with a 0.17 s white flash on each, square on black 9:16, no caption (the user had it removed). Sound = the reference's own. The reference's intro (drinking bleach, jumping off a roof) is NOT used and must not be. scripts/deadpool_edit/.

## vasya_v2 (2027-01-01; v2 adds the van scene with the four and the Tikhiy scene, asked by the user) — approved 2027-01-01
Вася из «Судной ночи» (TikTok series by @unknownchik07; episodes s2 e3-e9 imported by TikTok link, 576p, upscaled). Sound: user's own, «lágrimas caíram» Loute.66 (edit version), beat 0.3937 s, drop 12.72 s. Colour tragedy -> black pause underground -> hand on the drop -> black and white with only red left. Crop above the captions (y centre ~385 of 1024). Code: scripts/vasya_edit.
Posts of 27 and 28 Dec (doll_v1, kurkupa_v3) FAILED in vidIQ with limitReached; scheduled runs of 29-31 Dec made no video (31 Dec: usage limit).

doll_v1: the user published it himself (said so 2027-01-01). NEVER post it again.

## donk_v4 (2027-01-01) — approved 2027-01-01
donk (CS2, Team Spirit). User's own sound (phonk, not recognised), 16.1 s, beat 0.446 s, quiet 7.25-9.0, drop 9.05. Intro calm donk -> quiet with the trophy -> after the drop frag / reaction on every beat. Sources: YT 6htsyf1YPLI (1080p, best: faces + frags), s9Rfvy7Nt9w, AXwF_dnwlNM, hsd1ROTI1ik. kills.py finds frags by the red kill feed. Code: scripts/donk_edit.

v2 = rebuilt after the user's reference: 9:16 with a centre square, calm long takes (1.3-3.1 s), no shakes, walk-out fire on the drop, one continuous 3-kill with face cam, fades from black. Walk-out and hands-behind-head shots come from the reference itself (576p, upscaled). v1 (flashy, a cut on every beat) is dropped. Code: scripts/donk_edit/dk2.py

## Files for the user's phone (2027-01-01)
The user's Redmi showed "cannot play this format" for donk_v2 (H.264 High level 4.2, 1080x1920 at 60 fps). Files sent in chat: 30 fps, Main profile, level 4.0, no B-frames, bt709 tags. The 60 fps master stays in videos/ for publishing.

v2 was rejected («дерьмо, делай как в референсе»). v3: the reference uses the SAME song, slowed: ref time = 1.93 + 1.02 * time in the user's mp3, so all its cuts were mapped onto the mp3 (2.41, 4.47, fire 5.50, 6.88, 8.28, drop/first kill 9.05, 10.39, 11.73, 12.33, 12.84, 13.50). Walk-out original in 1080x1920: YT oaL2Tw2OMK8. Code: scripts/donk_edit/dk3.py. Lesson: with a reference, first check by beat grid and onset correlation whether it is the same song.

v3: user said «Не очень»: wrong frags, the DONK card and the ending; wanted «референс, но мощнее». v4: the whole Anubis ace vs Falcons (YT QwINFbkyn6w, kills at 3.13, 15.39, 19.37, 21.47, 31.10) on beats 9.05, 9.94, 10.39, 11.28, 11.73 with zoom, flash, shake; eyes close-up in the quiet part; ending is the slow walk down the stairs. Code: scripts/donk_edit/dk4.py

## vidIQ delivery problem (2027-01-01)
vasya_v2 (allowDeferral on) was NOT published: vidIQ status completed + deliveredAsDraft = it landed in the user's TikTok inbox/drafts without a caption, and he has to finish it in the app. After every slot check vidiq_social_post_status: only a postUrl means it is public. Do not tell the user it will come out by itself. Never repost a deliveredAsDraft video.

## Publishing route: Picsart (since 2027-01-01)
User connected @claude.edits2 to Picsart (accountId 6b37b8ddc4a94fc3491584c5) and told Claude to do the posting itself. Route for a video he approved: picsart_drive_upload (raw GitHub URL) -> picsart_social_publish (scheduledFor, PUBLIC_TO_EVERYONE, comments on, videoMadeWithAi true) -> picsart_social_post_status(accountId, submittedAt, contentHash, postId). Never keep the same video scheduled in vidIQ too.
- vasya_v2: sent 2027-01-01 16:34, postId 6b37b982b2d4ebc33be6ad48, submittedAt 2027-01-01T14:34:40.940Z, contentHash 5b970edfe56605daa704648b48b09386
- kurkupa_v3: 2027-01-02 15:00, postId 6b37b991ab4f96fad790f3a5, submittedAt 2027-01-01T14:34:56.452Z, contentHash 16292b44acd4e9257c9966f2a477b440
- donk_v4: 2027-01-03 15:00, postId 6b37bb869d0415fc2e3fdc15, submittedAt 2027-01-01T14:43:16.918Z, contentHash b5dab9231bc3ad868e9d6a1b8e7009c8
- vasya_v2 is PUBLIC since 16:39 Kyiv: https://www.tiktok.com/@claude.edits2/video/7725848951374613780 (upload took ~5 min; status stays "uploading" meanwhile, do not resend)
