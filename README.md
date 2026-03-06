# AI - XLIFF translation evaluation

Utility module for processing XLIFF files (currently [TYPO3 CMS](https://typo3.org/)) to evaluate translations using AI

## Requirements

Python v3

Python Packages
- [ollama-python](https://github.com/ollama/ollama-python) to communicate with local [ollama models](https://ollama.com/search)
- [Pydantic Validation - BaseModel](https://docs.pydantic.dev/latest/api/base_model/) to force LLM output as JSON

Ollama
- Running [Ollama](https://ollama.com/)
- Model for translation. (fx [translategemma](https://ollama.com/library/translategemma))

## How to use

Having an Ollama model with translation capatilities and a directory with XLIFF files.

### Run evaluation
```shell
main.py
```

Enter following requested arguments (_leave empty to test_)

> Directory containing xlf files to evaluate

_File path of folder containing XLIFF files to proceed_

> Evaluation priority

_Max priority of critical translations to log (default `90`)_

> ISO code for target language

_Two letter as ISO code of the target language to evaluate (default `da`)_

> Ollama LLM name to use

_Ollamas LLM model name tu run. (default `translategemma:4b`)_

> Ollama LLM temperature to use

_Adjust the randomness and creativity of LLm (default `0`)_

### Use evaluation

An evaluation is written to `logs` as JSON for matching priority.

Example JSON output

        "prio": 95,
        "file": "./test/da/failures/simple_content_failures.xlf",
        "id": "test.wrong.translation.example.editcontent",
        "source_text": "Edit content",
        "target_text": "Kør fra A til B",
        "evaluation": "The translation is nonsensical and completely misses the meaning of the source text.",
        "translation_revert": "Run from A to B"

Use your own way for further evaluation of automated output from AI response!