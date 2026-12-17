# 🎙️ AI Voice Cloning: VoiceClone Studio

Clone **your own voice** from a short recording, type any script, and get a clean, studio-quality voiceover with timed captions. It's free and open source, and it runs entirely on your own computer: no subscription, no uploads to a third-party service.

![VoiceClone Studio screenshot](docs/screenshot.png)

---

## What is it for?

Recording a voiceover takes time. You need a quiet room, several takes, and a re-record every time the script changes. VoiceClone Studio lets you record **once** (30–60 seconds), then generate any narration in your own voice whenever you need it.

Typical uses:

- **Short videos** for Instagram Reels, YouTube Shorts and LinkedIn, narrated in your own voice without re-recording each one
- **Fixing one line** in a finished voiceover without re-recording the whole thing
- **Tutorials, course lessons and product demos** that need consistent narration
- **Cleaning up a phone recording.** The *Enhance a recording* tab removes noise and hum and gives a podcast-style sound.
- **Captions for free:** every generated voiceover comes with an `.srt` subtitle file timed to the speech

> I built this for my own content: the voiceovers on my Instagram [@geetika.ships.ai](https://www.instagram.com/geetika.ships.ai) and YouTube [@geetika.ships_ai](https://www.youtube.com/@geetika.ships_ai) are made with it, and labelled as AI voiceovers.

---

## Features

- **Voice cloning** from a 10–60 second sample, using [Chatterbox](https://github.com/resemble-ai/chatterbox) by Resemble AI
- **Energy** and **pacing** sliders, from calm and natural to lively and expressive
- **Pronunciation fixes** for names and terms (for example `Geetika = Geethikaa`). Captions keep the real spelling.
- **Pause tidy-up** that shortens long, unnatural gaps between phrases
- **Studio enhancement** with ffmpeg: noise and hum removal, de-mud, presence boost, de-esser, compression, and loudness set for social video (−14 LUFS)
- **Caption file (.srt)** timed sentence by sentence, ready for CapCut, Premiere, DaVinci Resolve or YouTube
- **Enhance a recording** tab to clean up any voice recording, cloned or not
- **Consent check:** the app won't generate until you confirm the voice is yours or that you have permission

## How it works

```
 Your sample ──► light clean-up ──► Chatterbox voice model ◄── your script (split into sentences,
 (10–60 s)        (ffmpeg)               │                     pronunciation fixes applied)
                                         ▼
                              one clip per sentence
                                         │
                              pause tidy-up + join
                                         │
                      studio chain (ffmpeg) ──► voice.wav  +  captions.srt
```

---

## Install (one time)

You need **Python 3.11** and **ffmpeg**. A GPU is optional (see [Speed](#speed)).

**1. Install ffmpeg**

| System | Command |
|---|---|
| macOS | `brew install ffmpeg` |
| Windows | `winget install ffmpeg` (then open a new terminal) |
| Ubuntu / Debian | `sudo apt install ffmpeg` |

Check it works with `ffmpeg -version`.

**2. Get the code and set up Python**

```bash
git clone https://github.com/geetiks21-gif/AIVoiceCloning.git
cd AIVoiceCloning

python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The first time you generate, the app downloads the voice model (about 2 GB) from Hugging Face. After that it works offline.

## Run the app

```bash
python app.py
```

Open **http://127.0.0.1:7860** in your browser. The app only listens on your own computer.

---

## How to use it

### Tab 1: Clone & generate

1. **Voice sample:** upload a 10–60 second recording of your voice, or record one with the mic button. A good sample matters most; see [Recording a good sample](#recording-a-good-sample).
2. **Script:** type or paste what the voice should say. Long scripts are fine; the app works sentence by sentence.
3. **Pronunciation fixes (optional):** if a name or term comes out wrong, add a line such as `Geetika = Geethikaa` or `RAG = rag`. The left side is what you typed; the right side is a spelling the model says correctly. Captions keep the left side.
4. **Energy:** around `0.7–0.8` sounds lively and natural. Go higher for excited, lower for calm.
5. **Pacing:** around `0.35–0.45`. Lower is livelier and faster; higher is slower and more deliberate.
6. Leave **Clean the sample first**, **Shorten long pauses** and **Studio enhancement** ticked.
7. Tick the **consent** box and press **Generate voice**.

You get a **Result** you can play and download (WAV), plus a **Captions (.srt)** file. Drop both into your video editor.

### Tab 2: Enhance a recording

Upload any voice recording and press **Enhance**. You get the same studio chain: less noise and room, clearer voice, and a consistent loudness level. It's useful on its own for phone recordings.

### From the command line (optional)

```bash
python clone_cli.py --sample my_voice.wav --script script.txt --out voiceover.wav
# options: --energy 0.7 --pace 0.4 --fix "Geetika = Geethikaa"
```

This writes `voiceover.wav` and `voiceover.srt`.

---

## Recording a good sample

The clone copies everything in your sample, echo and background noise included. Five minutes of care here makes the biggest difference.

- **Room:** small and soft. Curtains, a bed or a wardrobe full of clothes soak up echo. Avoid empty rooms and bathrooms.
- **Noise:** fans, AC and notifications off.
- **Phone:** hold it 15–20 cm from your mouth, slightly to the side, and use the highest quality setting your recorder offers (48 kHz if possible).
- **Delivery:** speak the way you want the clone to sound. Smile, keep the energy up, and talk at your natural pace.
- **Length:** 30–60 seconds of continuous speech.

Sample text you can read:

> Hi, I'm [your name]. I work on [your field], and I love building things that solve real problems. Today let's talk about something every engineer has faced: a system that's slow, and nobody knows why. What do you check first? The trick is to measure before you change anything. Once you have the right data, the answer is usually simple. Thanks for listening, and see you in the next one.

**Tip:** if your own name still doesn't sound right after a pronunciation fix, you can cut the name from your real recording and splice it into the generated audio in any editor. It's your real voice, so it always sounds right.

## Speed

| Machine | Roughly |
|---|---|
| NVIDIA GPU | faster than real time |
| Apple Silicon (M1/M2/M3) | near real time |
| CPU only | about 1 minute of processing per 8 seconds of speech |

## Troubleshooting

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Install ffmpeg (see Install) and open a new terminal |
| A word or name sounds wrong | Add a pronunciation fix, or re-generate; every run comes out slightly different |
| One sentence sounds odd | Generate again; keep the best take |
| Voice sounds echoey or muffled | Re-record the sample in a softer room, closer to the phone |
| Too fast or too slow | Adjust **Pacing**; don't speed the audio up afterwards |
| Model download fails | Check your internet connection and access to huggingface.co, then try again |

---

## Use it responsibly

- Clone **only your own voice**, or a voice whose owner has clearly agreed. The app asks you to confirm this every time.
- Never use a cloned voice to impersonate someone, mislead people, or get around voice-based security.
- Every generated file carries Resemble AI's inaudible **Perth watermark** marking it as AI-generated. Don't remove it.
- When you publish, **label it as an AI voiceover**. YouTube and Instagram both have a setting for this.

## Credits and licence

- Voice model: [Chatterbox](https://github.com/resemble-ai/chatterbox) by Resemble AI (MIT)
- Audio processing: [ffmpeg](https://ffmpeg.org)
- UI: [Gradio](https://www.gradio.app)

MIT licence. Made by [Geetika Sharma](https://www.linkedin.com/in/geetikasharma-work), AI Architect.
