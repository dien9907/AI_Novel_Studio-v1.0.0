# ARCHIVED — AI Novel Studio - CODING_RULES.md


# 1. General Principles


Code must prioritize:

1. Readability
2. Maintainability
3. Testability
4. Extensibility


Do not optimize performance before correctness.



---

# 2. Programming Language


Primary language:


Python 3.12



Required:

- Type hints
- Pydantic models
- Pytest


---

# 3. Project Structure


Use clean separation:


src/
├── core/
│
├── models/
│
├── services/
│
├── repositories/
│
├── pipelines/
│
├── integrations/
│
└── utils/



Responsibilities:


## models/

Data structures only.


Example:

Character
Scene
Chapter



## services/

Business logic.


Example:

CharacterService
SceneService



## repositories/

Data storage.


Example:

CharacterRepository



## integrations/

External systems.


Example:

ComfyUIClient
LLMClient



## pipelines/

Workflow execution.


Example:

NovelPipeline



---

# 4. Naming Convention


## Files


Use:


snake_case.py


Example:

character_manager.py



## Classes


Use:


PascalCase


Example:

CharacterManager



## Functions


Use:


snake_case


Example:


extract_character()



## Constants


Use:


UPPER_CASE


Example:


DEFAULT_TIMEOUT



---

# 5. Type Safety


Every public function must have type hints.



Good:


```python
def load_character(
    character_id: str
) -> Character:
    pass
Bad:
def load_character(id):
    pass
6. Data Validation
All important data must use Pydantic.
Example:
class Character(BaseModel):

    id: str

    name: str

    appearance: dict
Do not pass raw dictionaries between modules.
7. Error Handling
Rules:
Never:
except:
    pass
Always:
try:

    process()

except SpecificError as e:

    logger.error(e)

    raise
8. Logging
Use logging instead of print.
Example:
logger.info(
    "Character extracted"
)
Required:
INFO
WARNING
ERROR
9. Testing Rules
Every module requires tests.
Structure:
tests/

├── test_parser.py

├── test_character.py

├── test_scene.py
Test:
Normal cases
Empty input
Invalid input
Error cases
10. Documentation
Every public class/function requires:
Description
Parameters
Return value
Exceptions
Example:
def parse_epub(path:str)->Chapter:

    """
    Extract chapters from EPUB.

    Args:
        path:
            EPUB file path.

    Returns:
        Parsed chapter data.

    """
11. AI Integration Rules
LLM calls must be isolated.
Never:
business logic
      |
      |
OpenAI API
Correct:
Service

↓

LLM Interface

↓

Provider
12. External Model Rules
Image/video models must be accessed through interfaces.
Example:
class ImageGenerator:

    def generate(
        self,
        prompt:str
    ):
        pass
Implementation:
ComfyUIImageGenerator
13. Database Rules
Never store important information only in memory.
All important entities must be persistent.
Character:
Must preserve:
History
Version
State changes
14. Git Rules
Commit format:
type: description
Examples:
feat: add epub parser

fix: handle empty chapter

test: add character tests
15. Development Rules
Before implementing a feature:
Read documentation.
Understand architecture.
Create plan.
Implement.
Test.
Document.
Do not code first.
16. Forbidden Practices
Do not:
Create unnecessary modules.
Add dependencies without reason.
Rewrite architecture without approval.
Mix AI logic with database logic.
Skip tests.
17. Definition of Good Code
Good code is:
Easy to understand.
Easy to test.
Easy to replace.
Easy to extend.
The goal is not the shortest code.
The goal is a reliable AI production pipeline.

---
