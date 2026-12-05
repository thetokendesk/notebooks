# A 60-second animated story episode in Google Flow

Pip, a little delivery drone who is afraid of heights, has one last gift to deliver on Christmas Eve. Eight shots, one
character who looks the same in every shot, a score, about a minute. Everything runs in the browser on a Google AI Pro
plan.

## The map

| Step | What | Where | Credits on our run |
|---|---|---|---|
| 1 | The character | Flow > Characters (Nano Banana) | 0 |
| 2 | One start picture per shot, the character referenced with `@Pip` | Flow, Image | 0 |
| 3 | One 8-second clip per shot from its picture | Flow, Video > Frames, Veo 3.1 - Lite, x1 | 10 a clip, 80 in all |
| 4 | Download each clip at 1080p (upscaled) | the clip's download menu | 0 |
| 5 | A score for the episode | Flow Music, Producer | about 5 Flow Music credits |
| 6 | Join the clips with the score under them | any editor (CapCut, iMovie, DaVinci Resolve), or `join.sh` below | 0 |

Google AI Pro gives 1,000 Flow credits a month plus 50 a day. One episode used 80.

## Step by step

1. **Character.** New project > Characters > describe it (`prompts.md`, step 1). Name it and give it a line of
   personality. It is saved for every project.
2. **Pictures.** Click the prompt box, type `@` and your character's name, pick it, then write the shot. Check the
   settings chip says **Image** and Nano Banana before you press Enter: on Video the same prompt makes a clip and
   costs credits. Make two per shot and keep the better one.
3. **Clips.** Settings chip > Video > Frames > 16:9 > Veo 3.1 - Lite > x1. The chip shows the cost (10 credits) before
   you generate. Click Start, search your picture by its caption, Add to prompt, write the motion, send. All eight can
   run at once; ours took about 2 minutes.
4. **Download.** Open each clip > download > 1080p upscaled (free).
5. **Score.** In Flow Music, ask the Producer for an instrumental about 10 s longer than your episode (`prompts.md`,
   step 4). Download it as WAV.
6. **Edit.** Put the clips in order, trim each to about 7.5 s, crossfade 0.4 s, lay the score under them, fade in and
   out. Keep the clips' own sound low (we used 22%). `join.sh` does exactly this with ffmpeg.

## Rules worth keeping

- One original story and character of your own. YouTube does not pay for "generic, repetitive, or template-based"
  videos, which includes look-alike AI episodes made in bulk.
- A cartoon made for children has to be marked Made for Kids on YouTube, which turns off personalised ads and comments.
- Flow puts an invisible SynthID mark on everything it makes.

## Files

- `prompts.md`: every prompt, in order.
- `join.sh`: the edit in one command (`bash join.sh clips/ score.wav episode.mp4`).
