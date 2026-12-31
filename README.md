# DeutschVerse — A1 release (Phase 1)

An original German-learning application for learners who cannot afford private lessons. Python + Streamlit for the application, Python + SQLite for persistence, and a vanilla JavaScript Streamlit component for responsive mini-games and browser speech. No external API is required to study.

## Start on Windows
1. Extract the ZIP into a folder (do not run from inside the ZIP).
2. Install Python 3.11 or 3.12 if necessary. Open the extracted DeutschVerse_A1 folder in VS Code.
3. In the terminal, run:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
   Alternatively double-click run_windows.bat. The terminal will show the local address, usually http://localhost:8501. Leave it open while using DeutschVerse; Ctrl+C stops the server.
4. First open **My profile**, create a learner name, choose a character and privately save the recovery key. This is how the local pilot restores your progress on another browser. Do not share that key.

## What is included
- 30 alphabet characters and 14 sound patterns, numbers 0–9999, time and age.
- 379 categorized words and expressions, including plural forms where applicable.
- 24 A1 grammar and communication lessons with theory, examples, navigation and topic practice.
- 2,552 grammar-bank questions including deterministic, contextual combinations and curated questions; 1,000 number questions; two vocabulary-question directions per word.
- Seeded refreshable reading: sentence, paragraph, story, dialogue and contextual cloze. Templates combine original situations, people, places, times, etc. This yields many variations, not limitless independent stories or a complete dictionary. A few topics still have smaller base banks; keep expanding them as the course is reviewed. With Grok configured, an optional AI reading generator requests new A1 passages with English translations and comprehension questions; generated language needs review.
- Immediate explanation after exercises, English translation controls and browser audio with slower speed. Pronunciation uses device German voice; choose a browser/device with a German speech voice installed. Optional browser speech recognition transcribes speech where available; it is not a certified pronunciation assessor and requires microphone permission.
- 3 progressively challenging guided mock stages; listening and separate self-assessed speaking/writing tasks. These are original A1 practice, not official Goethe/telc exams or certified assessment.
- Writing/composition model answers and optional AI writing review.
- Per-profile progress and daily, weekly, monthly accuracy and practice-time charts. Session time is an estimate of wall-clock time, not verified active study time.

## Games — original mechanics
| Game | How to play |
|---|---|
| Word Orchard | Catch/tap an animated German fruit matching the English clue. |
| Parcel Express | Drag (or select and deliver) the correct vocabulary parcel to the customer. |
| Memory Meadow | Flip hidden cards to remember German and English pairs. |
| Gem Pairs | Match the visible language gems across two columns. |
| Sky Launcher | Choose an aiming direction and launch at the German target. |
| Forest of Clues | Reveal hidden clue cards and choose an answer. |
| Sentence Workshop | Build German sentences by tapping the words in sequence. |
| Trail Navigator | Proceed along a route by choosing correct signs. |
| Sound Scout | Listen to a German word and choose the English meaning. |
| Lightning Recall | Enter the German term before the timer expires. |

Games have original names and mechanics, not recreations of the referenced commercial games. Characters are emoji-based original learning mascots; browser voices use distinct pitch/speed presets where supported. This is a casual learning arcade, not a 3D game engine. Bots are simulated score benchmarks, not networked animated opponents. Pair games reward completion; scores can tie.

## Multiplayer
- Connect a friend to the same running app (same server URL, separate browser/device/profile).
- Create a room, select a game and capacity (2, 3, 4 or 5), give it a name, share the room code, wait for 2+ members and start. Lobby and result panels refresh automatically.
- Each player gets the same seeded challenge; they play in parallel at their own pace. The backend validates answers and stores a single result per member. Final score board includes points, correct answers and elapsed time. This is asynchronous score competition, not synchronized physics or real-time combat.
- Back to rooms keeps your seat; rejoin using your room code. SQLite transactions enforce capacity even for simultaneous joins.
- For LAN play use `python -m streamlit run app.py --server.address 0.0.0.0` on your trusted network, then share the host IPv4 address and port 8501 if the host firewall allows it. Do not expose a laptop directly on the public internet.

## Optional Grok AI tutor
The app works offline for the core curriculum. Grok is the sole optional AI provider. The tutor is a server-side integration using the xAI Responses API; it is not configured with a secret or account. Create an API key in your own xAI account, check that your account has access to a text model and sufficient credits, then set the following PowerShell variables before starting Streamlit:
```powershell
$env:XAI_API_KEY = "YOUR_PRIVATE_KEY"
$env:XAI_MODEL = "YOUR_AVAILABLE_GROK_MODEL_ID"
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Never commit a real key, paste it into chat, or put it in JavaScript. The tutor sends questions and recent conversation context to the xAI API only when requested, with store=false. Model responses can be wrong; review them before university publication. The app has offline grammar help when no key is configured and an optional Grok-generated reading button for new reading material. AI requests may cost money; install centralized rate limits and quotas before public release. 
Docs: https://docs.x.ai/developers/rest-api-reference/inference/responses

## Project structure
- app.py — dashboard, navigation, lessons, exercises, progression, room pages
- course.py — A1 theory, examples, words, question pools, reading generators, pronunciation and writing
- storage.py — SQLite profiles, attempts, atomic room operations
- games.py — deterministic game challenges and backend scoring
- arcade/frontend/index.html — JavaScript games and speech interface, no npm installation
- tutor.py — optional Grok server-side call
- .streamlit/config.toml — theme
- tests/test_core.py — course and room backend tests
- requirements.txt — Python packages

## Test and next steps
Run `python -m unittest discover -s tests -v` from this directory. Also manually test the app in Chrome or Edge, including audio, every game, mobile layout, and two separate browsers joining a room. Automated checks validate question generation, answers, game scoring, profile recovery, match creation, room capacity, concurrency, and each Streamlit screen. Full interactive browser QA could not be completed in the build environment because the browser executable was unavailable and installation was blocked. The JavaScript syntax was checked, but actual CSS rendering, games, audio, microphone calls and live Grok integration need device testing.

### Publication checklist
This is a working local/pilot A1 codebase, not yet a hardened public production application:
1. Review language content with a qualified German instructor and expand low-volume topics. Confirm CEFR curriculum coverage, translations, spoken examples and accessibility.
2. Move to a durable hosted database (PostgreSQL, for example) before multi-instance hosting; keep SQLite for local/single instance use. Configure backups, HTTPS and access controls.
3. Replace recovery-key-only local profiles with secure accounts, session management, abuse controls, safe moderation, privacy/consent policies, logging, and deletion/export tools. Do not store sensitive messages or personal information. Review applicable student privacy obligations.
4. Add room expiry, moderation, rate limiting and secure server-authoritative event timing for high-stakes competitive play. Casual challenges expose answers to the browser so they can provide immediate feedback.
5. Test all JS gameplay, responsive layout, TTS and microphone permissions on target devices. Browser voices vary by OS, and remote speech recognition may be subject to browser provider privacy terms.
6. Add A2, B1 and B2 in separate level-specific curriculum modules using the same exercise, room and progress infrastructure. Do not reuse A1 questions as B2 lessons.

**Phase 1 stops at A1 deliberately.** A2–B2 are not falsely shown as finished courses. Once A1 is reviewed, build A2 in a separate release and migrate the profile database carefully.
