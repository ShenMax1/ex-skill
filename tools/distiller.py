#!/usr/bin/env python3
"""数据提炼器

从原始解析结果中提取关键信息，生成 memory.md 和 persona.md。
"""

import argparse
import os
import sys
import json
from pathlib import Path
from llm_client import LLMClient

def load_meta(skill_dir: str):
    meta_path = os.path.join(skill_dir, 'meta.json')
    if not os.path.exists(meta_path):
        return {}
    with open(meta_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_memories(skill_dir: str):
    mem_dir = os.path.join(skill_dir, 'memories')
    all_content = ""
    manual_notes = ""
    
    # 优先读取手动备注
    notes_path = os.path.join(mem_dir, 'notes.md')
    if os.path.exists(notes_path):
        with open(notes_path, 'r', encoding='utf-8') as f:
            manual_notes = f.read()
            
    for root, dirs, files in os.walk(mem_dir):
        for file in files:
            # 读取所有文本类文件 (md, txt, json)
            if file.endswith(('.md', '.txt', '.json')) and file != 'notes.md':
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        all_content += f"\n\n--- Source: {os.path.relpath(file_path, mem_dir)} ---\n"
                        all_content += f.read()
                except Exception as e:
                    print(f"警告：读取文件失败 {file_path}: {e}")
    return all_content, manual_notes

def read_prompt_template(template_path: str):
    if not os.path.exists(template_path):
        return ""
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()

def main():
    parser = argparse.ArgumentParser(description='数据提炼器')
    parser.add_argument('--slug', required=True, help='前任的 slug')
    parser.add_argument('--base-dir', default='./exes', help='基础目录')
    parser.add_argument('--model', help='指定模型')
    
    args = parser.parse_args()
    
    skill_dir = os.path.join(args.base_dir, args.slug)
    if not os.path.exists(skill_dir):
        print(f"错误：Skill 目录不存在 {skill_dir}", file=sys.stderr)
        sys.exit(1)
    
    # 1. 加载数据
    meta = load_meta(skill_dir)
    memories, manual_notes = load_memories(skill_dir)
    
    if not memories and not meta and not manual_notes:
        print("警告：未找到任何有效原材料或元数据。")
        sys.exit(0)
    
    client = LLMClient(model=args.model)
    if not client.api_key:
        print("错误：未设置 LLM_API_KEY 环境变量。", file=sys.stderr)
        sys.exit(1)

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 2. 生成 memory.md
    print(f"正在为 {args.slug} 提炼关系记忆 (memory.md)... ")
    memory_analyzer_prompt = read_prompt_template(os.path.join(project_root, 'prompts/memory_analyzer.md'))
    
    memory_prompt = f"""
以下是前任的元数据、手动备注和原始素材。请根据这些内容，按照指定的格式提炼出《关系记忆》(memory.md)。

# 元数据
- 代号: {meta.get('name')}
- 基本信息: {json.dumps(meta.get('profile', {}), ensure_ascii=False)}

# ⚠️ 重要：手动备注 (用户提供的真实核心记忆，优先级最高)
{manual_notes}

# 原始素材 (聊天记录/照片/社交媒体解析结果)
{memories}

---
请严格遵守分析维度的要求，输出 Markdown 格式的内容。手动备注中的事实必须被保留。
"""
    memory_md = client.chat(memory_prompt, system_prompt=memory_analyzer_prompt)
    with open(os.path.join(skill_dir, 'memory.md'), 'w', encoding='utf-8') as f:
        f.write(memory_md)
    
    # 3. 生成 persona.md
    print(f"正在为 {args.slug} 提炼性格画像 (persona.md)... ")
    persona_analyzer_prompt = read_prompt_template(os.path.join(project_root, 'prompts/persona_analyzer.md'))
    persona_builder_prompt = read_prompt_template(os.path.join(project_root, 'prompts/persona_builder.md'))
    
    persona_prompt = f"""
以下是前任的元数据、手动备注和原始素材。请根据 these 内容，提炼出《性格画像》(persona.md)。

# 元数据
- 代号: {meta.get('name')}
- 基本信息: {json.dumps(meta.get('profile', {}), ensure_ascii=False)}

# ⚠️ 重要：手动备注 (用户提供的真实性格观察，优先级最高)
{manual_notes}

# 原始素材 (聊天记录/照片/社交媒体解析结果)
{memories}

---
请结合 persona_builder 的 5 层结构要求，输出具体的行为规则。手动备注中提到的习惯和偏好必须被转化为具体的行为规则。
"""
    # 组合 persona 分析和构建的 prompt
    system_prompt = f"{persona_analyzer_prompt}\n\n{persona_builder_prompt}"
    persona_md = client.chat(persona_prompt, system_prompt=system_prompt)
    with open(os.path.join(skill_dir, 'persona.md'), 'w', encoding='utf-8') as f:
        f.write(persona_md)
    
    print(f"提炼完成！文件已保存至 {skill_dir}")

if __name__ == "__main__":
    main()
