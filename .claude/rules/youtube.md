---
paths:
  - ".claude/skills/guiones/**"
  - ".claude/skills/animacion/**"
  - ".claude/skills/wrapped-animation/**"
  - "experiments/animacion/**"
---

# YouTube: what goes up and how

Ricardo asked for these rules on 22 Dec 2026, from Everygen's article [«How to Start a Faceless YouTube Channel in 2027»](https://x.com/everygen/status/2135135509118886125) and [its project prompt](https://everygen.ai/blog/how-to-start-a-faceless-channel-in-2027). Everygen sells the AI voices and pictures the article recommends, and its income and search figures are not checked. What YouTube requires is cited to YouTube Help, read that day. The register of uploads, the state of the channel and what does well in search are in `~/agua-gdl-notes/projects/videos/youtube.md` (private).

Claude drafts the upload sheet; Ricardo uploads, or says yes to that upload. Changing the channel's name, picture or settings, and hiding or deleting a video, each need his yes.

When any film is finished, a test build included, open it for him in QuickTime, always and without asking (Ricardo, 22 Dec 2026): `open -a "QuickTime Player" FILE.mp4`. He does the reviewing.

## Every video

1. **A new subject, never the same film twice.** Read the register first. A corrected render replaces the earlier one: tell Ricardo which upload to hide, and don't leave both public. A series can share its look and its opening; each episode needs its own story. YouTube won't pay a channel whose videos feel «interchangeable from video to video» ([policy](https://support.google.com/youtube/answer/1311392?hl=en)).
2. **A human voice: Ricardo's.** No stock AI voice, and no silent film: YouTube's own examples of what can't earn include «scrolling text with minimal or no narrative, commentary, or educational value» (same page). A film made of text slides gets his narration before it goes up.
3. **The picture moves.** Real footage first, then graphs that draw themselves and documents that zoom. A still photo or map never fills 10 seconds with nothing moving over it: bring in a graphic or cut to another image. `armar.py` zooms documents and background photos by default (1 to 1.06 over the block; `[1, 1]` keeps one still) and Ricardo's own take when the block sets `zoom`. The painted map stays still unless it is a flight (.mp4). In a long film, stills zoom slowly (100 to 110 %).
4. **A story with a side.** Told from the neighbours' side, never as a list of facts, and, except in a useful Día (who to call, how to leave a record), it sets straight something people get wrong or were told wrong. Real facts only; `.claude/rules/evidence.md` and `/guiones` (steps 2 to 6) govern, long films included.
5. **The first minute gets the best material:** the hook, the strongest footage and the document that proves it. No logo or title card before the hook.
6. **Ask for the subscription once, early, with a reason to come back.** In a long film he says it after the hook, within the first two minutes: «Aquí leemos los papeles del agua, uno por uno. Suscríbete si quieres ver el siguiente; es la única vez que te lo pido». In a Short it goes on screen, right after the hook («Suscríbete: aquí leemos los papeles del agua»), because the voice is already at its word limit.
7. **Music low:** about −24 dB under the voice. AI-generated music has to be disclosed (below).

## Choosing a long film's subject

The Días follow their own ranked bank and Ricardo's order (`/guiones`).

1. Search YouTube for what people type («agua sucia Guadalajara», «crisis del agua Guadalajara»), not for our terms. Note views, age, length and the size of the channel.
2. Look for small channels that are winning there, not only the news outlets.
3. Open their most viewed videos and find the subject that did well and they rarely cover. Of those, take the one our documents answer better than anyone.

Offer Ricardo three subjects; he picks. Write what won, with the date read, in the register, and read it again when it is over a month old.

## Shorts and long films

- A Día (vertical, 60–90 s) goes up as a Short. **Every Short runs at least one minute** (Ricardo, 22 Dec 2026: TikTok pays only for videos of a minute or longer), with more to tell and never padding. Views in the Shorts feed don't count toward the watch hours ([eligibility](https://support.google.com/youtube/answer/72851?hl=en)): only videos that aren't Shorts build those. We make ours horizontal and narrated.
- Several Días on one subject can become a long film with new narration that joins them. Días pasted one after another are not a new video.
- Never two uploads on the same day, Shorts included. The Días keep Ricardo's three a week; long films, two a week at most in the first month. After the fourth long one, compare them before making the next.

## The upload sheet

Write it in the register and give it to Ricardo with the render's path:

- **Title:** three to choose from. Each names Guadalajara and the problem in the words people search for, then the contradiction or the time: «Agua sucia en Guadalajara: …». Never a file name («panel aguagdl 4k») or a title another upload already has. Nothing the video doesn't show, and no word `.claude/rules/vetos.md` rules out.
- **Thumbnail:** made for the video, never the closing card or a frame YouTube picks. One style for all: the subject takes about a third of the frame, the background shows what it is about, and three to five words in sentence case can be read on a phone. Brighter than the video. No private person's face.
- **Description:** the first two lines carry the most surprising true fact in the video; then what it covers, the sources with their links, aguagdl.com, the subscription line and a question about the viewer's colonia.
- **Subtitles:** in Spanish, drafted from the script. Ricardo corrects them against what he said before they go up.
- **«AI use»** ([what YouTube asks for](https://support.google.com/youtube/answer/14328491?hl=en)): «Yes» when AI made or changed something that looks real (a place, a scene, a person, a voice that isn't his) or made the music. «No» for graphs, drawn maps, colour, grain, subtitles, or a script or thumbnail made with AI help. The article says always «Yes»; YouTube doesn't ask for that. We don't make realistic AI scenes of Guadalajara, its water or real people at all: a viewer could take them as evidence.
- **Check before giving it to him:** the film has sound (`ffprobe` lists an audio stream and `volumedetect` isn't silence), its title isn't in the register, nor its subject (unless it replaces that upload or joins those Días), and every figure in the title, thumbnail and description is in the script's sources.

After it goes up, add its row to the register: date, link, subject, title, thumbnail. A week later, add views, average time watched and subscribers gained.

## The channel

Agua GDL is at [youtube.com/@aguagdl](https://www.youtube.com/@aguagdl), created on 22 Dec 2026: upload there, not to Ricardo's personal channel (check which channel Studio shows first). It has the azulejo logo as its picture, a banner with the name small and centred (phones crop the sides), the link to aguagdl.com and a two-paragraph description: what you get here and why subscribe. The description says that we are neighbours and not a government office. The kit (banner, picture, texts) is in `experiments/canal-youtube/`.

## Money

- To earn from ads a channel needs 1,000 subscribers and 4,000 watch hours in 12 months, or 10 million Shorts views in 90 days. From 1 Feb 2027 a new channel needs 8,000 hours or 20 million ([YouTube's notice](https://support.google.com/youtube/answer/12843009?hl=en)). Getting paid is not the goal here: never pick or stretch a subject for it.
- Whether to turn ads on is Ricardo's decision: an ad from a party or a government could run on our video. If he does: only the ad before the video, with mid-video ads off on every upload, the automatic ones too.

## In the article, not for us

Sleep videos, a faceless channel, an AI narrator, voice for only half the video, the same 20 pictures on a loop, and the Everygen plan. Ricardo's face and voice, real footage and official documents are what no other channel can copy. Don't sign up for or buy a tool without his yes.
