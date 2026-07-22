# AI Novel Studio - ARCHITECTURE.md


# 1. System Overview


AI Novel Studio is a pipeline system that converts novels into cinematic production data.


High-level flow:


Novel Input

↓

Novel Parser

↓

Narrative Understanding Engine

↓

Character Memory System

↓

Scene Planning System

↓

Director Planning System

↓

Production Prompt System

↓

AI Generation Pipeline



---

# 2. Core Architecture

                Novel File
                   |
                   v

          +----------------+
          | Novel Parser   |
          +----------------+

                   |
                   v

          +----------------+
          | Narrative      |
          | Understanding  |
          +----------------+

                   |
                   v

          +----------------+
          | Character      |
          | Memory System  |
          +----------------+

                   |
                   v

          +----------------+
          | Scene Planner  |
          +----------------+

                   |
                   v

          +----------------+
          | Director Plan  |
          +----------------+

                   |
                   v

          +----------------+
          | Prompt Engine  |
          +----------------+

                   |
                   v

          Image / Video AI


---

# 3. Module Responsibilities


# 3.1 Novel Parser


## Responsibility

Convert raw novel files into structured text.


Input:
.epub
Output:
Chapter
Paragraph
Metadata



The parser DOES NOT:

- Analyze story
- Extract character meaning
- Generate scenes


Its only responsibility is text extraction.


---

# 3.2 Narrative Understanding Engine


## Responsibility

Understand the meaning of the story.


Input:

Structured chapter text


Output:

Narrative data


Must identify:


## Characters

- Who appears
- Their role
- Their action


## Events

- What happened
- Why it happened
- Consequences


## Emotion

- Character emotional state
- Emotional changes


## Story Purpose

Why this chapter exists in the story.


---

# 3.3 Character Memory System


## Responsibility

Maintain character identity across the entire novel.


This is the core module.


Every character contains:

Identity
Appearance
Personality
History
Relationships
Current State
Visual References
Generation Metadata

Example:


Chapter 1:


Name:
Lạc Nam
Age:
16
State:
Blind
Condition:
Weak


Later chapters:


Age:
Different
Power:
Advanced
Appearance:
Changed


The system must support version history.



---

# 3.4 Scene Planning System


## Responsibility

Convert narrative events into visual scenes.


Input:

Narrative data


Output:


Scene objects



Each scene:

Scene ID
Purpose
Characters
Location
Action
Emotion
Importance
Duration



Important:

Scenes are NOT created by paragraph splitting.

They are created by cinematic logic.



---

# 3.5 Director Planning System


## Responsibility

Convert scenes into filmmaking decisions.


Each scene must define:


Camera:

- Shot type
- Movement
- Angle


Lighting:

- Time
- Mood
- Style


Audio:

- Music
- Sound effects


Transition:

- Cut
- Fade
- Camera movement



---

# 3.6 Prompt Engine


## Responsibility

Convert director plans into AI generation prompts.


Input:

Character Data

Scene Data

Director Plan


Output:


Positive Prompt
Negative Prompt
Generation Parameters



---

# 4. Data Flow Rule


Every module communicates through structured data.


Example:


Parser output:

chapter.json


Analyzer input:

chapter.json


Analyzer output:

narrative.json


No module should directly access another module's internal data.



---

# 5. Storage Architecture


Recommended:


projects/
novel_name/

    chapters/

    characters/

    locations/

    scenes/

    prompts/

    outputs/



Each project is isolated.



---

# 6. AI Responsibility Separation


LLM:


Responsible for:

- Understanding
- Reasoning
- Planning


Image Model:


Responsible for:

- Rendering visuals


Video Model:


Responsible for:

- Animation



Do not mix responsibilities.



---

# 7. Version 1 Architecture Limits


Do NOT implement:


- Microservices

- Cloud deployment

- Multi-user

- Complex frontend

- Distributed processing


Focus on local production pipeline.



---

# 8. Future Expansion


Possible future additions:


- Web UI

- Cloud rendering

- Multiple AI providers

- Automatic LoRA training

- Voice generation

- Multi-language dubbing


These are NOT part of Version 1.



---

# 9. Architecture Principle


The system should behave like a film production pipeline:


Writer

↓

Script Analyst

↓

Character Designer

↓

Director

↓

Storyboard Artist

↓

Animator



AI Novel Studio combines these roles into one automated workflow.