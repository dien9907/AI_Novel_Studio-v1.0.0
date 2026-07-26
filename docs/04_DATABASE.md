# ARCHIVED — AI Novel Studio - DATABASE.md


# 1. Database Philosophy


The database is the memory system of AI Novel Studio.


All AI modules must use structured data instead of temporary text.


Main entities:


- Project
- Chapter
- Character
- Location
- Item
- Event
- Scene
- DirectorPlan
- Asset
- GenerationJob



---

# 2. Project Schema


## Project


Purpose:

Store information about one novel adaptation project.



Example:


```json
{
  "project_id": "con_duong_ba_chu",

  "name": "Con Đường Bá Chủ",

  "source": {
    "type": "epub",
    "path": "novel.epub"
  },

  "style": {
    "visual_style": "xianxia anime",
    "checkpoint": "Illustrious XL"
  },

  "created_at": ""
}

3. Chapter Schema
Chapter
Stores extracted chapter information.
{
  "chapter_id": "001",

  "title": "Hai số phận",

  "order": 1,

  "content_path": "",

  "analysis_status": "completed"
}
4. Character Schema ⭐
Character is the most important entity.
A character must maintain identity across the whole story.
{
  "character_id": "lac_nam",


  "name": "Lạc Nam",


  "aliases": [],


  "role": "protagonist",


  "identity": {


    "gender": "male",


    "origin": "",


    "birth": ""

  },


  "appearance": {


    "age": 16,


    "height": "",


    "body": "",


    "hair": "",


    "eyes": "",


    "face": "",


    "skin": ""

  },


  "personality": {


    "traits": [],


    "behavior": []

  },


  "history": [],


  "relationships": [],


  "states": [],


  "visual_assets": [],


  "lora": {}

}
5. Character State Schema
Characters change over time.
Do not overwrite old information.
Example:
{
  "chapter_range": {


    "from": 1,


    "to": 50

  },


  "appearance": {


    "clothes": "blue robe"


  },


  "condition": {


    "blind": true,


    "cultivation": "none"

  }

}
Later:
{
 "chapter_range": {


 "from": 300,


 "to": 500

 },


 "condition": {


 "cultivation":"high"


 }

}
6. Location Schema
Stores world locations.
{
 "location_id":"bing_tian",

 "name":"Băng Thiên Đại Lục",


 "type":"continent",


 "description":"",


 "visual_style":"",


 "references":[]

}
7. Item Schema
Stores important objects.
{
 "item_id":"ba_chu_he_thong",


 "name":"Bá Chủ Hệ Thống",


 "type":"system",


 "description":"",


 "importance":"high"

}
8. Event Schema
Stores important story events.
{
 "event_id":"event_001",


 "chapter":1,


 "title":"Lạc Nam xuyên không",


 "characters":[
 "lac_nam"
 ],


 "impact":"major"

}
9. Scene Schema
A scene is a cinematic unit.
{
 "scene_id":"chapter001_scene001",


 "chapter":1,


 "title":"Lạc Nam tỉnh dậy",


 "purpose":"opening_hook",


 "characters":[
 "lac_nam"
 ],


 "location":"unknown_room",


 "action":"",


 "emotion":"pain",


 "importance":"high"

}
10. Director Plan Schema
Stores filmmaking decisions.
{
 "scene_id":"scene001",


 "camera":{


 "shot":"close_up",


 "movement":"slow_push"

 },


 "lighting":{


 "style":"dark_cinematic"

 },


 "audio":{


 "music":"low_tension"

 },


 "transition":"fade"

}
11. Asset Schema
Stores generated resources.
{
 "asset_id":"lac_nam_front_v1",


 "type":"character_reference",


 "owner":"lac_nam",


 "file":"",


 "version":1

}
12. Generation Job Schema
Tracks AI generation tasks.
{
 "job_id":"render_001",


 "type":"image",


 "input_scene":"scene001",


 "model":"Illustrious XL",


 "status":"pending"

}
13. Database Rules
Rule 1
Never delete historical character states.
Rule 2
Every visual output must reference:
Character ID
Scene ID
Location ID
Rule 3
No free-form character description inside scenes.
Wrong:
A handsome black-haired man
Correct:
character_id: lac_nam
The prompt engine will generate description.
14. Version Control
All important entities support versioning.
Example:
Lạc Nam

v1
Chapter 1

v2
Chapter 100

v3
Final Form

15. Database Goal
The database should become the memory of the entire novel adaptation.
After processing thousands of chapters, the system should know:
Who each character is.
How they changed.
Where events happened.
Which scenes matter.
How to visualize them.

---
