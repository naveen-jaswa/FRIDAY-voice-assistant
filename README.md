# FRIDAY — A Local Voice Assistant

A Python-based voice assistant inspired by Marvel's F.R.I.D.A.Y. It listens through your microphone, thinks using Google's Gemini AI, and replies out loud in a natural voice — all running locally on your machine.

```
🎤 You speak  →  📝 Speech-to-text  →  🧠 Gemini AI  →  🔊 Natural voice reply
```

## ✨ Features

- **Voice in, voice out** — talk to it naturally, no typing
- **Natural-sounding replies** via ElevenLabs text-to-speech
- **Works offline as a fallback** — if ElevenLabs is unreachable, it automatically speaks using your computer's built-in voice instead of going silent
- **Conversational memory** — remembers the current conversation's context
- **Voice commands to exit** — say "shut down" or "go to sleep" to stop it

## 🧰 What you'll need before starting

| Requirement | Why |
|---|---|
| Python 3.12 (recommended) | 3.13/3.14 may lack a prebuilt wheel for `pyaudio` |
| A working microphone | for voice input |
| A free [Google AI Studio](https://aistudio.google.com/) account | for the Gemini API key (the "brain") |
| A free [ElevenLabs](https://elevenlabs.io/) account | for natural voice output (optional — falls back to offline voice without it) |

## 🚀 Setup (step by step)

**1. Clone this repository**
```bash
git clone https://github.com/YOUR_USERNAME/FRIDAY-voice-assistant.git
cd FRIDAY-voice-assistant
```

**2. Create a virtual environment (recommended, keeps things clean)**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```

**3. Install the dependencies**
```bash
pip install -r requirements.txt
```
> If `pyaudio` fails to install: this usually means your Python version is too new. Install Python 3.12 from [python.org](https://www.python.org/downloads/) and try again with that version.

**4. Add your API keys**

Copy `.env.example` to a new file named `.env`:
```bash
cp .env.example .env        # macOS/Linux
copy .env.example .env      # Windows
```
Open `.env` and paste in your real keys:
```
GEMINI_API_KEY="your_real_gemini_key"
ELEVENLABS_API_KEY="your_real_elevenlabs_key"
```
> ⚠️ **Never commit your `.env` file or share your real keys publicly.** The `.gitignore` in this repo already excludes `.env` from Git for you.

**5. Run it**
```bash
python friday.py
```
You should hear: *"FRIDAY system initialized."* — then start talking!

## 🗣️ Usage

| Say this | What happens |
|---|---|
| Any question or request | FRIDAY answers out loud via Gemini |
| "shut down" | Says "Powering down" and exits |
| "go to sleep" / "sleep mode" | Says goodbye and exits |

## 🔧 Customizing

- **Change the voice:** run `python list_voices.py` to see the voices available in your ElevenLabs account, then update `ELEVEN_VOICE_ID` in `friday.py`.
- **Change the AI's personality:** edit the `system_instruction` text inside `friday.py`.
- **Speed vs. quality tradeoff:** `ELEVEN_MODEL_ID` in `friday.py` — `eleven_flash_v2_5` is fastest, `eleven_multilingual_v2` sounds slightly better and supports more languages.

## ⚠️ Known Limitations

- Runs on a single-threaded loop, so FRIDAY can't be interrupted mid-sentence — you have to wait for her to finish speaking before your next command is heard.
- Knowledge is limited to Gemini's training data (no live internet lookups) unless Google Search grounding is enabled with a billing-linked AI Studio account.
- ElevenLabs' free tier has a monthly character limit; once exceeded, it automatically falls back to the offline voice.

## 🛣️ Roadmap

- [ ] Interruptible speech (stop talking when the user starts a new command)
- [ ] Voice-triggered function calling (custom tools/integrations)
- [ ] Raspberry Pi deployment for headless/hardware control use cases

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
