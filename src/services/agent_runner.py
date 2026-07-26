"""Validated JSON execution shared by specialized agents."""

from __future__ import annotations

import json
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ValidationError

from core.exceptions import AgentError
from models.agent import AgentContext
from services.agent_session import AgentSession
from services.prompt_loader import PromptLoader


ModelT = TypeVar("ModelT", bound=BaseModel)


class AgentExecutionError(AgentError):
    """Raised when an agent cannot produce validated output."""


class JsonAgentRunner(Generic[ModelT]):
    """Call a provider, validate JSON, and repair invalid responses."""

    def __init__(self, provider: Any, prompt_name: str, output_model: type[ModelT], prompt_store: Any | None = None, max_attempts: int = 2, session: AgentSession | None = None, rule_fallback: Any | None = None) -> None:
        self.provider = provider
        self.prompt_name = prompt_name
        self.output_model = output_model
        self.prompt_store = prompt_store or PromptLoader()
        self.max_attempts = max(1, max_attempts)
        self.session = session
        self.rule_fallback = rule_fallback

    def run(self, context: AgentContext) -> ModelT:
        last_error: Exception | None = None
        try:
            instruction = self.prompt_store.load(self.prompt_name)
            request = f"{instruction}\n\nCONTEXT:\n{context.model_dump_json()}\n\nReturn JSON only."
            for attempt in range(self.max_attempts):
                try:
                    request_for_provider = self.session.prepare(self.provider, request) if self.session else request
                    response = self.provider.complete(request_for_provider)
                    if self.session:
                        self.session.remember(request_for_provider, response)
                    if getattr(self.provider, "use_fallback", False) and self.rule_fallback is not None:
                        return self.rule_fallback(context)
                    payload = json.loads(response)
                    return self.output_model.model_validate(payload)
                except (json.JSONDecodeError, ValidationError, TypeError, ValueError) as error:
                    last_error = error
                    request = (
                        f"{instruction}\n\nCONTEXT:\n{context.model_dump_json()}\n\n"
                        f"Your previous response was invalid: {error}. Repair it and return JSON only."
                    )
                except Exception as error:
                    raise AgentExecutionError("Provider execution failed") from error
            raise AgentExecutionError(f"Agent output failed validation after {self.max_attempts} attempts") from last_error
        except AgentExecutionError:
            raise
        except Exception as error:
            raise AgentExecutionError(f"Unable to load prompt '{self.prompt_name}'") from error
