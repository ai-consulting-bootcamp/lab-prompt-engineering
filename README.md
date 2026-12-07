# Prompt Engineering Lab

This repository contains everything you need for this lab.

## Files

- [`instructions.md`](./instructions.md) — the lab instructions
- [`rubric.md`](./rubric.md) — how your submission is graded; this is what the AI reviewer checks your PR against
- [`prompt_engineering_lab.ipynb`](./prompt_engineering_lab.ipynb) — notebook starter with API and repeat-run helpers

## Set up the lab

1. Create and activate a virtual environment:
   - macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`
   - Windows PowerShell: `py -m venv .venv; .venv\Scripts\Activate.ps1`
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Add `OPENAI_API_KEY=your-key` to a local `.env` file. Do not commit the key.
4. Open `prompt_engineering_lab.ipynb` in JupyterLab or VS Code and select the `.venv` interpreter.
5. Run the setup cell. API calls happen only when you explicitly run a test cell.

## How to submit this lab

1. **Fork** this repository.
2. Do the work described in `instructions.md`, committing to your fork.
3. Open a **pull request** back into this repository.
4. You'll receive **AI feedback** on your PR based on `rubric.md`. Address any blocking feedback and push updates to the same PR.

## Submission hygiene

- Keep this repository scoped to this lab only — no unrelated projects or personal files.
- Use clear, descriptive filenames.
- Remove secrets, API keys, and tokens before committing.
