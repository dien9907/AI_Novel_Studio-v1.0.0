# ARCHIVED — AI Novel Studio - PROJECT.md

## 1. Project Overview

Name:

AI Novel Studio


Purpose:

Build an AI-assisted pipeline that converts a novel into cinematic production data and AI-generated animation.


The system transforms:

Novel Text

↓

Narrative Understanding

↓

Character & World Memory

↓

Director Plan

↓

Storyboard

↓

Visual Production


---

# 2. Vision

The goal is not to create a text-to-image generator.

The goal is to create a system that understands a story deeply enough to help produce an animated adaptation.


The system should understand:

- Characters
- Relationships
- World rules
- Events
- Emotions
- Story progression
- Cinematic presentation


---

# 3. Core Problem

Current AI generation problems:

1. Character inconsistency

The same character changes appearance between scenes.


2. Poor story understanding

AI generates images based only on keywords.


3. Lack of cinematic planning

AI does not know:

- camera angle
- scene importance
- emotional timing
- visual storytelling


AI Novel Studio solves these problems by introducing narrative intelligence before generation.


---

# 4. Main Goal

Given:

A novel file

Example:

con-duong-ba-chu.epub

The system should produce:

Chapter Analysis
↓
Character Database
↓
Scene Breakdown
↓
Director Plan
↓
Production Prompt


These outputs must be usable for AI image/video generation.


---

# 5. Version 1 Scope


## Included


### Novel Processing

Support:

- EPUB

Future:

- TXT
- Markdown
- PDF


---

### Narrative Understanding

The system must identify:

- Main characters
- Supporting characters
- Locations
- Events
- Conflicts
- Emotional changes


---

### Character Memory


Maintain:

- Appearance
- Personality
- History
- Relationships
- Current state


Characters must evolve over time.


Example:


Chapter 1:

Lạc Nam
Age:16
Blind
Weak
Blue robe

Later:

Lạc Nam
Stronger
Different outfit
New abilities



---

### Scene Planning


Convert text into cinematic scenes.


Each scene contains:

- Purpose
- Characters
- Location
- Action
- Emotion


---

### Director Planning


Generate:

- Camera direction
- Lighting
- Mood
- Sound
- Transition


---

### Prompt Generation


Create production-ready prompts for image models.


---

# 6. Out of Scope Version 1


Not included:

- Web application
- Mobile application
- Multi-user system
- Cloud infrastructure
- Payment system
- Marketplace
- Automatic publishing


---

# 7. Design Philosophy


## Character First

Character consistency has highest priority.


Every visual generation step must reference character memory.


---

## Human Assisted AI

AI handles:

- analysis
- planning
- generation


Human handles:

- creative approval
- final design decisions


---

## Modular Development

Each module must have:

- Clear responsibility
- Defined input
- Defined output
- Test coverage


---

# 8. Success Criteria


Version 1 is successful when:


Input:

novel.epub


Output:

characters.json
locations.json
scenes.json
director_plan.json
production_prompts.json



with enough information to create the first animated episode.


---

# 9. Development Priority


Priority order:


1. Narrative Understanding

2. Character Memory

3. Scene Planning

4. Director Planning

5. Prompt Generation

6. Image Generation Integration

7. Video Integration


---

# 10. Final Goal


Create a reusable AI pipeline capable of transforming novels into animated productions while maintaining:

- Story accuracy
- Character consistency
- Cinematic quality
- Expandability
