# What our run took (28 Nov 2026)

Song: "Out of Office", Flow Music take 2. Section: verse 1, pre-chorus and the first chorus, 8 shots (lines 0-13).
Agent: Antigravity from its command line (`agy --print`), Gemini 4 Neon (High), AGENT.md pasted as the message.

| Step | Where | Time | Cost |
|---|---|---|---|
| 1 Song | Flow Music, Producer chat | about 35 s a take | 10 Flow Music credits (2 takes) |
| 2 Singer + 8 pictures | Flow, Nano Banana 2.1 | a few minutes | 0 credits |
| 3 Voice split + line timings | Colab T4 | 3 min 20 s | 0.03 units |
| 4 Takes (pictures + voice slices) | Mac | 4 s | free |
| 5 MiniMax H3, 8 takes, 1,638 frames | Colab A100 80 GB High-RAM, 10.99 units/h | 31 min (setup 5 min 12 s, takes 25 min) | about 5.2 units |
| 6 Cut | Mac | seconds | free |

Takes on the A100: 78 to 278 s each (about 0.9 s a frame), 59 to 67 GB of GPU memory at peak.

Result: `music-video.mp4`, 74.5 s, 1344x768, 24 fps, the song as the sound.

What went wrong, and what we did:
- Colab answered "Service Unavailable" for nearly every G4 and 80 GB A100 from 2:50 to 7:18 AM ET (one free at 6:16 and 6:47). We asked every few
  minutes; nothing is charged while it says no.
- One A100 came back as the 40 GB card; the agent read `nvidia-smi` and stopped it within 20 s.
- The agent's quota ran out once after about an hour of retries and polling ("Individual quota reached ... Resets in
  24m"); it reset, and the third run did steps 5 and 6.
- Colab spent in all: about 5.8 units, including two machines given up while waiting (0.53).

Agent tokens over the three runs: 438,069 input, 57,392 output, 33,362 thinking, 7.9 M cached reads.
