# AI Novel Studio - PIPELINE.md


# 1. Pipeline Overview


AI Novel Studio converts a novel into cinematic production data through multiple stages.



Novel Input
↓
Extraction
↓
Narrative Understanding
↓
Memory Building
↓
Scene Planning
↓
Director Planning
↓
Prompt Generation
↓
AI Generation
↓
Export



---

# 2. Stage 1 - Novel Import


## Purpose

Import novel source into the project.



Input:


.epub


Output:


Project Source



Process:


1. Validate file.
2. Extract metadata.
3. Extract chapters.
4. Store raw content.



Example:


projects/
con_duong_ba_chu/
source/
chapter_001.xhtml
chapter_002.xhtml



---

# 3. Stage 2 - Text Processing


## Purpose

Convert raw text into structured chapters.



Tasks:


- Remove HTML.
- Normalize text.
- Preserve paragraph order.
- Detect chapter boundaries.



Output:


```json
{
 "chapter_id":"001",

 "title":"Hai số phận",

 "paragraphs":[]
}
4. Stage 3 - Narrative Understanding
Purpose
Understand story meaning.
This stage uses LLM.
Input:
Chapter JSON
Output:
Narrative Data
Analyze:
Characters
Who appears?
What do they do?
Current state?
Events
What happened?
Why?
Consequences?
Emotion
Character emotion.
Scene emotion.
Importance
Classify:
Normal
Important
Major
Critical
5. Stage 4 - Character Memory Update
Purpose
Maintain character consistency.
Input:
Narrative Data
Process:
Check:
Does character exist?
If yes:
Update state.
If no:
Create new character.
Example:
Before:
Lạc Nam

Age 16

Blind

Weak
After:
Lạc Nam

New event added

New relationship added

Never overwrite history.
6. Stage 5 - Scene Planning
Purpose
Convert narrative events into cinematic scenes.
Input:
Narrative Data

+

Character Memory

+

Location Memory
Output:
Scene List
Each scene requires:
Scene ID

Purpose

Characters

Location

Action

Emotion

Importance

7. Stage 6 - Director Planning
Purpose
Transform scenes into filmmaking instructions.
Input:
Scene
Output:
Director Plan
Includes:
Camera
Shot type
Camera angle
Movement
Lighting
Time
Atmosphere
Color mood
Audio
Music
Sound effects
Transition
Cut
Fade
Camera movement
8. Stage 7 - Prompt Generation
Purpose
Generate AI generation instructions.
Input:
Character

Location

Scene

Director Plan
Output:
Production Prompt
Prompt contains:
Character appearance

Environment

Action

Camera

Lighting

Style

Quality
Important:
Prompt Engine does NOT invent character details.
It reads from Character Memory.
9. Stage 8 - Image Generation
Purpose
Create visual assets.
Input:
Production Prompt
Possible backend:
ComfyUI
Stable Diffusion
Other image models
Output:
Image Asset
Each image must store:
Character ID

Scene ID

Prompt Version

Model

Seed

10. Stage 9 - Animation
Purpose
Convert images into video.
Input:
Scene Images
Output:
Video Clip
Possible models:
Wan
Hunyuan
Other video models
11. Stage 10 - Export
Output:
Episode Video

Subtitle

Metadata

Project Archive

12. Pipeline Execution Rules
Rule 1
Never generate images before:
Character exists.
Scene exists.
Director plan exists.
Rule 2
Every generated asset must be traceable.
Example:
Image:
image001.png

belongs to:

Scene001

Character: lac_nam

Prompt version: v1

Rule 3
Pipeline must support rerun.
Example:
If prompt changes:
Do not redo:
EPUB parsing
Character extraction
Only rerun:
Prompt

↓

Generation
13. Pipeline Goal
The pipeline should behave like an AI film studio:
Novel
↓
Writer
↓
Story Analyst
↓
Character Designer
↓
Director
↓
Storyboard Artist
↓
Animator

---