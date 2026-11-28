# AgriTrade AI

Multimodal farmer-cooperative sale decision support prototype.

## Current status
- CP1 design draft prepared; mentor approval pending.
- First five manually specified evaluation cases included in `eval/`.
- Application implementation starts after design approval and Nexus API format verification.

## Setup (after implementation)
Create a virtual environment, install `requirements.txt`, copy `.env.example` to `.env`, and add the assigned Nexus credentials locally. Never commit `.env`.

## Important calculation rule
Unknown costs are `null`, not zero. The app must not declare a definitive winner while required cost information is missing. All arithmetic is performed in application code, not by an LLM.
