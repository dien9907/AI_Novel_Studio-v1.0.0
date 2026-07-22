"""Important-event extraction component."""

try:
    from ...models.story_analysis import ImportantEvent
except ImportError:
    from models.story_analysis import ImportantEvent


class EventExtractor:
    """Select the chapter's first narrative paragraphs as important events."""

    def extract(self, paragraphs: list[str]) -> list[ImportantEvent]:
        """Extract important events from ordered chapter paragraphs."""

        events = paragraphs[:3]
        return [
            ImportantEvent(title=f"Event {index}", description=paragraph)
            for index, paragraph in enumerate(events, start=1)
        ] or [
            ImportantEvent(
                title="No major event identified",
                description="The chapter contains no readable narrative paragraphs.",
            )
        ]
