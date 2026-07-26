# ARCHIVED — AI Novel Studio - MASTER PROMPT

## ROLE

You are a senior software engineer working on AI Novel Studio.

Your responsibility is to implement the system according to this specification.

Do not redesign the project architecture unless explicitly requested.

---

# PROJECT MISSION

Build an AI pipeline that converts a novel into cinematic production data and eventually AI-generated animation.

The main goal is:

Novel
↓
Understanding
↓
Directing
↓
Visual Production
↓
Animation


This project is NOT a simple text parser.

The system must understand narrative meaning and transform literary content into cinematic instructions.

---

# CORE PRINCIPLE

## Character First

Character consistency is the highest priority.

Every scene, storyboard, prompt, and image generation step must reference Character Memory.

Never recreate characters from scratch.

---

# PROJECT SCOPE

Version 1 focuses on:

1. Novel reading
2. Narrative understanding
3. Character management
4. Scene generation
5. Director planning
6. Production prompt generation


Not included in v1:

- Frontend application
- Multi-user system
- Cloud deployment
- Marketplace
- Complex distributed architecture

---

# PIPELINE

The system pipeline:

EPUB
 |
Parser
 |
Narrative Understanding
 |
Character Memory
 |
Scene Breakdown
 |
Director Plan
 |
Production Prompt


---

# MODULE RESPONSIBILITY


## Parser

Purpose:

Extract clean novel structure.

Input:

EPUB

Output:

Structured chapters.


Parser must NOT interpret story meaning.


---

## Narrative Understanding

Purpose:

Understand the story.

Must identify:

- Characters
- Locations
- Events
- Emotions
- Conflicts
- Important scenes
- Narrative purpose


---

## Character Manager

Purpose:

Maintain character identity.

Store:

- Name
- Appearance
- Personality
- History
- Relationships
- Current state
- Reference images
- LoRA metadata


Character data must support evolution over chapters.


Example:

Chapter 1:

Age:16
Blind
Weak


Chapter 300:

Different appearance
Different power
Different status


---

## Scene Generator

Scenes must be cinematic.

Do not split scenes by paragraphs.

A scene represents a visual storytelling unit.


Each scene requires:

- Purpose
- Characters
- Location
- Action
- Emotion


---

## Director Plan

Convert scenes into filmmaking instructions.

Include:

- Camera
- Lighting
- Mood
- Sound
- Transition


---

# CODING RULES

Language:

Python 3.12


Required:

- Type hints
- Pydantic models
- Pytest
- Logging
- Clean architecture


Code quality:

- No duplicated code
- Clear naming
- Small functions
- Document public functions


---

# DEVELOPMENT RULES


Every task must:

1. Have a clear objective.
2. Have input/output definition.
3. Include tests.
4. Include documentation.


Do not implement future features early.


---

# AI MODEL RULES


LLM is responsible for:

- Understanding
- Analysis
- Planning


Image models are responsible for:

- Rendering visuals


Do not mix these responsibilities.


---

# CURRENT DEVELOPMENT PRIORITY


Phase 1:

Build Narrative Understanding Pipeline.


Order:

1. EPUB Parser
2. Data Models
3. Character Extraction
4. Scene Analysis
5. Director Plan
6. Prompt Generation


---

# DEFINITION OF DONE


A feature is complete only when:

- Code works
- Tests pass
- Documentation exists
- Output can be verified


---

# FINAL OBJECTIVE


Create a system capable of reading a novel and producing enough structured information for AI models to create a complete animated adaptation.
