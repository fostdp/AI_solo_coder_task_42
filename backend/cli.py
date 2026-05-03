#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, add_word, get_all_words

def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🏰 单词城堡 - CLI 工具 🏰                   ║
║                    Word Castle CLI Manager                      ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def cmd_init(args):
    print_banner()
    print("🔧 正在初始化数据库...")
    init_db()
    print("✅ 数据库初始化完成！")
    print("\n已添加默认单词库，可以开始游戏了！")
    print("使用 'wordcastle add' 可以添加新单词。")

def cmd_add(args):
    print_banner()
    print("📝 添加新单词模式\n")
    
    word = input("请输入单词: ").strip()
    while not word:
        print("❌ 单词不能为空！")
        word = input("请输入单词: ").strip()
    
    definition = input("请输入英文释义: ").strip()
    while not definition:
        print("❌ 释义不能为空！")
        definition = input("请输入英文释义: ").strip()
    
    print("\n选择难度:")
    print("  [1] easy    - 简单")
    print("  [2] medium  - 中等 (默认)")
    print("  [3] hard    - 困难")
    
    difficulty_map = {'1': 'easy', '2': 'medium', '3': 'hard', 'easy': 'easy', 'medium': 'medium', 'hard': 'hard'}
    difficulty_input = input("请选择 [1/2/3 或 easy/medium/hard]: ").strip().lower()
    
    difficulty = difficulty_map.get(difficulty_input, 'medium')
    
    print(f"\n📋 确认信息:")
    print(f"   单词: {word}")
    print(f"   释义: {definition}")
    print(f"   难度: {difficulty}")
    
    confirm = input("\n确认添加? [Y/n]: ").strip().lower()
    
    if confirm in ['', 'y', 'yes']:
        success = add_word(word, definition, difficulty)
        if success:
            print(f"\n✅ 成功添加单词: {word}")
        else:
            print(f"\n❌ 单词已存在: {word}")
    else:
        print("\n❌ 已取消添加。")

def cmd_list(args):
    print_banner()
    words = get_all_words()
    
    if not words:
        print("📭 词库为空！")
        print("使用 'wordcastle init' 初始化数据库，或 'wordcastle add' 添加单词。")
        return
    
    print(f"📚 当前词库共有 {len(words)} 个单词\n")
    print("-" * 80)
    print(f"{'ID':<5} {'单词':<15} {'难度':<8} {'释义'}")
    print("-" * 80)
    
    for w in words:
        definition_preview = w['definition'][:50] + ('...' if len(w['definition']) > 50 else '')
        print(f"{w['id']:<5} {w['word']:<15} {w['difficulty']:<8} {definition_preview}")
    
    print("-" * 80)

def show_help():
    help_text = """
用法: wordcastle <command> [options]

命令:
  init        初始化数据库并添加默认单词
  add         交互式添加新单词
  list        列出词库中的所有单词
  help        显示此帮助信息

示例:
  wordcastle init
  wordcastle add
  wordcastle list
"""
    print(help_text)

def main():
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    command = sys.argv[1].lower()
    args = sys.argv[2:]
    
    commands = {
        'init': cmd_init,
        'add': cmd_add,
        'list': cmd_list,
        'help': lambda x: show_help()
    }
    
    if command in commands:
        commands[command](args)
    else:
        print(f"❌ 未知命令: {command}")
        show_help()
        sys.exit(1)

if __name__ == '__main__':
    main()
