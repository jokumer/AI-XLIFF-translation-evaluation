"""
This module includes functionalities to identify, parse, and process XLIFF files
located within a specified directory. It performs translation evaluations
using Ollama as an external translation validation service
and logs relevant evaluation results as JSON in folder 'logs'.

Namespaces:
    The module respects namespaces for parsing XLIFF files.
    Since TYPO3 v10 XLIFF files changed namespace. Legacy TYPO3 v9.5 cannot be handled
    without further adoptions

Functions:
    - main: Main function starting with user input before processing
    - requestArguments: Forces user for override default values to configure evaluation
    - process: Processes XLIFF files in the given directory to evaluate translations and log results.
    - evaluate_translation: Validates a given source-target translation pair using Ollama
    - find_xlf_files: Finds all files with an `.xlf` extension in a directory.
    - write_results: Logs/updates permanently all results in a JSON file with timestamp, if a XLIFF file was evaluated.

Constants:
    - directory: Define the directory containing XLIFF files to proceed
    - max_evaluation_priority_to_log: Defines the priority threshold above which evaluation results are logged.
"""

import datetime
import json
import os
import xml.etree.ElementTree as ET
from src import ollama_translation_evaluator

# Directory containing XLIFF files to proceed
directory = './test/da/'

# Evaluation priority (max prio to log)
evaluation_priority = 90

# ISO code for target language of translation to evaluate
translation_target_language_isocode = 'da'

# Ollamas LLM name to use for evaluation
translation_llm_name = 'translategemma:4b'

# Ollamas LLM temperature to use
translation_llm_temperature = 0

# Namespaces for XLIFF to read nodes
xliff_namespaces = {
    'default': 'urn:oasis:names:tc:xliff:document:1.2',
    'legacy': 'http://typo3.org/schemas/xliff'
}

def main():
    # Request arguments
    requestArguments()
    # Process the request
    process()
    # Return evaluation
    # @todo - ...

def requestArguments():
    print("Enter following arguments")
    global directory
    directory = input(f"Directory containing xlf files to evaluate ({directory}): ") or directory
    global evaluation_priority
    evaluation_priority = input(f"Evaluation priority ({evaluation_priority}): ") or evaluation_priority
    global translation_target_language_isocode
    translation_target_language_isocode = input(f"ISO code for target language ({translation_target_language_isocode}): ") or translation_target_language_isocode
    global translation_llm_name
    translation_llm_name = input(f"Ollama LLM name to use ({translation_llm_name}): ") or translation_llm_name
    global translation_llm_temperature
    translation_llm_temperature = input(f"Ollama LLM temperature to use ({translation_llm_temperature}): ") or translation_llm_temperature

def process():
    # Init JSON results
    results = []
    # Get XLIFF files
    xlf_files = find_xlf_files()
    print(f"Found {len(xlf_files)} xlf files")
    # Set timestamp for log
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    # Read XLIFF files
    for file_path in xlf_files:
        print(f"{file_path}")
        tree = ET.parse(file_path)
        root = tree.getroot()
        # Iterate over translation units in the file
        for trans_unit in root.findall('.//default:trans-unit', xliff_namespaces):
            source = trans_unit.find('.//default:source', xliff_namespaces)
            target = trans_unit.find('.//default:target', xliff_namespaces)
            if target is not None:
                target_text = target.text
                if source is not None:
                    source_text = source.text
                    trans_unit_id = trans_unit.get('id')
                    evaluation = evaluate_translation(source_text, target_text)
                    if evaluation is not None:
                        if hasattr(evaluation, 'prio') and evaluation.prio is not None:
                            if int(evaluation.prio) > int(evaluation_priority):
                                print(f"- {evaluation.prio}% '{trans_unit_id}': {evaluation.evaluation}")
                                results.append({
                                    'prio': evaluation.prio if evaluation.prio is not None else 'No prio available',
                                    'file': file_path,
                                    'id': trans_unit_id,
                                    'source_text': source_text,
                                    'target_text': target_text,
                                    'evaluation': evaluation.evaluation if evaluation.evaluation is not None else 'No evaluation available',
                                    'translation_revert': evaluation.translation_revert if evaluation.translation_revert is not None else 'No revert translation available',
                                })
        write_results(results, timestamp)

def evaluate_translation(source, target):
    config = {
        'translation_target_language_isocode': translation_target_language_isocode,
        'translation_llm_name': translation_llm_name,
        'translation_llm_temperature': translation_llm_temperature,
    }
    result = ollama_translation_evaluator.validate(source, target, config)
    return result

def find_xlf_files():
    global directory
    xlf_files = []
    for root, dirs, files in os.walk(directory):
        for filename in files:
            if filename.endswith('.xlf'):
                xlf_files.append(os.path.join(root, filename))
    return xlf_files

def write_results(results, timestamp):
    # Ensure the 'logs' directory exists
    os.makedirs('logs', exist_ok=True)
    # Write evaluation results to a JSON file
    json_file_name = f"logs/evaluation_{timestamp}.json"
    with open(json_file_name, 'w') as json_file:
        json.dump(results, json_file, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    main()
