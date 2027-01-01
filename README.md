# Arrakis Engine

[![CI](https://github.com/bleongcw/Arrakis_Engine/actions/workflows/ci.yml/badge.svg)](https://github.com/bleongcw/Arrakis_Engine/actions/workflows/ci.yml)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-yellow.svg)](https://www.python.org/)
[![Release](https://img.shields.io/github/v/release/bleongcw/Arrakis_Engine)](https://github.com/bleongcw/Arrakis_Engine/releases)

A local chess coaching AI that pulls your games from Chess.com and Lichess, runs deep Stockfish analysis on every move, and uses reasoning LLMs to generate personalized, age-appropriate coaching insights — with pattern tracking over time and a live web dashboard.

*Dedicated to my wife Yuying Deng and our three children — Eleanor, Evan, and Estella — whose chess journey inspired every line of this project.*

## Why Arrakis Engine?

My kids play chess. After every game, they'd ask: *"How did I do? What should I practice?"*

Chess engines can tell you *what* went wrong — move 23 was a blunder, you lost 300 centipawns. But they can't tell you *why* it matters, *what* pattern caused it, or *how* to fix it next time. A list of computer evaluations isn't coaching.

Online platforms like Chess.com and Lichess offer basic game review, but nothing that adapts to a child's age, connects lessons across multiple games, or builds on what was taught last week. Real coaching requires context — and context is what's missing.

**Arrakis Engine bridges that gap.** It pairs Stockfish's analytical depth with reasoning LLMs (Claude, GPT, Gemini, and 5 more) to produce coaching that:

- Explains positions in language a 9-year-old can understand
- Remembers what was taught in the last 5 games and builds on it
- Detects game types (tactical battle, comeback, opening disaster) and adjusts advice accordingly
- Tracks patterns over weeks and months — not just single games
- Writes a personal letter to the player after each game with 3 specific things to practice

It supports 8 LLM providers (including Ollama for free local coaching) and runs entirely on your own machine. Your data stays yours.

The name comes from Frank Herbert's *Dune* — on Arrakis, the spice must flow. In chess, good coaching must flow.

## Table of Contents

- [Why Arrakis Engine?](#why-arrakis-engine)
- [Screenshots](#screenshots)
- [How a Chess Parent Uses This](#how-a-chess-parent-uses-this)
- [Quick Start for Chess Parents](#quick-start-for-chess-parents)
- [Architecture](#architecture)
- [Full Installation Guide](#full-installation-guide)
- [CLI Commands](#cli-commands)
- [Typical Workflow](#typical-workflow)
- [How Analysis Works](#how-analysis-works)
- [Web Dashboard](#web-dashboard)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)
- [Troubleshooting](#troubleshooting)
- [Acknowledgements](#acknowledgements)
- [License](#license)

## Screenshots

### Dashboard — Pipeline Control Panel

![Dashboard](docs/screenshots/Arrakis-Engine-Dashboard.png)

### Games List

![Games List](docs/screenshots/Arrakis-Engine-Games.png)

### Patterns — Coaching Summary & Rating Progression

![Patterns — Coaching Summary](docs/screenshots/Arrakis-Engine-Patterns-1.png)

### Patterns — ACPL Trend, Move Quality, Danger Zones & Phase Performance

![Patterns — ACPL & Move Quality](docs/screenshots/Arrakis-Engine-Patterns-2.png)

### Patterns — Critical Positions, Tactical Awareness & Resilience

![Patterns — Tactical Metrics](docs/screenshots/Arrakis-Engine-Patterns-3.png)

### Patterns — Opening Repertoire

![Patterns — Opening Repertoire](docs/screenshots/Arrakis-Engine-Patterns-4.png)

### Patterns — Focus Areas & Time Control Performance

![Patterns — Focus Areas](docs/screenshots/Arrakis-Engine-Patterns-5.png)

### Patterns — Time Pressure Analysis & Opening Quality

![Patterns — Time Pressure](docs/screenshots/Arrakis-Engine-Patterns-6.png)

### Patterns — Opening Explorer

![Patterns — Opening Explorer](docs/screenshots/Arrakis-Engine-Patterns-7.png)

### Patterns — Self-Analysis: Fix Your Openings (v1.4.0)

Where you bleed ELO and what to keep using. Each row shows total games, W/L/D split, and links to the most recent game so you can study it.

![Patterns — Fix Your Openings](docs/screenshots/Arrakis-Engine-Fix-Your-Openings.png)

### Patterns — Self-Analysis: Trap Patterns (v1.4.0 + v1.4.3)

Recurring named opening traps in your games — backed by the [Lichess CC0 chess-openings library](https://github.com/lichess-org/chess-openings). Click any row to see the trap unfold on a board, jump to the games where it happened, and study the line on Lichess.

![Patterns — Trap Patterns](docs/screenshots/Arrakis-Engine-Trap-Patterns.png)

### Hunter Mode — Their Weaknesses & Strengths (v1.4.1+)

Look up an opponent's public games on chess.com or lichess. The targeted-prep view shows openings the opponent loses (your hunting targets) and openings they win (lines to avoid).

![Hunter Mode](docs/screenshots/Arrakis-Engine-Hunter-Mode.png)

### Hunter Mode — Click-to-Expand with Mini-Board (v1.4.4)

Click any opening row to see how the opponent actually played the line — step-through mini-board, "Game N of M" controls flipping through up to 5 representative games, annotated move list with deviations from book theory, and a "Study this position on Lichess" deep link.

![Hunter Mode — Expanded](docs/screenshots/Arrakis-Engine-Trap-Patterns-Chessboard.png)

### Reports — Chess Coaching Report

![Reports](docs/screenshots/Arrakis-Engine-Reports.png)

## How a Chess Parent Uses This

You don't need to understand Stockfish, centipawns, or LLMs to use Arrakis Engine. Here's what the experience looks like:

### 1. Pull Your Games

Add your child's Chess.com or Lichess username to the config file. Arrakis fetches every game from the last 6 months automatically — rapid, blitz, bullet, and daily. It deduplicates, so you can run it as often as you like without worrying about double-counting.

Games that aren't online — **over-the-board tournament games** played in person — can be brought in too: paste or upload their PGN on the Import page (a whole multi-game tournament file works). Turn on **"Over-the-board / competition game"**, pick the game type (Standard / Rapid / Blitz), and each game is analyzed and coached exactly like an online one, tagged with a 🏆 Competition badge. Ratings, the date/time, and the category are all editable per game afterwards — and if you mistyped a move off the scoresheet, **Edit moves** on the game's detail page lets you paste a corrected PGN, which re-validates the moves (pointing at the exact illegal move if any) and re-runs analysis and coaching in place (v1.32.0). The competition's name and venue are never stored, for privacy.

### 2. See What Happened

Every game gets deep engine analysis: each move is evaluated, blunders and mistakes are highlighted, and a win-probability chart shows exactly where the game turned. You'll see which moves were excellent, which were inaccurate, and which were outright blunders — color-coded and interactive on the dashboard (see [Games List screenshot](#games-list) above).

### 3. Get Real Coaching

This is where Arrakis is different. An AI reads the full analysis and writes a coaching brief for each game:

- **A game story** — "You played the Italian Game and got a great position out of the opening, but after move 18 you started rushing..."
- **A key lesson** — "When you're winning, slow down and look for your opponent's best reply before moving."
- **A personal letter** — 3 specific, actionable tips written in an encouraging tone appropriate for the player's age.
- **Coach notes** — a technical summary for the parent or coach to use in lesson planning.

The AI remembers what it taught in previous games, so advice builds over time rather than repeating the same tips.

### 4. Track Improvement Over Time

After a few weeks of games, the Patterns page comes alive (see [Patterns screenshots](#patterns--coaching-summary--rating-progression) above). You'll see:

- Whether accuracy and consistency are improving week over week
- Which openings are working and which need attention
- Danger zones — the move ranges where errors cluster
- How well your child converts winning positions in endgames
- Time management patterns — do they blunder more when the clock is low?

**All of this runs locally on your computer. Your data stays yours.**

## Quick Start for Chess Parents

A simplified path to get up and running. You'll need macOS or Linux, Python 3.11+, and Node.js 24 (LTS) with pnpm 10.

```bash
# 1. Clone the repository
git clone git@github.com:bleongcw/Arrakis_Engine.git
cd Arrakis_Engine

# 2. Install Stockfish (the chess engine)
brew install stockfish

# 3. Set up Python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Configure your players
cp config.yaml.example config.yaml
# Edit config.yaml — replace "your_chess_com_username" with your child's username
```

For LLM coaching, create a `.env` file with at least one API key (see [Configure API keys](#4-configure-api-keys)). Or use [Ollama](https://ollama.com) for free local coaching — no API key needed.

```bash
# 5. Run the full pipeline (harvest → analyze → coach → patterns)
python main.py run-all
```

### Recommended: one command launches both servers (v1.5.0+)

```bash
# 6. Install frontend dependencies (one time only)
cd frontend && pnpm install && cd ..

# 7. Start both servers with a single command
python main.py serve
```

You'll see a unified banner like this:

```
🏰 Arrakis Engine running

   📡 Frontend UI:    http://localhost:3000   ← open this
   🔌 API backend:    http://localhost:8000
   📊 Live data from: data/chess_coach.db
   🕒 Auto-updates:   disabled (every 6h)

Press Ctrl+C to stop both servers.
```

**Open `http://localhost:3000` in your browser** — that's the dashboard. Hit Ctrl+C in the terminal to stop both servers cleanly.

> **What `serve` does under the hood.** The Python API backend runs on port 8000, bound to **`127.0.0.1` (loopback) by default** (v1.29.0) — the API has no authentication, so it is not exposed to your network unless you opt in with `--host 0.0.0.0`. The Next.js frontend is launched as a child process on port 3000 (with output prefixed `[frontend]` so it stays scannable) and reaches the API same-origin via a Next.js rewrite. Both are stopped together when you Ctrl+C. The `--install` flag will run `pnpm install` for you if you skipped step 6.

### Manual two-terminal mode (advanced)

If you want hot-reload visibility on each server independently — useful when developing — you can still run the two halves manually:

| | What runs | Port | Start with |
|---|---|---|---|
| **Terminal 1** | Python API backend (SQLite, Stockfish, LLM coaching) | `8000` | `python main.py dashboard` |
| **Terminal 2** | Next.js frontend (the dashboard UI) | `3000` | `cd frontend && pnpm dev` |

> **Why two servers?** The backend is a minimal Python `http.server` that exposes the database over REST. The frontend is a Next.js app that provides the rich UI. Splitting them lets the frontend hot-reload while you develop, and keeps the backend dependency-light.

For advanced options (compile Stockfish from source, configure multiple providers, Ollama setup), see the [Full Installation Guide](#full-installation-guide) below.

## Architecture

![Arrakis Engine Architecture](docs/screenshots/Arrakis-Engine-Architecture-TB.jpg)

The pipeline is layered:
1. **Stockfish engine evaluation** — objective, per-move centipawn analysis with clock time extraction
2. **LLM coaching interpretation** — transforms raw engine output into human-readable insights
3. **Pattern aggregation** — tracks trends across games over weeks and months
4. **LLM trend summaries** — interprets cross-game patterns into coaching narratives
5. **Time pressure analysis** — per-move clock data reveals time management patterns and pressure-induced blunders
6. **Tactical-motif detection** (v1.14.0–v1.17.0) — 12 detectors tag each critical move with the themes it executes or misses (fork, pin, skewer, …, zugzwang), aggregated cross-game with per-phase concentration and surfaced in coaching + the Tactical Themes Patterns card
7. **Journal** (v1.10.0–v1.12.0) — a chronological diary of coaching artifacts: LLM-generated Recent Form Reviews + manual Parent Notes, in a threaded feed
8. **Recurring weakness escalation** (v1.19.0) — when a missed motif PERSISTS across games (distinct-game spread + recency streak), coaching escalates from "watch for forks" to a prescribed drill, the Tactical Themes card shows a 🔴/🟠/🟡 badge, and a fire-once "Priority Weakness" Journal alert is filed
9. **Hunter Mode Deep Scan** (v1.20.0) — opt-in Stockfish + motif analysis of an opponent's games surfaces the tactical themes *they* miss ("Tactical Blind Spots" — the patterns to bait them into)
10. **Tournament Prep** (v1.21.0) — a saved, named roster of opponents with a combined cross-opponent analysis: which openings to play (the field loses to them) / avoid (the field wins with them) + a field-wide tactical blind-spots panel

The frontend is a mobile-responsive Next.js 16 + React 19 dashboard with player-scoped URLs keyed on a stable **slug** (v1.16.x) — `/<slug>/games`, `/<slug>/patterns`, `/<slug>/journal`, `/<slug>/hunt`, `/<slug>/tournament`, `/<slug>/reports` — so chess.com renames never break bookmarks.

## Full Installation Guide

> Looking for a faster path? See [Quick Start for Chess Parents](#quick-start-for-chess-parents) above.

### Requirements

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11+ | Tested on 3.12 |
| Stockfish | 16+ (tested with 19) | Apple Silicon recommended |
| macOS / Linux | Any | Developed on macOS (Apple Silicon) |

#### API Keys (for LLM coaching only)

- **Anthropic** — [console.anthropic.com](https://console.anthropic.com) → API Keys
- **OpenAI** — [platform.openai.com](https://platform.openai.com) → API Keys
- **Google** — [aistudio.google.com](https://aistudio.google.com) → API Keys
- **xAI** — [console.x.ai](https://console.x.ai) → API Keys
- **Mistral** — [console.mistral.ai](https://console.mistral.ai) → API Keys
- **DeepSeek** — [platform.deepseek.com](https://platform.deepseek.com) → API Keys
- **Qwen (DashScope)** — [dashscope.aliyun.com](https://dashscope.aliyun.com) → API Keys
- **Ollama** — No API key needed. Install from [ollama.com](https://ollama.com), then `ollama pull deepseek-r1:8b`

The harvester and Stockfish analyzer work without API keys. You only need at least one provider key (or Ollama) for the LLM coaching step.

### 1. Clone the repository

```bash
git clone git@github.com:bleongcw/Arrakis_Engine.git
cd Arrakis_Engine
```

### 2. Install Stockfish

**Option A — Compile from source (recommended, ~2x faster):**

```bash
git clone https://github.com/official-stockfish/Stockfish.git
cd Stockfish/src
make -j profile-build COMP=clang ARCH=apple-silicon
sudo cp stockfish /usr/local/bin/stockfish
cd ../..
rm -rf Stockfish
```

**Option B — Homebrew (simpler):**

```bash
brew install stockfish
```

Verify the installation:

```bash
stockfish <<< "uci" | head -1
# Should print: Stockfish 19 by the Stockfish developers (see AUTHORS file)
```

### 3. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project root:

```bash
# .env (gitignored — never committed)
ARRAKIS_ANTHROPIC_API_KEY=sk-ant-your-key-here
ARRAKIS_OPENAI_API_KEY=sk-your-key-here
ARRAKIS_GOOGLE_API_KEY=your-google-api-key        # Optional — for Gemini
ARRAKIS_XAI_API_KEY=xai-your-key-here              # Optional — for Grok
ARRAKIS_MISTRAL_API_KEY=your-mistral-key           # Optional — for Mistral
ARRAKIS_DEEPSEEK_API_KEY=sk-your-deepseek-key      # Optional — for DeepSeek
ARRAKIS_QWEN_API_KEY=sk-your-qwen-key              # Optional — for Qwen
# Ollama needs no API key — just `ollama serve` running locally
```

### 5. Set up Ollama (optional — for free local coaching)

If you want to use local models instead of (or alongside) cloud APIs:

```bash
# Install Ollama
brew install ollama

# Pull the default model (~5GB download)
ollama pull deepseek-r1:8b

# Start the Ollama server (keep running in a separate terminal)
ollama serve
```

**Available local models:**

| Model | Pull Command | RAM | Quality |
|-------|-------------|-----|---------|
| DeepSeek-R1 8B | `ollama pull deepseek-r1:8b` | ~5GB | Good for testing |
| DeepSeek-R1 14B | `ollama pull deepseek-r1:14b` | ~9GB | Moderate coaching |
| DeepSeek-R1 32B | `ollama pull deepseek-r1:32b` | ~20GB | Strong coaching |
| Qwen3 8B | `ollama pull qwen3:8b` | ~5GB | Good JSON reliability |

### 6. Create your config.yaml

Copy the example template and fill in your details:

```bash
cp config.yaml.example config.yaml
```

Edit `config.yaml` to match your setup (this file is gitignored — your personal config stays local):

```yaml
players:
  - username: your_chess_com_username       # Chess.com username (required)
    lichess_username: your_lichess_id       # Lichess username (optional)
    fide_id: null                           # FIDE player ID (optional, e.g., 1234567)
    display_name: Player 1
    age: null
    rating: null
  - username: another_chess_com_username
    display_name: Player 2
    age: null
    rating: null

stockfish:
  path: /opt/homebrew/bin/stockfish   # or /usr/local/bin/stockfish
  depth: 22
  threads: 6
  hash_mb: 512

analysis:
  months_lookback: 6

coaching:
  default_provider: claude            # claude | fable | openai | gemini | grok | mistral | deepseek | qwen | ollama
  anthropic_model: claude-opus-5-6
  fable_model: claude-fable-5-2         # optional — the opt-in "Claude Fable" option (same Anthropic key)
  openai_model: gpt-6.3-astra
  gemini_model: gemini-3.8-flash        # optional — requires ARRAKIS_GOOGLE_API_KEY
  grok_model: grok-4.7                  # optional — requires ARRAKIS_XAI_API_KEY
  mistral_model: mistral-large-4       # optional — requires ARRAKIS_MISTRAL_API_KEY
  deepseek_model: deepseek-v4-pro       # optional — requires ARRAKIS_DEEPSEEK_API_KEY
  qwen_model: qwen3.8-max               # optional — requires ARRAKIS_QWEN_API_KEY
  ollama_model: deepseek-r1:8b        # optional — requires `ollama serve` running
  ollama_base_url: http://localhost:11434
  reasoning_effort: medium            # low | medium | high | xhigh | max — applied to
                                      # providers with a granular effort scale (Claude,
                                      # ChatGPT, Mistral); others reason by default

  # How many recent coached games to inject into each new coaching prompt
  # so the AI avoids repeating prior advice. Default 5, range 1-20.
  # See "Coaching history depth" below for token-cost guidance.
  coaching_history_count: 5

database:
  path: data/chess_coach.db
```

**Stockfish path:** Defaults to `/opt/homebrew/bin/stockfish` (Homebrew). Use `/usr/local/bin/stockfish` if compiled from source. Run `which stockfish` to verify.

**Threads:** Set to your CPU core count minus 2 (e.g., 6 for an 8-core M-series chip) to leave headroom for other processes.

## CLI Commands

| Command | Description |
|---|---|
| `python main.py harvest` | Fetch games from Chess.com and Lichess for all configured players |
| `python main.py analyze` | Run Stockfish analysis on all pending games |
| `python main.py coach` | Generate LLM coaching insights (supports `--limit`, `--provider`, `--history`) |
| `python main.py patterns` | Compute cross-game pattern statistics (incl. motif aggregation) |
| `python main.py trend` | **(v1.15.2)** Regenerate the LLM trend summary (Coaching Summary card) |
| `python main.py review` | **(v1.9.0)** Generate a Recent Form Review across the last N coached games |
| `python main.py note` | **(v1.12.0)** Add a Parent Note to the Journal |
| `python main.py rescan-motifs` | **(v1.14.0)** Backfill tactical-motif tags on existing games (no Stockfish) |
| `python main.py hunt-scan` | **(v1.20.0)** Deep-scan an opponent's recent games for tactical blind spots (`--opponent`, `--platform`, `--games`) |
| `python main.py tournament-prep` | **(v1.21.0)** Warm a tournament roster's profiles + print the top opening targets (`--id`) |
| `python main.py report` | Generate Markdown coaching reports |
| `python main.py serve` | **(v1.5.0)** Launch backend + frontend together (recommended for end users; supports `--port`, `--host`, `--frontend-port`, `--install`) |
| `python main.py dashboard` | Launch only the API backend (use `serve` for the full app) |
| `python main.py fide-update` | Update a player's FIDE rating |
| `python main.py backfill-acpl` / `backfill-clocks` | Backfill capped ACPL / clock data on existing games |
| `python main.py run-all` | Run the full pipeline end-to-end |

`--player` accepts the player **slug** (v1.16.4), e.g. `--player evanleong`.

### Command details

**Harvest games:**

```bash
# All configured players from all platforms
python main.py harvest

# Specific player only
python main.py harvest --player your_chess_com_username

# Filter by platform
python main.py harvest --platform chess.com
python main.py harvest --platform lichess

# Combine filters
python main.py harvest --player your_chess_com_username --platform lichess
```

> **Multi-platform:** Games are fetched from Chess.com (via monthly archives API) and Lichess (via PGN export API). Add `lichess_username` to your player config to enable Lichess harvesting.
>
> **Incremental by design:** The harvester deduplicates by `game_url` — it only fetches new games since your last harvest. Safe to run repeatedly without duplicating data. The dashboard shows which platform each game came from (♜ Chess.com / ♞ Lichess).

**Analyze with Stockfish:**

```bash
# Analyze all pending games (uses settings from config.yaml)
python main.py analyze
```

> Each move has a 10-second time limit to prevent hanging on complex positions. Analysis takes ~5–10 min per game with Homebrew Stockfish or ~3–5 min per game with a source-compiled binary. For large backlogs (400+ games), run overnight.

**Generate coaching insights:**

```bash
# Use default provider from config
python main.py coach

# Use a specific cloud provider
python main.py coach --provider openai
python main.py coach --provider gemini
python main.py coach --provider grok
python main.py coach --provider deepseek

# Use Ollama for free local coaching (requires `ollama serve` running)
python main.py coach --provider ollama --limit 5

# Limit batch size (recommended for rate limits)
python main.py coach --limit 5

# Combine provider and limit
python main.py coach --provider openai --limit 5
```

> **LLM Cost Warning:** Each coaching call sends a detailed prompt (~9,000–15,000 tokens, depending on game length and the provider's tokenizer) and receives a structured response (~2,000–8,000 tokens, including the model's reasoning). At current API pricing, coaching a single game costs approximately **$0.10–0.25 with Claude** (Opus 5.6, the default provider; one measured game used about 14,400 input and 7,400 output tokens, $0.21) and **$0.10–0.30 with ChatGPT** (GPT-6.3 Astra; the same game used about 10,300 input and 2,000 output tokens, $0.16). For a backlog of 400+ games, this can add up to **$40–100 with Claude or $40–120 with ChatGPT**. See [Choosing a model](#choosing-a-model). Start with `--limit 5` to verify quality and estimate your costs before running large batches. **Ollama is free** — it runs locally with no API costs.

> **Rate limits:** Cloud providers have tokens-per-minute caps that depend on your account tier (low OpenAI tiers can be as tight as ~10,000 TPM). Use `--limit 5` per batch to avoid 429 errors. Claude typically has higher throughput — `--limit 10-20` is safe. Ollama has no rate limits but is slower (~30–90s per game depending on model size).

> **Dashboard coaching:** You can also coach individual games directly from the dashboard — select any provider from the dropdown on a game's detail page and click **Coach Game**. The pipeline panel also supports all 8 providers with Cloud/Local grouping. Results auto-refresh when complete.

**Update FIDE rating:**

```bash
# Update FIDE rating for a player
python main.py fide-update --player your_username --rating 1600

# Set FIDE ID and rating together
python main.py fide-update --player your_username --fide-id 12345678 --rating 1600
```

> FIDE ratings are updated manually via the CLI. You can also set `fide_id` in `config.yaml` to have it linked on first harvest. The dashboard links directly to the player's FIDE profile at `ratings.fide.com/profile/{fide_id}`.

**Generate reports:**

```bash
# Weekly report for a specific player
python main.py report --player your_chess_com_username --weekly

# Monthly report for all players, custom output directory
python main.py report --monthly --output reports/march
```

**Launch the dashboard:**

```bash
# Terminal 1: Start the Python API backend
python main.py dashboard
# → http://localhost:8000

# Terminal 2: Start the Next.js frontend
cd frontend && pnpm install && pnpm dev
# Open http://localhost:3000
```

**Run the full pipeline:**

```bash
python main.py run-all
# Executes: harvest → analyze → coach → patterns
```

### Verbose logging

Add `-v` before the subcommand for debug output:

```bash
python main.py -v harvest
python main.py -v analyze
```

## Typical Workflow

### First-time setup

```bash
# 1. Fetch all games from the last 6 months
python main.py harvest

# 2. Run Stockfish analysis (let this run overnight for large backlogs)
python main.py analyze

# 3. Generate coaching insights
python main.py coach

# 4. Compute cross-game patterns
python main.py patterns

# 5. View results
python main.py serve
```

### Weekly routine

```bash
# Pull new games, analyze, coach, update patterns, export — all in one command
python main.py run-all

# Generate weekly reports for coaches
python main.py report --player your_chess_com_username --weekly

# Review in dashboard
python main.py dashboard
```

## How Analysis Works

### Stockfish Settings

| Setting | Value | Rationale |
|---|---|---|
| Depth | 22 | Catches all tactical errors at beginner-to-intermediate levels |
| Threads | 6 | Leaves 2 cores free on M-series chips |
| Hash | 512 MB | Sufficient for single-game analysis |
| Time limit | 10s/move | Prevents hanging on complex endgame positions |
| MultiPV | 1 | Best move only (keeps analysis focused) |

### Move Classification

Each move is classified by centipawn loss (how much worse it is than the engine's best move). Thresholds adapt to the player's tier — stricter for advanced players, looser for beginners:

| Classification | Beginner (<800) | Elementary (800–1200) | Intermediate (1200–1600) | Advanced (1600+) |
|---|---|---|---|---|
| Excellent | < 50cp | < 30cp | < 20cp | < 15cp |
| Good | < 100cp | < 50cp | < 40cp | < 30cp |
| Inaccuracy | < 200cp | < 100cp | < 70cp | < 60cp |
| Mistake | < 500cp | < 300cp | < 200cp | < 150cp |
| Blunder | 500+ | 300+ | 200+ | 150+ |

### Evaluation Capping

All engine evaluations are **capped at ±1000 centipawns** before computing centipawn loss, matching the industry standard used by Lichess and Chess.com. This prevents mate scores and extreme positions from distorting ACPL calculations. Mate-in-X scores are mapped to ±1000cp.

### Win Probability

Centipawn evaluations are converted to win probability using the [Lichess formula](https://lichess.org/page/accuracy):

```
win% = 50 + 50 × (2 / (1 + exp(-0.00368208 × cp)) - 1)
```

This makes evaluation swings more intuitive — a drop from 70% to 30% win probability is far more meaningful than "lost 200 centipawns."

### Why Reasoning Models Are Required

ArrakisEngine requires **reasoning LLMs** — models with chain-of-thought capabilities — for its coaching layer. This is a hard requirement, not a preference. Standard chat or instruction-tuned models produce shallow, generic feedback that fails to help players improve.

Chess coaching demands multi-step reasoning at every level:

| Coaching Task | Why Reasoning Is Essential |
|---|---|
| **Tactical analysis** | Must trace forcing sequences ("if Nxe5, then Qd4+ forces Kf1, and Bh3+ wins the queen") — requires look-ahead over multiple moves |
| **Pattern recognition** | Must connect move classifications, eval swings, and game phases into a coherent strategic narrative rather than listing isolated facts |
| **Coaching history** | Must read the last 5 games' coaching and deliberately vary advice, build on prior lessons, and track whether the player is improving at specific skills |
| **Age-appropriate explanations** | Must simplify complex positional concepts for a 7-year-old differently than for a 14-year-old, while keeping the analysis accurate |
| **Game type detection** | Must classify games into types (tactical battle, comeback, positional grind, opening disaster, etc.) and adjust coaching emphasis accordingly |
| **Structured JSON output** | Must produce reliable, parseable JSON with all required fields — reasoning models are significantly more consistent at this than non-reasoning models |

### Choosing a model

Arrakis ships with one recommended model per provider. **Claude (Opus 5.6) is
the default provider** — it is pre-selected in every coaching dropdown and used
by scheduled runs unless you choose another. You only need an API key for the
provider you want to use; the rest can stay unconfigured.

**Default models (v1.37.0, December 2026):**

| Provider | Default model | API identifier | List price per 1M tokens (in / out) | Verified |
|---|---|---|---|---|
| Anthropic | Claude Opus 5.6 | `claude-opus-5-6` | $4 / $20 | Live coaching run |
| Anthropic — *Claude Fable* (opt-in, not a default) | Claude Fable 5.2 | `claude-fable-5-2` | $8 / $40 | Live coaching run |
| OpenAI | GPT-6.3 Astra | `gpt-6.3-astra` | $8 / $40 | Live coaching run |
| Google | Gemini 3.8 Flash | `gemini-3.8-flash` | $0.75 / $3.75 (intro price to 31 Dec 2026) | Vendor docs only |
| xAI | Grok 4.7 | `grok-4.7` | $2 / $6 | Vendor docs only |
| Mistral | Mistral Large 4 | `mistral-large-4` | $0.70 / $2.10 | Vendor docs only |
| DeepSeek | DeepSeek V4 Pro | `deepseek-v4-pro` | see DeepSeek pricing (peak / off-peak) | Vendor docs only |
| Alibaba | Qwen 3.8 Max | `qwen3.8-max` | see Model Studio pricing | Vendor docs only |
| Ollama (local) | DeepSeek-R1 8B | `deepseek-r1:8b` | Free, runs on your machine | Not re-tested this release |

"Live coaching run" means the model coached a real game end to end in this
release and returned every field in the required format. "Vendor docs only"
means the identifier was taken from that provider's official model list but no
request was sent, because the maintainers have no key for it. If one of those
fails for you, the game's page shows the provider's error message; set a model
your account can use (below) and please open an issue.

Prices are the providers' published list prices at release time and change
often — check the provider's pricing page before a large run, and see the
cost warning under [CLI Commands](#cli-commands) for per-game estimates.

**How the defaults are chosen.** Every default is a current reasoning model
that follows the structured coaching format reliably. For most providers it is
the model in the tier Arrakis has always used, priced to suit coaching every
game a child plays, rather than the provider's most expensive model. **OpenAI
is the exception:** since v1.35.0 its default is the flagship Astra tier, currently
GPT-6.3 Astra ($8 / $40). The mid-priced Sol models were the OpenAI default until v1.34, but
the maintainers found their coaching not good enough for Arrakis and no longer
recommend them. The alternatives:

| Provider | Also available | How it compares with the default |
|---|---|---|
| Anthropic | Claude Opus 5.5 (`claude-opus-5-5`) | The previous default, at the same price. Use it if your Anthropic account runs under zero data retention, which Opus 5.6 does not accept |
| OpenAI | GPT-6.2 Astra (`gpt-6.2-astra`) | The previous default, at the same price |
| OpenAI | GPT-6.2 Sol (`gpt-6.2-sol`) | About a quarter of Astra's price ($2 / $10), but **not recommended**: Sol's coaching was judged not good enough for Arrakis |
| Google | Gemini 4 Argon / Carbon (`gemini-4-argon`, `gemini-4-carbon`) | New reasoning flagships at $2 / $10 introductory pricing; the price after 30 Nov 2026 isn't published |
| Alibaba | Qwen 4 Max preview (`qwen4-max-preview`) | Preview, and only available on Alibaba's Token Plan |

Any of these can be used by entering its identifier as described next.

**Claude Fable (opt-in).** Since v1.36.0, Anthropic's most capable model is
available as its own entry, **Claude Fable**, next to **Claude** in every
coaching dropdown and in `--provider fable` on the command line. It is never
the default. It uses the same Anthropic API key as Claude, so there is nothing
extra to set up, and its coaching is stored separately (`fable:claude-fable-5-2`)
so you can compare it with Opus on the same game. Things to know before using
it: it lists at twice Opus 5.6's price, so expect at least twice Opus's cost
per game (one measured game: 92 seconds, about 12,400 input and 7,900 output
tokens, $0.42); and Anthropic requires 30-day data retention on the account
for this model, as it does for Claude Opus 5.6.

**Changing a model.** Two ways, both take effect on the next coaching run:

- **Settings page** → *Coaching* → *Model Overrides*: type the provider's API
  identifier into its box and save.
- **`config.yaml`** → set the provider's key under `coaching:` (for example
  `fable_model: claude-fable-5-1`) and restart `serve`.

**Upgrading an existing install.** Your `config.yaml` records the model names
it was created with, and those take priority over the new defaults — updating
Arrakis does **not** change the models you already use. To move to the models
above, edit the values in `config.yaml` or on the Settings page. Three older
values are worth changing soon:

- `gemini-3.5-flash` — Google now silently routes these requests to Gemini 3.6
  Flash, so coaching is labelled with a model that didn't produce it.
- `mistral-medium-latest` — Mistral Medium 3.5 was deprecated on 31 Oct 2026
  and retires on 30 Apr 2027; Mistral names Large 4 as its replacement.
- `gpt-6-sol` — still served, but no longer on OpenAI's current models list.

Coaching already stored keeps the label of the model that wrote it
(for example `openai:gpt-6-sol`); history is never rewritten.

**Reasoning effort** (`coaching.reasoning_effort`, default `medium`) is passed
to the providers that expose a depth setting — Claude, ChatGPT and Mistral
(Mistral is capped at `high`). The others reason at their own default depth.

See [ROADMAP.md](ROADMAP.md) for details on local model quality considerations.

> **Non-reasoning models will not work.** Models without chain-of-thought (e.g., GPT-4o-mini, small instruction-tuned models, base models) miss tactical sequences, generate generic advice not grounded in actual positions, and produce inconsistent JSON. If you swap in a non-reasoning model, expect significantly degraded coaching quality.

### LLM Coaching Output

For each analyzed game, the LLM produces:

| Output | Audience | Description |
|---|---|---|
| **Game narrative** | Child | 2–3 paragraph story of what happened, encouraging tone |
| **Key lesson** | Child | Single most important takeaway |
| **Practical focus** | Child | One specific thing to practice |
| **Opening analysis** | Both | Opening name, quality rating, counter-move assessment, and tip |
| **Critical moments** | Both | 3–5 positions with what happened vs. what was better |
| **Player feedback** | Child | Personal letter with 3 actionable tips, growth mindset framing |
| **Coach notes** | Coach | Technical summary for lesson planning |

### Coaching History Depth

To prevent the AI coach from giving the same advice every game, Arrakis injects a "coaching history" block into every prompt — the **last N coached games' lessons, practical focuses, and narrative openings**. The coach is then instructed to build on that history rather than repeat it.

The depth is configurable via the `coaching_history_count` setting (in `config.yaml`, the Settings page, or `--history N` on the CLI). Default is **5**; range is **1–20**.

**Token cost — each history game adds ~500 prompt tokens.** Pick the depth that fits your provider's context window:

| Depth | Extra prompt tokens | Recommended for |
|---|---|---|
| **5** (default) | ~2,500 | All providers, including Ollama 8B local — safe baseline |
| 10 | ~5,000 | All cloud providers; tight on Ollama 8B (may overflow) |
| 15 | ~7,500 | Cloud providers only |
| 20 (max) | ~10,000 | Large-context cloud providers only — Claude, Gemini |

**When to increase it.** If a player has 50+ coached games and you find the coach repeating itself or missing recurring issues that span more than 5 games, raise the depth to 10. If you're running a deep retrospective (end of month, end of season), 15–20 gives the AI enough context to surface long-arc patterns.

**Local model warning.** Ollama with `deepseek-r1:8b` has a smaller context window. Settings above 10 may cause prompt truncation or degraded coaching quality. Use 5 for local Ollama, 10–20 for Claude / Gemini / ChatGPT.

### Pattern Tracking

Patterns are aggregated across all games per player:

**Core Metrics:**
- **Opening performance** — win rate by opening name, split by color (All / White / Black)
- **ACPL trend** — per-game ACPL (±1000cp capped) averaged in weekly buckets with game data points
- **Phase analysis** — error frequency and ACPL in opening (moves 1–15), middlegame (16–30), endgame (31+)
- **Rating performance** — win rate vs. higher/lower/equal rated opponents
- **Move quality distribution** — percentage of excellent/good/inaccuracy/mistake/blunder moves

**Advanced Metrics (Phase 1):**
- **Accuracy %** — percentage of moves matching the engine's best move (higher = more precise play)
- **Consistency Score** — standard deviation of per-game ACPL; rated as Very consistent / Consistent / Variable / Highly variable; includes best and worst game ACPL
- **Danger Zones** — histogram of blunders and mistakes by move number range (5-move buckets), highlighting the move range with the highest error rate; reveals opening gaps, middlegame tactical weakness, or endgame fatigue
- **Endgame Conversion** — tracks how well the player converts advantages: winning endgames (>200cp at move 30) converted to wins, losing endgames saved/drawn, equal endgames outplayed; includes endgame reach percentage
- **Time Control Performance** — win rate, ACPL, and blunder rate per time format (bullet/blitz/rapid/daily); highlights best and weakest formats

**Deeper Insights (Phase 2):**
- **Critical Position Success Rate** — how often the player finds good moves in high-stakes moments (>200cp swing possible); also tracks capitalizing on opponent blunders with SVG gauge charts
- **Comeback & Collapse Rate** — comeback: was losing by >200cp but recovered to win/draw; collapse: was winning by >200cp but let it slip; measures mental resilience and composure
- **Opening Quality Analysis** — ACPL during opening phase (moves 1-15) per opening name; rates each as "Strong — keep playing", "Solid", "Average", or "Struggling"; sorted by worst ACPL to highlight areas needing improvement
- **Tactical Miss Rate** — positions where a tactic existed (>200cp advantage available) but the player missed it; broken down by game phase (opening/middlegame/endgame) with stacked bar chart
- **Repertoire Consistency** — measures how focused the player's opening choices are, split by color; tracks unique openings, top-3 concentration %, and rates as Very focused / Reasonably consistent / Scattered / No clear repertoire

**Time Pressure Analysis:**
- **Time Trouble Rate** — percentage of games where the player's clock dropped below 30 seconds
- **Average Time per Move by Phase** — how long the player spends per move in opening, middlegame, and endgame
- **Blunder Rate Under Pressure** — comparison of blunder frequency when clock is below 60s vs above 60s
- **Time Management Score** — composite 0–100 score based on time trouble frequency and pressure-induced blunder rate

**Self-Analysis (v1.4.0):**
- **Fix Your Openings** — openings where you lose most often (Your ELO Leaks) paired with openings where you win most often (Your Strengths); split by color (White / Black) with a "Study most recent" link to the relevant game.
- **Trap Patterns** — recognizes ~100 well-known named opening traps and groups them into "Your Arsenal" (traps you successfully use to win) and "You Fall For" (traps your opponents have used to beat you). Backed by the [Lichess `chess-openings` CC0 database](https://github.com/lichess-org/chess-openings) — covers Stafford Gambit, Elephant Gambit, Fried Liver Attack, Englund Gambit, Halloween Gambit, Cochrane, Wayward Queen Attack, Latvian Gambit, Damiano Defense, Traxler Counterattack, and more.

> **How traps are detected.** Each game's first ~20 moves are matched against the curated trap library using longest-prefix matching — the deepest signature wins. The library is shallow (≤16 plies) and explicitly curated to focus on beginner traps, not deep mainline variations. To rebuild from the latest Lichess source: `python scripts/build_traps.py`.

**Hunter Mode (v1.4.1 + v1.4.2 + v1.4.4):**

A separate page (`/[player]/hunt`) for opponent prep. Enter an opponent's username + platform (chess.com or lichess), and Arrakis pulls their last 6 months of public games (no Stockfish — fast even for big accounts) and shows:

- **Their Weaknesses** (red) — openings the opponent loses, broken down by White / Black. These are your hunting targets.
- **Their Strengths** (green) — openings the opponent wins. Avoid steering into these lines.

**Click any row** to see how the opponent actually played that opening: a step-through mini-board of an actual game, "Game N of 5" controls to flip through up to 5 representative games, an annotated move list with the opponent's deviation from book theory highlighted in orange, and a "Study this position on Lichess →" deep link.

**Local accumulating cache (v1.4.4):** Each refresh fetches only games newer than the last cached date — much faster on subsequent lookups, and your opponent history persists across sessions. Sliding window (default 6 months) prunes naturally; optional hard cap available. See `features.hunter_lookback_months` and `features.hunter_max_games_per_opponent` in `config.yaml`.

Profile JSON is cached per `(opponent, platform)` for **24 hours**. Click **Refresh** on the prep view to force a re-fetch. Disable the feature globally by setting `features.hunter_mode: false` in `config.yaml`.

**Deep Scan — Tactical Blind Spots (v1.20.0):** the opening profile tells you *what* an opponent plays; Deep Scan tells you *which tactics they miss*. Click **Deep Scan (Stockfish)** on the prep view to run the 12 motif detectors over the opponent's last N games (config `features.hunter_scan_games`, default 20) at full depth. It surfaces a **Tactical Blind Spots** card — the themes the opponent misses most ("Bait pins — misses 82% of pin tactics") — using the same card as your own Tactical Themes. Opt-in only (it's a multi-minute engine pass, never automatic), runs as a background job, and is **incremental**: a re-scan only analyzes newly-fetched games. CLI: `python main.py hunt-scan --opponent <name>`.

**Tournament Prep (v1.21.0):** prep a whole event at once. The **Tournament** tab (`/[player]/tournament`) holds saved, named rosters of opponents. Add opponents (or use **"Add to tournament"** from the Hunt page), hit **Prep Roster**, and Arrakis aggregates the field:

- **Opening targets** — openings the field collectively loses to ("Prep the Italian — 5 of 8 opponents lose to it") — your attacking targets.
- **Opening cautions** — openings the field wins with ("Avoid the Najdorf — 4 win with it") — lines to dodge.
- **Field blind spots** — the tactical themes the (Deep-Scanned) field collectively misses, with explicit scan coverage.

Combined analysis is cache-only (no Stockfish) and fast; the field blind-spots panel fills in as you Deep-Scan individual opponents. Tune the shared-opening threshold + roster cap via `features.tournament_min_shared` / `features.tournament_max_opponents`. CLI: `python main.py tournament-prep --id <n>`.

## Web Dashboard

Built with Next.js 16, React 19, shadcn/ui, Tailwind CSS, and Recharts. Fully mobile-responsive (320px+). Requires Node.js 24 (LTS).

```bash
# Terminal 1: Start the Python API backend
python main.py dashboard

# Terminal 2: Start the Next.js frontend
cd frontend && pnpm install && pnpm dev
# Open http://localhost:3000
```

**Player-scoped URLs:** All player pages use bookmarkable URLs like `/<username>/games`, `/<username>/patterns`, etc. Switching players in the header navigates to the same section under the new player's URL.

### Player Hub & Navigation

- **Player-scoped URLs** — every player page is bookmarkable and shareable: `/<username>/games`, `/<username>/patterns`, `/<username>/reports`
- **Multi-player switching** — player selector in the header; switching players navigates to the same section under the new player's URL
- **Player Hub** — default landing page with Chess.com, Lichess, and FIDE profiles, tier badge, game counts, and direct links to external profiles

### Games & Analysis

- **Games list** — filterable by result, time control, coaching status, month, platform (Chess.com / Lichess), and date range
- **Platform icons** — ♜ Chess.com / ♞ Lichess shown per game
- **Game analysis** — interactive chessboard, move-by-move eval chart (bars colored by move classification), color-coded move list for both player and opponent
- **Move quality summary** — per-game table with proportional bars for excellent/good/inaccuracy/mistake/blunder
- **Opening analysis** — LLM-generated assessment with opening name, quality rating, counter-move correctness, and tips
- **On-demand coaching** — provider dropdown (8 providers: Claude, ChatGPT, Gemini, Grok, Mistral, DeepSeek, Qwen, Ollama — plus the opt-in Claude Fable) with Coach Game button on each game, auto-refresh on completion
- **Feedback to Player** — personal letter with 3 actionable tips and growth mindset framing
- **Game Comparison View** — select two games and compare side-by-side with independent chessboards, eval charts, move quality summaries, and a comparison table highlighting differences in ACPL, excellent moves, blunders, and more

### Patterns & Insights

- **LLM Trend Summary** — AI-generated coaching narrative interpreting cross-game patterns (provider dropdown with all 8 providers, regenerate option)
- Overview stat cards (games, win rate, accuracy %, ACPL, consistency, vs higher-rated)
- ACPL Trend chart with clickable info modal
- Move Quality Distribution donut with percentages
- Danger Zones histogram (blunders/mistakes by move range)
- Phase Performance bar chart (opening/middlegame/endgame)
- Endgame Conversion rates (winning/losing/equal positions)
- Critical Position gauges (under pressure + capitalizing on opponent mistakes)
- Tactical Awareness bars (found vs missed by phase)
- Resilience & Composure (comeback rate + collapse rate)
- Repertoire Consistency (white/black focus scores with top-3 openings)
- Time Control Performance table (win%, ACPL, blunder% per format)
- Opening Quality Analysis table (ACPL per opening with verdict badges)
- Time Pressure Analysis: time management score, time trouble rate, avg time per move by phase (bar chart), blunder rate comparison under pressure vs comfortable
- **Rating Progression Chart** — interactive line chart showing rating over time with result-colored dots (green win / red loss / amber draw), time class filter (all/rapid/blitz/bullet/daily), 10-game moving average trend line, and info modal
- **Opening Repertoire Tracker** — ECO distribution bar chart, sortable opening table with win rate and trend indicators (improving/declining/stable), All/White/Black filter tabs, and focus areas panel highlighting openings that need work
- Opening Win Rate table (split by All / White / Black) with **interactive Opening Explorer** — click any opening to expand a chessboard showing the opening position with step-through move controls, plus a linked list of all games using that opening; board orientation flips on the Black tab
- **Opening Book Integration** — ECO code and opening name badge, moves annotated with green checkmarks (matches book theory) and orange markers (deviations), with "Book move: X" vs "Player played: Y" callouts; backed by the full [Lichess `chess-openings`](https://github.com/lichess-org/chess-openings) CC0 dataset (3,690 named openings A00–E99)
- Info modals (ⓘ) with educational explanations for every pattern component

### Reports

- **Monthly/weekly coaching reports** for coaches
- Time class filter tabs: **Rapid** (default), **Daily**, **All** — stats recompute per filter
- Summary cards: games, W/L/D, win rate, rating change
- Results by time control table
- Game-by-game results with clickable links to game detail pages, sorted most-recent-first, color-coded result badges (green win / red loss / amber draw)
- ACPL analysis with interpretation
- Move quality distribution
- Game phase analysis (opening/middlegame/endgame) with worst-phase highlighting
- Top improvement areas (auto-generated from blunder/mistake counts and phase weaknesses)
- Critical positions to review with game links (from LLM coaching data)
- Coaching recommendations (aggregated from individual game coaching)
- **PDF export** via `window.print()` with print-optimized CSS

### Pipeline Control

- **Data Updates panel** — one-click buttons on the dashboard to run the pipeline without CLI:
  - **Fetch New Games** → **Run Analysis** → **Update Insights** shown as a visual flow with arrows
  - **Run All Steps** option to chain all four (harvest → analyze → patterns → coach) in one click
  - Provider selector for coaching step (all 8 providers with Cloud/Local grouping)
  - Player selector to run for a specific player or all players
  - Real-time progress bar, step indicators, and friendly result summaries
  - Tooltips explaining what each step does

### Accessibility & Theming

- **Mobile responsive** — viewport meta tag (`width=device-width`, set via Next.js `Viewport` export in the root layout) ensures breakpoints fire at 1:1 scale on phones; all pages adapt to mobile (320px+), tablet, and desktop; ChessBoard auto-sizes via ResizeObserver; tables progressively hide low-priority columns; nav bar scrolls horizontally; player selector shows first names on mobile; pinch-zoom stays available
- **Light/dark mode** — toggle with theme button, persists across sessions
- **Error boundaries** — root error boundary, player-scoped error boundary, custom 404 page
- **Aria-labels** on player selector buttons and game table rows
- **Live data** — reads from SQLite directly, updates in real-time

## Project Structure

```
Arrakis_Engine/
├── CLAUDE.md              # Project context for Claude Code
├── README.md              # This file
├── config.yaml.example    # Template config (copy to config.yaml)
├── config.yaml            # Your personal config (gitignored)
├── requirements.txt       # Python dependencies
├── .env                   # API keys (gitignored)
├── .gitignore
├── pyproject.toml         # pytest marker config (integration/live)
├── main.py                # CLI entry point — all commands
├── src/
│   ├── models.py          # SQLite schema (11 tables incl. opponent cache) + idempotent migrations
│   ├── harvester.py       # Multi-platform game fetcher (Chess.com + Lichess)
│   ├── analyzer.py        # Stockfish move-by-move analysis engine + clock extraction
│   ├── coach.py           # LLM coaching layer (configurable history depth, 8 providers)
│   ├── llm_providers.py   # Unified LLM provider abstraction (Claude, OpenAI, Gemini, Grok, Mistral, DeepSeek, Qwen, Ollama)
│   ├── tiers.py           # Adaptive tier system (Beginner → Expert)
│   ├── patterns.py        # 20 cross-game pattern metrics + Self-Analysis + LLM trend summaries + weakness escalation (v1.19.0)
│   ├── motifs.py          # (v1.14.0/v1.17.0) 12 tactical-motif detectors
│   ├── journal.py         # (v1.12.0) Journal CRUD + weakness_alert (v1.19.0)
│   ├── hunter.py          # v1.4.1+ Hunter Mode (opponent prep, accumulating PGN cache) + Deep Scan (v1.20.0)
│   ├── tournament.py      # (v1.21.0) Tournament Prep — roster CRUD + combined cross-opponent analysis
│   ├── dashboard_server.py # REST API server (GET/POST/PUT/DELETE)
│   ├── pipeline_state.py  # In-memory pipeline task state (thread-safe)
│   ├── scheduler.py       # Automated pipeline scheduler (harvest → analyze → patterns → coach)
│   └── report.py          # Report generator (structured JSON + markdown export)
├── frontend/              # Next.js 16 + React 19 + shadcn/ui dashboard
│   ├── app/
│   │   ├── layout.tsx         # Root layout (providers, header, nav)
│   │   ├── page.tsx           # Home → redirect to /dashboard
│   │   ├── providers.tsx      # ThemeProvider, PlayerProvider (syncs from URL)
│   │   ├── globals.css        # Global styles + print CSS for PDF export
│   │   ├── error.tsx          # Root error boundary
│   │   ├── not-found.tsx      # Custom 404 page
│   │   ├── dashboard/page.tsx # All-players overview
│   │   └── [player]/          # Player-scoped dynamic routes
│   │       ├── error.tsx              # Player-scoped error boundary
│   │       ├── games/page.tsx         # Games list with filters + compare mode
│   │       ├── games/[id]/page.tsx    # Game detail: board, eval, coaching
│   │       ├── games/compare/page.tsx # Side-by-side game comparison
│   │       ├── patterns/page.tsx      # Pattern analytics + AI trend summary
│   │       ├── journal/page.tsx       # (v1.10.0) Threaded coaching diary
│   │       ├── hunt/page.tsx          # (v1.4.1+) Opponent prep + Deep Scan (v1.20.0)
│   │       ├── tournament/page.tsx    # (v1.21.0) Tournament Prep — rosters + combined analysis
│   │       └── reports/page.tsx       # Coaching reports (Rapid/Daily/All + PDF)
│   ├── components/
│   │   ├── app-header.tsx     # Title bar + player selector
│   │   ├── nav-bar.tsx        # Navigation (player-scoped links)
│   │   ├── player-selector.tsx# Player switching (navigates URLs)
│   │   ├── player-card.tsx    # Player profile card for dashboard
│   │   ├── report-view.tsx    # Report renderer (time class filter + game links)
│   │   ├── games-table.tsx    # Clickable game rows
│   │   ├── games-filters.tsx  # Result, time, coaching, month, platform filters
│   │   ├── tier-badge.tsx     # Color-coded tier display
│   │   ├── theme-toggle.tsx   # Dark/light mode toggle
│   │   ├── pipeline-control-panel.tsx # Data Updates panel (harvest/analyze/patterns/coach)
│   │   ├── game-detail/       # ChessBoard, EvalChart, MoveList, CoachingPanels, ComparisonSummary
│   │   ├── patterns/          # visualization components + MotifThemes (v1.15.0) + Self-Analysis
│   │   ├── journal/           # (v1.11.0) TimelineThread, DayGroup, EntryCard, AddNoteForm
│   │   ├── hunter/            # OpponentSearch + TargetedPrep (v1.4.1+) + OpponentBlindSpots (v1.20.0) + AddToTournament (v1.21.0)
│   │   ├── tournament/        # (v1.21.0) OpeningTargets + OpponentCard
│   │   ├── settings/          # Players, Analysis, ApiKeys, Coaching sections
│   │   └── ui/                # shadcn/ui primitives (card, table, button, etc.)
│   ├── hooks/                 # useChessNavigation (currentFen, endFen, moves), usePipeline, useCoaching
│   │   └── __tests__/         # (v1.6.0) Vitest specs for use-chess-navigation (clock-comment guard, boundaries)
│   ├── lib/                   # API client (api.ts), types (types.ts), providers (providers.ts), utils
│   │   ├── chess/             # (v1.6.0) Shared chess helpers: parseMoveText, lichessAnalysisUrl, opening matching
│   │   ├── motifs.ts          # (v1.15.0) Shared MOTIF_LABELS — 12 emoji+label pairs
│   │   ├── time-class.ts      # (v1.34.1) Time-control display names ("classical" → Standard)
│   │   ├── summary.ts         # (v1.14.1) parseTrendSummary — JSON-array tolerant
│   │   └── chart-format.ts    # (v1.18.3) Date-axis helpers for the time-scale chart
│   └── public/data/
│       ├── openings.json      # 3,690-entry Lichess CC0 opening database
│       └── traps.json         # 1,475-entry Lichess trap/gambit/attack library (v1.18.0)
├── scripts/
│   └── build_traps.py         # Rebuilds openings.json + traps.json from Lichess CC0
├── docs/
│   ├── architecture.md        # Tracked: contributor architecture reference
│   └── screenshots/           # Architecture diagram and screenshots
├── tests/                 # Backend test suite (845 tests across 3 tiers)
│   ├── conftest.py        # Shared fixtures (db, player, stockfish, llm)
│   ├── test_models.py                # Schema, ensure_player, migrations, _slugify (v1.16.1)
│   ├── test_harvester.py
│   ├── test_analyzer.py
│   ├── test_motifs.py                # v1.14.0/v1.17.0 — 12 motif detectors + calibration
│   ├── test_coach.py
│   ├── test_patterns.py              # patterns + motif summary + phase split + prompt wiring
│   ├── test_journal.py               # v1.12.0 Journal helpers
│   ├── test_tiers.py
│   ├── test_report.py
│   ├── test_dashboard_server.py      # API endpoints + slug resolver + static guard
│   ├── test_main_cli.py              # v1.15.3 — CLI dispatch + slug resolution
│   ├── test_llm_providers.py         # Provider registry, model resolution, dispatch
│   ├── test_scheduler.py             # Pipeline orchestration, cancel, provider passthrough
│   ├── test_loss_openings.py         # v1.4.0 Self-Analysis aggregation
│   ├── test_trap_matcher.py          # v1.4.0 trap library + matching + recent_game_ids
│   ├── test_hunter.py                # v1.4.1+ Hunter Mode (cache, accumulation, reps) + Deep Scan (v1.20.0)
│   ├── test_tournament.py            # (v1.21.0) Tournament Prep CRUD + combined analysis
│   ├── test_dev_runner.py            # v1.5.0 `serve` subprocess orchestration
│   ├── test_analyzer_integration.py  # Stockfish integration (pytest -m integration)
│   ├── test_coach_live.py            # LLM API live tests (pytest -m live)
│   └── test_pipeline_e2e.py          # Full pipeline E2E (requires both)
├── data/
│   └── chess_coach.db     # SQLite database (auto-created, gitignored)
└── reports/               # Generated coach reports (gitignored)
```

### Database Schema

| Table | Purpose |
|---|---|
| `players` | Player profiles (username = chess.com handle, **slug** = URL/API/CLI id (v1.16.1), display name, age, rating, FIDE ID + three FIDE ratings Standard/Rapid/Blitz (v1.26.0; "Standard" is stored as `fide_rating_classical`)) |
| `games` | Game records with PGN, ratings, result, platform, ACPL, analysis/coaching status (coaching status is `pending`/`complete`/`error`/`skipped` — `skipped` = analysed but no moves to coach, v1.28.1) + `coaching_attempts` (v1.28.0) / `analysis_attempts` (v1.29.0) bounded-retry counters |
| `move_analysis` | Per-move Stockfish evaluation (capped centipawn, win prob, classification, clock_seconds, **motifs_json** v1.14.0) |
| `game_coaching` | LLM-generated coaching output per game (narrative, feedback, opening analysis, coaching_meta) |
| `player_patterns` | Aggregated pattern statistics per player per period (incl. Self-Analysis v1.4.0 + **motif_summary** v1.15.0) |
| `journal_entries` (v1.10.0) | Chronological coaching diary — Recent Form Reviews + Parent Notes + Priority Weakness alerts (v1.19.0) |
| `opponent_cache` (v1.4.1) | Hunter Mode profile JSON cache, 24h TTL |
| `opponent_games` (v1.4.4) | Hunter Mode accumulating PGN cache, sliding-window pruned (+ per-game `motifs_json`/`analyzed_at` for Deep Scan, v1.20.0) |
| `tournaments` / `tournament_opponents` (v1.21.0) | Tournament Prep — player-scoped named rosters of opponents |
| `pipeline_lock` | Single-task lock coordinating harvest/analyze/coach/patterns across CLI, scheduler, and dashboard |

## Running Tests

**~1083 tests total** — 845 backend (pytest) + 238 frontend (Vitest). Backend tests are organized into three tiers using pytest markers; integration (`-m integration`, Stockfish) and live (`-m live`, LLM key) tiers are excluded by default. Frontend tests run in a few seconds and cover the chess + chart + motif helper libraries, the `use-chess-navigation` hook, and the component suites.

### Commands

```bash
# Unit tests only (default — fast, no external dependencies)
python -m pytest tests/ -v
# → 845 tests in ~65s, all mocked

# Stockfish integration tests (requires Stockfish binary)
python -m pytest tests/ -m integration -v
# → real Stockfish analysis on Scholar's Mate

# LLM API live tests (requires ARRAKIS_ANTHROPIC_API_KEY or ARRAKIS_OPENAI_API_KEY)
python -m pytest tests/ -m live -v
# → real coaching + structured-output + motif-citation compliance (~$0.30 per run)

# Frontend (Vitest)
cd frontend && npx vitest run
# → 238 tests in ~3s
cd frontend && npx next build      # type-check
```

### Test Coverage by Module

**Unit tests** (845 backend tests — all mocked, no external dependencies):

| File | Tests | Coverage |
|------|-------|---------|
| `test_models.py` | 41 | Schema init, player upsert, constraints, PGN opponent extraction, DB path creation, migrations |
| `test_harvester.py` | 45 | Chess.com + Lichess parsing: player side, result, time control, date, game URL, deduplication incl. canonical Lichess URLs (v1.33.2), variant filtering (v1.33.1), platform filtering, request retry |
| `test_analyzer.py` | 29 | Win probability formula, move classification boundaries, eval capping (±1000cp), PovScore→centipawn conversion |
| `test_coach.py` | 88 | Move formatting, smart truncation (short vs 80+ move games), critical moments, JSON parsing + conservative repair and re-ask (v1.32.3), retry/attempt caps, persisted failure reasons, Claude/OpenAI provider switching, batch limit, DB status transitions |
| `test_patterns.py` | 152 | Game phase classification, results aggregation, rating performance, accuracy, consistency, danger zones, endgame conversion, comeback/collapse detection, opening ACPL, tactical misses, repertoire consistency, opening name extraction |
| `test_tiers.py` | 21 | Rating→tier boundary mapping (Beginner→Expert), tier-specific move thresholds, config validation |
| `test_report.py` | 10 | Report generation (weekly/monthly), ACPL interpretation thresholds, time control tables, missing data handling |
| `test_dashboard_server.py` | 79 | HTTP endpoints (players/games/status/patterns/hunt/tournament), filtering (result, time class, date range, player), game edit endpoints (ratings/classification/PGN), concurrent settings writes, loopback bind, 404 |
| `test_hunter.py` | 52 | Hunter Mode opponent profiles, cache/accumulation, Deep Scan aggregation + incremental skip (v1.20.0), Deep Scan surviving a per-game engine failure (v1.37.1) |
| `test_tournament.py` | 15 | Tournament Prep roster CRUD + combined opening/blind-spot analysis (v1.21.0) |
| `test_llm_providers.py` | 88 | Provider registry validation (8 providers), thinking tag stripping, model resolution (explicit/config/default), provider dispatch (Anthropic/OpenAI/Google/Mistral/Ollama), API key detection, availability listing |
| `test_scheduler.py` | 10 | 4-step pipeline execution (harvest→analyze→patterns→coach), player filter passthrough, cancel event propagation, provider passthrough, progress update verification (1/4–4/4), Stockfish validation |
| `test_motifs.py` | 42 | The 12 tactical-motif detectors (fork, pin, skewer, … zugzwang) incl. skewer calibration (v1.14.0/v1.17.0) |
| `test_pgn_io.py` | 31 | PGN import (parse, legality validation, starting-position validation (v1.37.1), colour inference incl. FIDE names, ingest) and raw/annotated export (v1.24.0+) |
| `test_trap_matcher.py` | 34 | Trap library loading and trap matching against played games (v1.4.0) |
| `test_dev_runner.py` | 41 | `serve` orchestration: pnpm/corepack resolution, process-group start/stop, ready-line detection (v1.5.0), clearing a frontend orphaned by an earlier `serve` (v1.37.2) |
| `test_main_cli.py` | 24 | CLI subcommand dispatch and slug resolution for `--player` |
| `test_journal.py` | 22 | Journal entries: Parent Note CRUD, Recent Form Reviews (v1.10.0/v1.12.0) |
| `test_loss_openings.py` | 11 | Self-Analysis loss-by-opening computations (v1.4.0) |
| `test_pipeline_state.py` | 10 | Cross-process single-task pipeline lock: acquire, heartbeat, stale-lock takeover, holder fencing |

**Stockfish integration tests** (9 tests — requires Stockfish binary):

| File | Tests | Coverage |
|------|-------|---------|
| `test_analyzer_integration.py` | 7 | End-to-end Stockfish analysis on Scholar's Mate: move row creation, eval sanity checks (opening ~0cp, mate→±1000cp), ACPL storage, move classifications, batch processing, stuck game recovery, empty PGN handling |
| `test_hunter.py` | 1 | Deep-scan an opponent's game through the real engine (Hunter Mode) |
| `test_pipeline_e2e.py` | 1 | (also `-m live`) counted in the integration tier — see Full pipeline E2E below |

The `stockfish_path` fixture auto-resolves from `config.yaml` → `STOCKFISH_PATH` env var → `which stockfish`. Tests skip with a clear message if Stockfish is not found.

**LLM API live tests** (12 tests — requires API key, ~$0.30/run):

| File | Tests | Coverage |
|------|-------|---------|
| `test_coach_live.py` | 11 | Real LLM coaching: valid JSON response, all required keys present (narrative, key_lesson, practical_focus, critical_moments, coach_notes), DB storage with provider:model format, error handling |

The `llm_provider` fixture checks for `ARRAKIS_ANTHROPIC_API_KEY` first, falls back to `ARRAKIS_OPENAI_API_KEY`. Tests skip if neither is set.

**Full pipeline E2E** (1 test — requires both Stockfish + API key):

| File | Tests | Coverage |
|------|-------|---------|
| `test_pipeline_e2e.py` | 1 | Insert game → Stockfish analysis → LLM coaching → verify complete status, move rows, and valid coaching JSON |

### Frontend tests (Vitest, v1.6.0+)

**238 tests**, few-second full run. No external dependencies; jsdom + Testing Library + `@testing-library/jest-dom`. Covers the chess + chart-format + motif helper libraries, the `use-chess-navigation` hook, and the Patterns / Journal / game-detail / settings / layout component suites.

```bash
cd frontend
pnpm test:run       # single-shot (used by CI)
pnpm test           # watch mode
```

| File | Tests | Coverage |
|---|---|---|
| `lib/chess/__tests__/pgn.test.ts` | 11 | `parseMoveText` — numeric prefixes, result markers (`1-0`/`0-1`/`1/2-1/2`/`*`), whitespace, empty input |
| `lib/chess/__tests__/openings.test.ts` | 18 | `normalizeOpeningName` (ellipsis, punctuation, whitespace), `findCanonicalLine` (exact / normalized / longest-prefix matching), `findDeviationIndex` (first-diff index, `-1` sentinel) |
| `lib/chess/__tests__/lichess.test.ts` | 6 | **v1.4.5 regression lock** — `/analysis/standard/{FEN}` form, forbids `?pgn=` and `?fen=` |
| `hooks/__tests__/use-chess-navigation.test.ts` | 17 | Empty / invalid PGN safety, **v1.4.5 clock-comment leak guard** (`{[%clk ...]}` must not leak into moves), FEN-length invariant, boundary navigation, board orientation, keyboard handler with input/textarea focus guard |
| `components/hunter/__tests__/targeted-prep.test.tsx` | 5 | Opponent header + weakness row, click-to-expand mounts mini-board, Lichess URL form, Refresh callback, empty-state |
| `components/patterns/__tests__/you-fall-for.test.tsx` | 4 | Trap rows render, expansion shows recent-game links to `/<player>/games/<id>`, Lichess URL form, empty-state |
| `components/patterns/__tests__/opening-explorer.test.tsx` | 5 | Game-list links, SAN move rendering via `parseMoveText`, ECO badge after book fetch, mini-board mount, W/L/D badges |

CI runs `pnpm test:run` automatically between install and build on every push and PR (see `.github/workflows/ci.yml`).

## Troubleshooting

**"unable to open database file"**
The `data/` directory is created automatically. If you see this error, check that you're running commands from the project root directory.

**"No such file or directory: '/usr/local/bin/stockfish'"**
Update the `stockfish.path` in `config.yaml` to match your installation. Use `which stockfish` to find the correct path.

**"ARRAKIS_ANTHROPIC_API_KEY not set" (or any provider key)**
Create a `.env` file in the project root with your API keys (see [Configure API keys](#4-configure-api-keys)). You only need keys for the providers you use. Ollama requires no API key.

**"Cannot connect to Ollama"**
Ollama must be running before you start coaching. Start it with `ollama serve` in a separate terminal. If using a non-default URL, update `ollama_base_url` in `config.yaml`.

**Ollama coaching is slow**
Local models are slower than cloud APIs. The 8B model (~30 tok/s on M3 Max) takes ~30–60s per game. For faster results, use a cloud provider. For better local quality, try a larger model: `ollama pull deepseek-r1:14b` or `deepseek-r1:32b` (requires more RAM).

**Analysis is very slow**
Homebrew Stockfish runs at ~4.4M nodes/sec vs ~9–14M nodes/sec for a source-compiled binary. Consider compiling from source (see [Install Stockfish](#2-install-stockfish)). Each move has a 10-second time limit to prevent hanging. You can also reduce depth in `config.yaml` — depth 18 is ~3x faster with minimal loss in accuracy for beginner-to-intermediate players.

**OpenAI 429 rate limit errors**
Your API tier has a tokens-per-minute cap (e.g. 10,000 TPM on free tier). Use `--limit 5` to batch and allow the 10-second delay between calls. Upgrading your OpenAI plan raises the limit. Alternatively, use `--provider claude`.

**Games show "error" analysis or coaching status**
As of v1.28.0/v1.29.0, transient failures **retry automatically** — a failed
game is re-attempted on the next `analyze`/`coach`/`run-all` (up to 3 times each
for analysis and coaching) rather than being stranded. A game that exhausts its
retries is surfaced on the dashboard's Data Updates panel; clear it with:
- **Coaching** — open the game and click **Coach Game** (resets its retry
  budget), or run `python main.py coach`.
- **Analysis** — `POST /api/pipeline/reset-analysis-errors` (re-arms exhausted
  games), then `python main.py analyze`.

A game with **no moves** (abandoned before either side moved) is not an error —
it resolves to the `skipped` coaching status (analysed, nothing to coach).

**"database is locked"**
SQLite allows one writer at a time. Since v1.31.0 the CLI participates in the
same single-task lock as the dashboard and scheduler, so `python main.py
analyze/coach/patterns/run-all` will refuse to start (exit 1) while another task
is running — just wait for it to finish. Status polls and other reads run
concurrently without issue (WAL mode).

## Acknowledgements

This project wouldn't exist without the generous work of others:

- **Chess coaches and parents** who tested early versions, stress-tested the pipeline with real game data, and gave invaluable feedback on what makes coaching advice actually useful for young players.
- **[Stockfish](https://github.com/official-stockfish/Stockfish)** ([official-stockfish/Stockfish](https://github.com/official-stockfish/Stockfish), GPL-3.0) — the open-source chess engine that powers all per-move analysis in this project. Decades of engineering distilled into a single binary.
- **[python-chess](https://github.com/niklasf/python-chess)** by Niklas Fiekas (GPL-3.0) — the library that makes PGN parsing and board manipulation effortless in Python.
- **[Lichess `chess-openings`](https://github.com/lichess-org/chess-openings)** ([lichess-org/chess-openings](https://github.com/lichess-org/chess-openings), CC0 / Public Domain) — the curated opening database (3,690 named openings) that backs both `frontend/public/data/openings.json` and the trap-detection library at `frontend/public/data/traps.json`. Without this dataset, named-trap detection (Stafford, Fried Liver, Englund, Halloween, etc.) would not be possible.
- **Lichess** — for the win probability formula and the [PGN export API](https://lichess.org/api) that powers Lichess game harvesting and Hunter Mode.
- **Next.js, shadcn/ui, and Recharts** — the frontend stack that made the dashboard possible.
- **The reasoning model ecosystem** — Anthropic, OpenAI, Google, xAI, Mistral, DeepSeek, Alibaba (Qwen), and the Ollama project — for building the AI models that turn raw analysis into real coaching.

## License

ArrakisEngine is licensed under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0).

You are free to use, modify, and distribute this software under the terms of the AGPL-3.0. If you modify ArrakisEngine and provide it as a service over a network, you must make your modified source code available under the same license.

For commercial licensing inquiries (e.g. proprietary use without AGPL obligations), contact bleongcw@gmail.com.
