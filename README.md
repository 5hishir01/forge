# Forge
> Autonomous scientific illustration agent - powered by Nunchaku + Gemini

**One-line pitch:** "Forge is an autonomous AI agent that generates and repairs scientific illustrations using Gemini 2.0 Flash for vision reasoning and Nunchaku FLUX.1 for ultra-fast image generation and editing."

## The Problem

Scientific illustration workflows are slow, iterative, and fragile:
- Researchers and educators often need many manual revision cycles.
- Existing image tools frequently drift off-target after repeated edits.
- Quality control for anatomical and biological accuracy is hard to automate.

Forge addresses this by running an autonomous repair loop that can generate, inspect, fix, and re-evaluate scientific visuals.

## How Forge Works

Forge runs a closed-loop agent cycle:

```text
+------------------+
|   PERCEIVE       |
| Gemini Vision QA |
+--------+---------+
         |
         v
+--------+---------+
|      PLAN        |
| prioritize edits |
+--------+---------+
         |
         v
+--------+---------+
|       ACT        |
| FLUX.1-Kontext   |
| apply edit       |
+--------+---------+
         |
         v
+--------+---------+
|     EVALUATE     |
| before vs after  |
| Gemini scoring   |
+--------+---------+
         |
   if needed, loop
```

## Two Modes

### 1) Generate
`text -> illustration`

1. Refine user concept prompt with Gemini 2.0 Flash
2. Generate base image with Nunchaku-quantized FLUX.1-dev
3. Perceive quality and repair iteratively

### 2) Repair
`degraded image -> restored illustration`

1. Analyze uploaded image defects
2. Plan high-impact repair actions
3. Execute FLUX.1-Kontext edits with evaluation feedback loop

## Why Nunchaku

- Quantized FLUX pipelines enable low-latency iterative editing loops
- ~3x faster than baseline workflows in our hackathon tests
- Sub-10s per edit on H100-class GPUs (workload-dependent)
- Fast enough to keep autonomous multi-step correction practical

## Stack

| Layer | Technology |
|---|---|
| Image generation/editing | Nunchaku FLUX.1-dev + FLUX.1-Kontext |
| Reasoning + vision QA | Gemini 2.0 Flash |
| Backend API | Flask |
| Frontend | React + Vite |

## Setup

### 1) Create environment (Conda)

```bash
conda create -n forge python=3.11 -y
conda activate forge
```

### 2) Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure environment variables

Create `.env` from `.env.example`:

```bash
cp .env.example .env
```

Then set:
- `GEMINI_API_KEY=...`
- `NUNCHAKU_MODEL_PATH=...` (optional local path if you use one)

### 4) Model download (Hugging Face)

Forge loads these model IDs at runtime:
- `nunchaku-tech/svdq-int4-flux.1-dev`
- `nunchaku-tech/nunchaku-flux.1-kontext-dev` (variant: `svdq-int4_r32-flux.1-kontext-dev`)

Optional pre-download (example):

```bash
python -c "from diffusers import FluxPipeline; FluxPipeline.from_pretrained('nunchaku-tech/svdq-int4-flux.1-dev')"
python -c "from diffusers import FluxKontextPipeline; FluxKontextPipeline.from_pretrained('nunchaku-tech/nunchaku-flux.1-kontext-dev', variant='svdq-int4_r32-flux.1-kontext-dev')"
```

## Demo

Generate mode:

```bash
python demo/run_demo.py generate "your concept here"
```

Repair mode:

```bash
python demo/run_demo.py repair ./path/to/images/
```

## Hackathon

- Built at: **Nunchaku Hack 2025**
- Track: **Build with Nunchaku**

## Why the Name "Forge"

Named after Marvel's **Forge** - the mutant who intuitively understands and repairs any broken technology.

