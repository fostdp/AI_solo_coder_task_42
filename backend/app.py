from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import sys
import random

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), 'frontend')

from database import (
    init_db, migrate_db, get_random_words, get_words_by_length,
    check_word, add_word, get_all_words, get_word_first_letter,
    add_leaderboard_entry, get_leaderboard
)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

DIFFICULTY_LEVELS = [
    {'min_len': 3, 'max_len': 5, 'rooms': 3, 'name': 'Level 1 - 简单'},
    {'min_len': 5, 'max_len': 7, 'rooms': 3, 'name': 'Level 2 - 中等'},
    {'min_len': 6, 'max_len': 12, 'rooms': 4, 'name': 'Level 3 - 困难'},
]

ITEM_PROBABILITY = 0.2
ITEM_TYPES = ['heart', 'hint']

def generate_rooms_with_difficulty():
    rooms = []
    
    for level_idx, level in enumerate(DIFFICULTY_LEVELS):
        words = get_words_by_length(level['min_len'], level['max_len'], level['rooms'])
        
        for word in words:
            has_item = random.random() < ITEM_PROBABILITY
            item_type = random.choice(ITEM_TYPES) if has_item else None
            
            room = {
                'room_number': len(rooms) + 1,
                'word_id': word['id'],
                'word': word['word'],
                'definition': word['definition'],
                'difficulty': word['difficulty'],
                'word_length': word['word_length'],
                'level': level_idx + 1,
                'level_name': level['name'],
                'has_item': has_item,
                'item_type': item_type,
                'item_collected': False
            }
            rooms.append(room)
    
    return rooms

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/game/start', methods=['GET'])
def start_game():
    migrate_db()
    
    rooms = generate_rooms_with_difficulty()
    total_rooms = len(rooms)
    
    return jsonify({
        'success': True,
        'message': f'欢迎来到单词城堡！准备好挑战{total_rooms}个房间了吗？',
        'total_rooms': total_rooms,
        'initial_lives': 3,
        'initial_hints': 1,
        'difficulty_levels': DIFFICULTY_LEVELS,
        'rooms': rooms
    })

@app.route('/api/game/check', methods=['POST'])
def check_answer():
    data = request.get_json()
    word_id = data.get('word_id')
    answer = data.get('answer')
    room_number = data.get('room_number')
    
    if not word_id or answer is None:
        return jsonify({
            'success': False,
            'message': '缺少必要参数'
        }), 400
    
    is_correct = check_word(word_id, answer)
    
    if is_correct:
        level_up = False
        new_level = None
        
        for level_idx, level in enumerate(DIFFICULTY_LEVELS):
            cumulative = sum(l['rooms'] for l in DIFFICULTY_LEVELS[:level_idx + 1])
            if room_number == cumulative and level_idx < len(DIFFICULTY_LEVELS) - 1:
                level_up = True
                new_level = level_idx + 2
        
        return jsonify({
            'success': True,
            'correct': True,
            'message': '正确！继续前进...',
            'level_up': level_up,
            'new_level': new_level
        })
    else:
        return jsonify({
            'success': True,
            'correct': False,
            'message': '错误！再试一次...',
            'life_lost': True
        })

@app.route('/api/game/hint', methods=['POST'])
def get_hint():
    data = request.get_json()
    word_id = data.get('word_id')
    
    if not word_id:
        return jsonify({
            'success': False,
            'message': '缺少必要参数'
        }), 400
    
    first_letter = get_word_first_letter(word_id)
    
    if first_letter:
        return jsonify({
            'success': True,
            'first_letter': first_letter,
            'message': f'提示：单词以 "{first_letter}" 开头'
        })
    else:
        return jsonify({
            'success': False,
            'message': '找不到该单词'
        }), 404

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard_api():
    limit = request.args.get('limit', 10, type=int)
    entries = get_leaderboard(limit)
    
    return jsonify({
        'success': True,
        'count': len(entries),
        'entries': entries
    })

@app.route('/api/leaderboard', methods=['POST'])
def add_leaderboard_api():
    data = request.get_json()
    player_name = data.get('player_name', '匿名玩家')
    duration_seconds = data.get('duration_seconds', 0)
    hints_used = data.get('hints_used', 0)
    
    success = add_leaderboard_entry(player_name, duration_seconds, hints_used)
    
    if success:
        return jsonify({
            'success': True,
            'message': f'{player_name} 的成绩已保存到排行榜！'
        })
    else:
        return jsonify({
            'success': False,
            'message': '保存失败'
        }), 500

@app.route('/api/words', methods=['GET'])
def list_words():
    words = get_all_words()
    return jsonify({
        'success': True,
        'count': len(words),
        'words': words
    })

@app.route('/api/words', methods=['POST'])
def create_word():
    data = request.get_json()
    word = data.get('word')
    definition = data.get('definition')
    difficulty = data.get('difficulty', 'medium')
    
    if not word or not definition:
        return jsonify({
            'success': False,
            'message': '单词和释义为必填项'
        }), 400
    
    success = add_word(word, definition, difficulty)
    
    if success:
        return jsonify({
            'success': True,
            'message': f'单词 {word} 添加成功！'
        }), 201
    else:
        return jsonify({
            'success': False,
            'message': f'单词 {word} 已存在！'
        }), 409

if __name__ == '__main__':
    db_path = os.path.join(os.path.dirname(__file__), 'wordcastle.db')
    if not os.path.exists(db_path):
        print('初始化数据库...')
        init_db()
    else:
        print('迁移数据库...')
        migrate_db()
    
    print('启动单词城堡游戏服务器...')
    app.run(debug=True, host='localhost', port=5000)
