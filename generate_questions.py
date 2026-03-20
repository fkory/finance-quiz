# -*- coding: utf-8 -*-
"""
valuation_models_guide.md から問題テンプレートを自動生成するスクリプト。
既存の問題バンクに追加する形で使用する。

Usage:
    python generate_questions.py
    python generate_questions.py --output questions/module4_valuation_models.json
"""

import sys
import re
import json
import os
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

GUIDE_PATH = Path(__file__).parent.parent / 'docs' / 'valuation_models_guide.md'
DEFAULT_OUTPUT = Path(__file__).parent / 'questions' / 'generated_questions.json'


def parse_models(text):
    """Parse valuation_models_guide.md to extract model information."""
    models = []
    # Split by model headers (### #N ...)
    model_sections = re.split(r'### #(\d+)\s+', text)

    for i in range(1, len(model_sections), 2):
        num = int(model_sections[i])
        content = model_sections[i + 1] if i + 1 < len(model_sections) else ''

        # Extract title (first line)
        lines = content.strip().split('\n')
        title = lines[0].strip() if lines else ''

        # Extract formula
        formula_match = re.search(r'```\n(.+?)\n```', content, re.DOTALL)
        formula = formula_match.group(1).strip() if formula_match else ''

        # Extract key variables from tables
        variables = {}
        table_matches = re.findall(r'\|\s*(\w+)\s*\|\s*(.+?)\s*\|', content)
        for var_name, var_desc in table_matches:
            if var_name not in ('変数', '---', '意味'):
                variables[var_name] = var_desc.strip()

        models.append({
            'num': num,
            'title': title,
            'formula': formula,
            'variables': variables,
            'content': content[:500]
        })

    return models


def generate_mc_question(model, qnum):
    """Generate a multiple choice question about a model."""
    return {
        'id': f'm4_model{model["num"]}_mc_{qnum:02d}',
        'module': 4,
        'type': 'multiple_choice',
        'difficulty': 2,
        'question': f'「{model["title"]}」の特徴として正しいものはどれですか？',
        'options': [
            '// TODO: Fill in correct answer',
            '// TODO: Fill in distractor 1',
            '// TODO: Fill in distractor 2',
            '// TODO: Fill in distractor 3'
        ],
        'answer': 0,
        'hint': f'計算式: {model["formula"][:50]}' if model['formula'] else None,
        'explanation': f'// TODO: {model["title"]}の解説を記入',
        'tags': [model['title'].split('（')[0] if '（' in model['title'] else model['title']]
    }


def generate_formula_question(model, qnum):
    """Generate a fill-in-the-blank formula question."""
    if not model['formula']:
        return None

    # Try to create a blank from the formula
    formula = model['formula'].split('\n')[0]
    # Find a key term to blank out
    parts = re.split(r'[=+×/\s]+', formula)
    parts = [p for p in parts if len(p) > 1 and p not in ('理論株価',)]

    if len(parts) < 2:
        return None

    blank_term = parts[-1]
    blanked_formula = formula.replace(blank_term, '___', 1)

    return {
        'id': f'm4_model{model["num"]}_fb_{qnum:02d}',
        'module': 4,
        'type': 'fill_blank',
        'difficulty': 2,
        'question': f'「{model["title"]}」の計算式を完成させてください。',
        'formula': blanked_formula,
        'answer': blank_term,
        'explanation': f'完全な式: {formula}',
        'tags': [model['title'].split('（')[0] if '（' in model['title'] else model['title']]
    }


def generate_tf_question(model, qnum):
    """Generate a true/false question about a model."""
    return {
        'id': f'm4_model{model["num"]}_tf_{qnum:02d}',
        'module': 4,
        'type': 'true_false',
        'difficulty': 2,
        'question': f'// TODO: {model["title"]}に関する○×問題を作成',
        'answer': True,
        'explanation': f'// TODO: 解説を記入',
        'tags': [model['title'].split('（')[0] if '（' in model['title'] else model['title']]
    }


def generate_questions_from_guide(guide_path=None):
    """Main function to generate question templates from the guide."""
    path = guide_path or GUIDE_PATH
    if not path.exists():
        print(f'Error: Guide file not found at {path}')
        return []

    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    models = parse_models(text)
    print(f'Found {len(models)} models in guide')

    questions = []
    qnum = 1

    for model in models:
        # Multiple choice
        mc = generate_mc_question(model, qnum)
        questions.append(mc)
        qnum += 1

        # Fill blank (if formula exists)
        fb = generate_formula_question(model, qnum)
        if fb:
            questions.append(fb)
            qnum += 1

        # True/false
        tf = generate_tf_question(model, qnum)
        questions.append(tf)
        qnum += 1

    return questions


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Generate quiz questions from valuation guide')
    parser.add_argument('--output', '-o', type=str, default=str(DEFAULT_OUTPUT),
                        help='Output JSON file path')
    parser.add_argument('--guide', '-g', type=str, default=str(GUIDE_PATH),
                        help='Path to valuation_models_guide.md')
    args = parser.parse_args()

    questions = generate_questions_from_guide(Path(args.guide))

    if not questions:
        print('No questions generated')
        return

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data = {'questions': questions}
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f'Generated {len(questions)} question templates -> {output_path}')
    print('NOTE: Questions marked with "// TODO" need manual review and editing.')

    # Count by type
    types = {}
    for q in questions:
        types[q['type']] = types.get(q['type'], 0) + 1
    for t, c in types.items():
        print(f'  {t}: {c}')


if __name__ == '__main__':
    main()
