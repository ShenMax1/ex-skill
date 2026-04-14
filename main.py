#!/usr/bin/env python3
"""前任 Skill 创建器 - 独立运行版

直接在终端运行，无需 Claude Code 环境。
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

# 将 tools 目录加入路径
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))

from skill_writer import init_skill, combine_skill
from distiller import main as run_distiller
from wechat_parser import main as run_wechat_parser

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    clear_screen()
    print("========================================")
    print("   前任.skill 创建器 (独立运行版)   ")
    print("========================================\n")

    # Step 1: 基础信息
    name = input("Q1: 先给ta起个代号吧 (如: 小明/初恋): ").strip()
    if not name:
        print("错误: 代号不能为空。")
        return

    # 简单的 slug 生成逻辑
    slug = name.lower().replace(' ', '_')
    base_dir = "./exes"
    
    info = input("\nQ2: 一句话介绍一下? (在一起多久/做什么的/城市): ").strip()
    personality = input("\nQ3: 最后一问: 用一句话描述ta的性格? (MBTI/印象): ").strip()

    print("\n--- 正在初始化目录 ---")
    init_skill(base_dir, slug)

    # 保存 meta.json
    meta = {
        "name": name,
        "slug": slug,
        "version": "1.0.0",
        "updated_at": datetime.now().isoformat(),
        "profile": {
            "summary": info,
            "personality_summary": personality
        }
    }
    
    skill_dir = os.path.join(base_dir, slug)
    with open(os.path.join(skill_dir, 'meta.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    # Step 2: 原材料
    print("\n--- 原材料导入 ---")
    print("由于是独立版，请手动将文件放入以下目录:")
    print(f"  聊天记录 (.txt/.json): {skill_dir}/memories/chats/")
    print(f"  手动备注 (notes.md):    {skill_dir}/memories/notes.md  <-- 推荐在这里写下ta的食物偏好、表情含义等")
    
    input("\n放好后按回车继续提炼 (或者直接回车基于基础信息提炼)...")

    # Step 2.5: 自动分析聊天记录 (如果存在)
    chat_dir = os.path.join(skill_dir, 'memories', 'chats')
    analyzed_output = os.path.join(skill_dir, 'memories', 'chats_analyzed.txt')
    
    chat_files = [f for f in os.listdir(chat_dir) if f.endswith(('.txt', '.json', '.csv'))]
    if chat_files:
        print(f"\n--- 正在分析聊天记录 ({len(chat_files)} 个文件) ---")
        for i, f in enumerate(chat_files):
            file_path = os.path.join(chat_dir, f)
            analyzed_output = os.path.join(skill_dir, 'memories', f'chats_analyzed_{i}.txt')
            print(f"分析中: {f} -> {os.path.basename(analyzed_output)}")
            # 构造模拟参数调用 wechat_parser
            # 注意: wechat_parser 可能会重置 sys.argv，我们在调用前后要妥善处理
            old_argv = sys.argv
            sys.argv = ['wechat_parser.py', '--file', file_path, '--target', name, '--output', analyzed_output]
            try:
                run_wechat_parser()
            except Exception as e:
                print(f"解析 {f} 失败: {e}")
            sys.argv = old_argv

    # Step 3: 调用提炼脚本
    print("\n--- 正在调用 DeepSeek 进行提炼 ---")
    
    # 构造模拟参数调用 distiller
    sys.argv = ['distiller.py', '--slug', slug, '--base-dir', base_dir]
    try:
        run_distiller()
        
        # Step 4: 合并生成最终文件
        print("\n--- 正在生成最终文件 ---")
        combine_skill(base_dir, slug)
        
        print(f"\n✅ 恭喜! {name} 的 Skill 已创建成功。")
        print(f"📁 路径: {os.path.abspath(skill_dir)}")
        print(f"📄 查看结果: {os.path.join(skill_dir, 'SKILL.md')}")
        
    except Exception as e:
        print(f"\n❌ 提炼过程中出现错误: {e}")

if __name__ == "__main__":
    main()
