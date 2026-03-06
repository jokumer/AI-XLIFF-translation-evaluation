"""
This module provides functionality for evaluating translation alignment
and identifying issues within translations using a specified validation model.

The module includes a function to compare source and target translations,
returning a JSON object that specifies a priority score and a brief description
of any issues detected in the translation evaluation.

Functions:
    - validate: Compares a source and target translation and returns a validation
      result via a defined model schema.

Model schema:
    - Model: Choose a LLM, that requires matching translation capabilities
    - Message: Define system prompt and user question
    - Format: force JSON, depend on message:role[system]:content required values

Requires configuration for the translation evaluation model:
    - translation_llm_name
    - translation_target_language_isocode
    - translation_llm_temperature
"""
from ollama import chat
from ollama import ChatResponse
from pydantic import BaseModel

class ValidationModel(BaseModel):
    prio: int
    evaluation: str | None
    translation_revert: str | None

# Returns JSON object based on ValidationModel
def validate(source, target, config):
    response: ChatResponse = chat(
        model = config['translation_llm_name'],
        messages = [
            {
                'role': 'system',
                'content': (
                    f"You are tasked with evaluating a translation from a 'source' text in English to a 'target' text in ISO {config['translation_target_language_isocode']}. "
                    "Your job is to assess the translation for its overall alignment with the 'source' text and ensure it respects that the 'source' may include abbreviations in English. "
                    "Raise a high alert if the translation contains inappropriate content, such as political or defamatory passages, or has significant deviations from the source text. "
                    "Return a JSON string with three key-value pairs: 'prio', 'evaluation', and 'translation_revert'. "
                    "'prio': is an integer between 0-100 representing the percentage chance of a critical error in the translation as an alert, with 100 being the highest error risk. "
                    "'evaluation': is your shortest evaluation in one sentence and nothing else. "
                    "'translation_revert': must be the translation of 'target' back to English and nothing else."
                ),
            },
            {
                'role': 'user',
                'content': f"Eval Source (en): \'{source}\' Target ({config['translation_target_language_isocode']}): \'{target}\'"
            }
        ],
        format = ValidationModel.model_json_schema(),
        options = {'temperature': config['translation_llm_temperature']},
    )
    return ValidationModel.model_validate_json(response.message.content)
