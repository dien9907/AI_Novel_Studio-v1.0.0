# ARCHIVED — AI Novel Studio - TASKS.md


# Development Strategy

The project must be developed incrementally.

Each task must:

- Have clear scope.
- Include tests.
- Include documentation.
- Not modify unrelated modules.


Development order:

Foundation

↓

Novel Understanding

↓

Character System

↓

Scene System

↓

Director System

↓

Generation Integration


---

# PHASE 1 - Foundation


## TASK 001 - Project Initialization


Objective:

Create the initial project structure.


Create:


src/
tests/
docs/
projects/
configs/
scripts/


Requirements:

- Python 3.12
- Virtual environment
- Package management
- Basic README


Done when:

Project can run successfully.


---

# TASK 002 - Configuration System


Objective:

Create centralized configuration.


Support:


- Project paths
- API keys
- Model settings


Output:


config/
    settings.py


Done when:

Application can load configuration.



---

# TASK 003 - Logging System


Objective:

Create unified logging.


Requirements:


- Console logging
- File logging
- Error logging


---

# PHASE 2 - Novel Processing


# TASK 004 - EPUB Parser


Objective:

Read EPUB files.


Input:


novel.epub


Output:


chapter.json


Requirements:


- Extract chapters
- Preserve order
- Preserve title


---

# TASK 005 - Text Cleaner


Objective:


Normalize extracted text.


Handle:


- HTML
- Empty lines
- Formatting issues


---

# TASK 006 - Chapter Manager


Objective:


Manage chapter data.


Functions:


- Save chapter
- Load chapter
- Update status


---

# PHASE 3 - Narrative Understanding


# TASK 007 - Data Models


Create models:


- Chapter
- Character
- Location
- Event
- Scene


Use:

Pydantic


---

# TASK 008 - Character Extractor


Objective:


Identify characters from chapters.


Output:


characters.json


Must detect:


- Name
- Role
- Appearance
- Actions


---

# TASK 009 - Location Extractor


Identify:


- Places
- Regions
- Important environments


Output:


locations.json


---

# TASK 010 - Event Analyzer


Identify:


- Important events
- Cause
- Result


---

# TASK 011 - Emotion Analyzer


Analyze:


- Character emotions
- Scene emotions
- Emotional changes


---

# PHASE 4 - Character Memory System


# TASK 012 - Character Database


Create storage system.


Support:


- Create character
- Update character
- Search character


---

# TASK 013 - Character Version System


Support:


Character evolution.


Example:


Chapter 1:

Weak
Blind


Chapter 200:

Strong
Different appearance


History must remain.



---

# TASK 014 - Character Reference Manager


Manage:


- Reference images
- Character sheets
- Metadata


---

# TASK 015 - LoRA Metadata Manager


Manage:


- LoRA name
- Version
- Training information


No training yet.


---

# PHASE 5 - Scene System


# TASK 016 - Scene Generator


Convert events into scenes.


Each scene:


- Purpose
- Characters
- Location
- Action
- Emotion


---

# TASK 017 - Scene Importance Classifier


Classify:


- Normal
- Important
- Critical


---

# TASK 018 - Scene Timeline Manager


Maintain story order.



---

# PHASE 6 - Director System


# TASK 019 - Camera Planner


Generate:


- Shot type
- Angle
- Movement


---

# TASK 020 - Lighting Planner


Generate:


- Lighting style
- Mood


---

# TASK 021 - Audio Planner


Generate:


- Music
- Sound effect suggestion


---

# TASK 022 - Director Plan Generator


Combine:


Scene

↓

Camera

↓

Lighting

↓

Audio



Output:


director_plan.json


---

# PHASE 7 - Prompt System


# TASK 023 - Character Prompt Generator


Generate character descriptions from database.


Important:

Do not invent new appearance.


---

# TASK 024 - Environment Prompt Generator


Generate environment prompts.


---

# TASK 025 - Cinematic Prompt Composer


Combine:


Character

+

Scene

+

Director Plan


Output:


production_prompt.json



---

# PHASE 8 - Generation Integration


# TASK 026 - ComfyUI Client


Connect to ComfyUI API.


---

# TASK 027 - Workflow Loader


Load workflow JSON.


---

# TASK 028 - Image Generation Queue


Manage rendering jobs.


---

# TASK 029 - Asset Manager


Store generated images.


Track:


- Scene
- Character
- Prompt
- Seed


---

# PHASE 9 - Video System


# TASK 030 - Frame Manager


Manage image sequences.


---

# TASK 031 - Video Generator Interface


Create abstraction for:


- Wan
- Other models


---

# TASK 032 - Export System


Export:


- Video
- Subtitle
- Metadata


---

# PHASE 10 - Quality Control


# TASK 033 - Pipeline Validator


Check:


- Missing character data
- Missing scenes
- Invalid references


---

# TASK 034 - Production Report


Generate:


- Completed scenes
- Failed jobs
- Quality status



---

# Final Milestone


System can:


Input:


novel.epub


Output:


characters.json
scenes.json
director_plan.json
production_prompt.json
images
video


---

# Important Rule

Do not skip directly to image generation.

The system must understand the novel first.
