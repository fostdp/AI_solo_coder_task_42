const API_BASE = 'http://localhost:5000/api';

const terminalBody = document.getElementById('terminal-body');
const outputDiv = document.getElementById('output');
const inputLine = document.getElementById('input-line');
const commandInput = document.getElementById('command-input');
const promptSpan = document.getElementById('prompt');

let gameState = {
    started: false,
    gameOver: false,
    currentRoom: 0,
    totalRooms: 10,
    rooms: [],
    correctCount: 0,
    lives: 3,
    maxLives: 3,
    hints: 1,
    hintsUsed: 0,
    startTime: null,
    currentLevel: 1,
    waitingForName: false,
    showingLeaderboard: false
};

const BANNER = `
 ╔══════════════════════════════════════════════════════════════════════╗
 ║                                                                          ║
 ║    ██╗    ██╗ ██████╗ ██████╗ ██████╗      ██████╗ █████╗ ███████╗ ████████╗██╗     ███████╗
 ║    ██║    ██║██╔═══██╗██╔══██╗██╔══██╗    ██╔════╝██╔══██╗██╔════╝ ╚══██╔══╝██║     ██╔════╝
 ║    ██║ █╗ ██║██║   ██║██████╔╝██║  ██║    ██║     ███████║███████╗    ██║   ██║     █████╗  
 ║    ██║███╗██║██║   ██║██╔══██╗██║  ██║    ██║     ██╔══██║╚════██║    ██║   ██║     ██╔══╝  
 ║    ╚███╔███╔╝╚██████╔╝██║  ██║██████╔╝    ╚██████╗██║  ██║███████║    ██║   ███████╗███████╗
 ║     ╚══╝╚══╝  ╚═════╝ ╚═╝  ╚═╝╚═════╝      ╚═════╝╚═╝  ╚═╝╚══════╝    ╚═╝   ╚══════╝╚══════╝
 ║                                                                          ║
 ║                         英 语 单 词 冒 险 游 戏                          ║
 ║                            English Word Adventure                        ║
 ╚══════════════════════════════════════════════════════════════════════╝
`;

function print(text, className = '') {
    const div = document.createElement('div');
    if (className) {
        div.className = className;
    }
    div.textContent = text;
    outputDiv.appendChild(div);
    scrollToBottom();
}

function printHTML(html) {
    const div = document.createElement('div');
    div.innerHTML = html;
    outputDiv.appendChild(div);
    scrollToBottom();
}

function scrollToBottom() {
    terminalBody.scrollTop = terminalBody.scrollHeight;
}

async function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function showInput(promptText = '>') {
    promptSpan.textContent = promptText;
    inputLine.style.display = 'flex';
    commandInput.value = '';
    commandInput.focus();
    scrollToBottom();
}

function hideInput() {
    inputLine.style.display = 'none';
}

function getLivesDisplay() {
    let display = '';
    for (let i = 0; i < gameState.maxLives; i++) {
        if (i < gameState.lives) {
            display += '❤️';
        } else {
            display += '🖤';
        }
    }
    return display;
}

function getStatusBar() {
    return `[生命: ${getLivesDisplay()}] [提示: ${gameState.hints}💡] [房间: ${gameState.currentRoom + 1}/${gameState.totalRooms}] [难度: Lv.${gameState.currentLevel}]`;
}

function getDifficultyLabel(difficulty) {
    const labels = {
        'easy': '简单',
        'medium': '中等',
        'hard': '困难'
    };
    return labels[difficulty] || difficulty;
}

function getDifficultyColor(difficulty) {
    const colors = {
        'easy': '#55ff55',
        'medium': '#ffff55',
        'hard': '#ff5555'
    };
    return colors[difficulty] || '#00ff00';
}

function getItemName(itemType) {
    const names = {
        'heart': '❤️ 生命药水',
        'hint': '💡 提示卷轴'
    };
    return names[itemType] || itemType;
}

async function showWelcome() {
    printHTML(`<pre class="ascii-art">${BANNER}</pre>`);
    await sleep(500);
    print('');
    print('╔══════════════════════════════════════════════════════════════════════╗');
    print('║                         欢迎来到单词城堡！                               ║');
    print('║                                                                          ║');
    print('║  你被囚禁在一座神秘的地牢中，需要通过10个房间才能逃出。                 ║');
    print('║  每个房间都有一个英语单词的释义，输入正确的单词才能打开通往下一个房间。 ║');
    print('║                                                                          ║');
    print('║  🎮 游戏规则：                                                           ║');
    print('║  • 初始 3 点生命 ❤️❤️❤️，答错扣 1 点                                     ║');
    print('║  • 初始 1 个提示 💡，可显示单词首字母                                    ║');
    print('║  • 某些房间可能有道具：❤️ 生命药水 或 💡 提示卷轴                       ║');
    print('║  • 每通过 3 个房间，难度升级（单词变长）                                 ║');
    print('║  • 输入 "hint" 或 "/h" 使用提示道具                                      ║');
    print('║  • 生命值为 0 时游戏结束                                                 ║');
    print('║                                                                          ║');
    print('║  准备好了吗？按 [Enter] 开始你的冒险之旅...                             ║');
    print('╚══════════════════════════════════════════════════════════════════════╝');
    print('');
    
    showInput('');
}

async function startGame() {
    hideInput();
    print('');
    print('🔄 正在连接城堡服务器...', 'text-info');
    
    try {
        const response = await fetch(`${API_BASE}/game/start`);
        const data = await response.json();
        
        if (data.success) {
            gameState = {
                started: true,
                gameOver: false,
                currentRoom: 0,
                totalRooms: data.total_rooms,
                rooms: data.rooms,
                correctCount: 0,
                lives: data.initial_lives,
                maxLives: data.initial_lives,
                hints: data.initial_hints,
                hintsUsed: 0,
                startTime: Date.now(),
                currentLevel: 1,
                waitingForName: false,
                showingLeaderboard: false
            };
            
            print(`✅ 连接成功！${data.message}`, 'text-success');
            await sleep(1000);
            print('');
            print('╔══════════════════════════════════════════════════════════════════════╗');
            print('║                           ▶ 游戏开始 ◀                                   ║');
            print('╚══════════════════════════════════════════════════════════════════════╝');
            print('');
            print(`📊 ${getStatusBar()}`);
            print('');
            
            await enterRoom();
        } else {
            print(`❌ 错误: ${data.message}`, 'text-error');
            showRetry();
        }
    } catch (error) {
        print(`❌ 连接失败: ${error.message}`, 'text-error');
        print('   请确保后端服务器正在运行 (python app.py)', 'text-dim');
        showRetry();
    }
}

async function enterRoom() {
    if (gameState.currentRoom >= gameState.totalRooms || 
        gameState.currentRoom >= gameState.rooms.length) {
        await showVictory();
        return;
    }
    
    const room = gameState.rooms[gameState.currentRoom];
    if (!room) {
        await showVictory();
        return;
    }
    
    const progress = gameState.currentRoom + 1;
    
    print('');
    print(`╔══════════════════════════════════════════════════════════════════════╗`);
    print(`║                        🏰 第 ${progress} / ${gameState.totalRooms} 个房间                                ║`);
    print(`╚══════════════════════════════════════════════════════════════════════╝`);
    print('');
    print(`📍 你推开了厚重的石门，进入了第 ${progress} 个房间...`);
    await sleep(500);
    
    if (room.has_item && !room.item_collected) {
        print('');
        print(`✨ 你发现了一个物品：${getItemName(room.item_type)}`, 'text-info');
        
        if (room.item_type === 'heart') {
            if (gameState.lives < gameState.maxLives) {
                gameState.lives++;
                print(`❤️ 生命恢复！当前生命：${getLivesDisplay()}`, 'text-success');
            } else {
                print(`❤️ 你的生命已满，生命药水被保留了...`, 'text-info');
            }
        } else if (room.item_type === 'hint') {
            gameState.hints++;
            print(`💡 获得提示卷轴！当前提示数量：${gameState.hints}`, 'text-success');
        }
        
        room.item_collected = true;
        await sleep(800);
    }
    
    print('');
    print(`📊 ${getStatusBar()}`);
    print('');
    
    const difficultyLabel = getDifficultyLabel(room.difficulty);
    const difficultyColor = getDifficultyColor(room.difficulty);
    
    printHTML(`📋 <span style="color: ${difficultyColor}">[${difficultyLabel}] [${room.word_length}个字母]</span> 单词释义:`);
    print('');
    print(`   ${room.definition}`);
    print('');
    print('💡 提示: 根据上面的释义，输入正确的英文单词。');
    print('💡 输入 "hint" 或 "/h" 使用提示道具（显示首字母）。');
    print('');
    
    showInput('输入单词 > ');
}

async function checkAnswer(answer) {
    hideInput();
    
    const lowerAnswer = answer.toLowerCase().trim();
    
    if (lowerAnswer === 'hint' || lowerAnswer === '/h') {
        await useHint();
        return;
    }
    
    const room = gameState.rooms[gameState.currentRoom];
    
    print(`   > ${answer}`, 'bold');
    print('');
    print('🔍 正在检查答案...', 'text-info');
    
    await sleep(800);
    
    try {
        const response = await fetch(`${API_BASE}/game/check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                word_id: room.word_id,
                answer: answer,
                room_number: gameState.currentRoom + 1
            })
        });
        
        const data = await response.json();
        
        if (data.correct) {
            gameState.correctCount++;
            gameState.currentRoom++;
            
            print(`✅ ${data.message}`, 'text-success');
            print(`   正确答案: ${room.word}`);
            await sleep(1000);
            
            if (data.level_up && data.new_level) {
                gameState.currentLevel = data.new_level;
                print('');
                print(`⚡ 难度升级！现在进入 Level ${data.new_level}`, 'text-warning');
                print('   单词将变得更长更难...', 'text-warning');
                await sleep(1500);
            }
            
            if (gameState.currentRoom < gameState.totalRooms) {
                print('');
                print('🚪 通往下一个房间的石门正在缓缓打开...', 'text-info');
                await sleep(1000);
            }
            
            await enterRoom();
        } else {
            gameState.lives--;
            
            print(`❌ ${data.message}`, 'text-error');
            print(`   💔 生命值 -1！当前生命：${getLivesDisplay()}`);
            
            if (gameState.lives <= 0) {
                await sleep(1000);
                await showGameOver();
            } else {
                print('');
                print('💡 再仔细看看释义，重新输入一次吧！', 'text-warning');
                print('');
                
                showInput('输入单词 > ');
            }
        }
    } catch (error) {
        print(`❌ 检查答案时出错: ${error.message}`, 'text-error');
        showInput('输入单词 > ');
    }
}

async function useHint() {
    hideInput();
    
    if (gameState.hints <= 0) {
        print(`   > hint`, 'bold');
        print('');
        print(`❌ 没有可用的提示道具了！`, 'text-error');
        print('');
        showInput('输入单词 > ');
        return;
    }
    
    const room = gameState.rooms[gameState.currentRoom];
    
    print(`   > hint`, 'bold');
    print('');
    print('✨ 使用提示卷轴...', 'text-info');
    
    await sleep(800);
    
    try {
        const response = await fetch(`${API_BASE}/game/hint`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                word_id: room.word_id
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            gameState.hints--;
            gameState.hintsUsed++;
            
            print(`💡 ${data.message}`, 'text-info');
            print(`   剩余提示：${gameState.hints}💡`);
            print('');
            
            showInput('输入单词 > ');
        } else {
            print(`❌ ${data.message}`, 'text-error');
            showInput('输入单词 > ');
        }
    } catch (error) {
        print(`❌ 获取提示时出错: ${error.message}`, 'text-error');
        showInput('输入单词 > ');
    }
}

async function showGameOver() {
    gameState.gameOver = true;
    
    print('');
    print('╔══════════════════════════════════════════════════════════════════════╗');
    print('║                                                                          ║');
    print('║         💀 💀 💀     游 戏 结 束 ！    💀 💀 💀                      ║');
    print('║                                                                          ║');
    print('╚══════════════════════════════════════════════════════════════════════╝');
    print('');
    print('💀 你的生命值耗尽了...');
    print('');
    print('╭─────────────────────────────────────────╮');
    print(`│              📊 游戏统计                │`);
    print('├─────────────────────────────────────────┤');
    print(`│  通过房间: ${gameState.correctCount} / ${gameState.totalRooms}                    │`);
    print(`│  正确率:   ${Math.round((gameState.correctCount / gameState.totalRooms) * 100)}%                           │`);
    print(`│  使用提示: ${gameState.hintsUsed} 次                          │`);
    print('╰─────────────────────────────────────────╯');
    print('');
    print('💪 不要气馁，再试一次吧！');
    print('');
    print('─────────────────────────────────────────────────────────────────────────');
    print('');
    print('🔄 按 [Enter] 重新开始游戏...');
    print('');
    
    gameState.started = false;
    showInput('');
}

async function showVictory() {
    const endTime = Date.now();
    const duration = Math.floor((endTime - gameState.startTime) / 1000);
    const minutes = Math.floor(duration / 60);
    const seconds = duration % 60;
    
    const accuracy = Math.round((gameState.correctCount / gameState.totalRooms) * 100);
    
    print('');
    print('╔══════════════════════════════════════════════════════════════════════╗');
    print('║                                                                          ║');
    print('║         🎉 🎉 🎉     恭 喜 通 关 ！    🎉 🎉 🎉                      ║');
    print('║                                                                          ║');
    print('╚══════════════════════════════════════════════════════════════════════╝');
    print('');
    print('🏰 你成功逃出了单词城堡！');
    print('');
    print('╭─────────────────────────────────────────╮');
    print(`│              📊 游戏统计                │`);
    print('├─────────────────────────────────────────┤');
    print(`│  通过房间: ${gameState.correctCount} / ${gameState.totalRooms}                    │`);
    print(`│  正确率:   ${accuracy}%                           │`);
    print(`│  用时:     ${minutes}分 ${seconds}秒                          │`);
    print(`│  使用提示: ${gameState.hintsUsed} 次                          │`);
    print('╰─────────────────────────────────────────╯');
    print('');
    
    if (accuracy === 100) {
        print('🌟 完美通关！你是真正的单词大师！', 'text-success');
    } else if (accuracy >= 80) {
        print('⭐ 表现优秀！继续加油！', 'text-info');
    } else {
        print('💪 还可以做得更好！多练习几次吧！', 'text-warning');
    }
    
    print('');
    print('─────────────────────────────────────────────────────────────────────────');
    print('');
    print('📝 请输入你的名字以保存成绩到排行榜：');
    print('   (按 [Enter] 直接使用 "匿名玩家")');
    print('');
    
    gameState.waitingForName = true;
    showInput('输入名字 > ');
}

async function saveToLeaderboard(playerName) {
    hideInput();
    gameState.waitingForName = false;
    
    const name = playerName.trim() || '匿名玩家';
    
    print(`   > ${name}`, 'bold');
    print('');
    print('💾 正在保存成绩...', 'text-info');
    
    const duration = Math.floor((Date.now() - gameState.startTime) / 1000);
    
    try {
        const response = await fetch(`${API_BASE}/leaderboard`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                player_name: name,
                duration_seconds: duration,
                hints_used: gameState.hintsUsed
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            print(`✅ ${data.message}`, 'text-success');
            await sleep(1000);
            await showLeaderboard();
        } else {
            print(`❌ ${data.message}`, 'text-error');
            await showLeaderboard();
        }
    } catch (error) {
        print(`❌ 保存失败: ${error.message}`, 'text-error');
        await showLeaderboard();
    }
}

async function showLeaderboard() {
    print('');
    print('📊 正在获取排行榜...', 'text-info');
    
    try {
        const response = await fetch(`${API_BASE}/leaderboard?limit=10`);
        const data = await response.json();
        
        if (data.success && data.entries.length > 0) {
            print('');
            print('╔══════════════════════════════════════════════════════════════════════╗');
            print('║                         🏆 单词城堡排行榜 🏆                            ║');
            print('╚══════════════════════════════════════════════════════════════════════╝');
            print('');
            print('  排名     玩家名           用时      提示次数    分数');
            print('  ────────────────────────────────────────────────────────────────────');
            
            data.entries.forEach((entry, index) => {
                const rank = index + 1;
                const rankStr = rank <= 3 ? ` ${rank}🏆` : `  ${rank} `;
                const nameStr = entry.player_name.padEnd(15, ' ');
                const mins = Math.floor(entry.duration_seconds / 60);
                const secs = entry.duration_seconds % 60;
                const timeStr = `${mins}分${secs}秒`.padEnd(10, ' ');
                const hintsStr = `${entry.hints_used}次`.padEnd(8, ' ');
                const scoreStr = String(entry.score).padStart(6, ' ');
                
                print(` ${rankStr}  ${nameStr} ${timeStr} ${hintsStr} ${scoreStr}`);
            });
            
            print('');
            print('  分数 = 10000 - 用时×10 - 提示次数×100');
            print('');
        } else {
            print('📭 排行榜目前为空...');
        }
    } catch (error) {
        print(`❌ 获取排行榜失败: ${error.message}`, 'text-error');
    }
    
    print('─────────────────────────────────────────────────────────────────────────');
    print('');
    print('🔄 按 [Enter] 重新开始游戏...');
    print('');
    
    gameState.started = false;
    showInput('');
}

function showRetry() {
    print('');
    print('─────────────────────────────────────────────────────────────────────────');
    print('');
    print('🔄 按 [Enter] 重试...');
    print('');
    
    gameState.started = false;
    showInput('');
}

commandInput.addEventListener('keydown', async (e) => {
    if (e.key === 'Enter') {
        const value = commandInput.value.trim();
        
        if (gameState.waitingForName) {
            await saveToLeaderboard(value);
        } else if (!gameState.started) {
            await startGame();
        } else if (value) {
            await checkAnswer(value);
        } else {
            print('   (空输入)', 'text-dim');
        }
    }
});

document.addEventListener('click', () => {
    if (inputLine.style.display !== 'none') {
        commandInput.focus();
    }
});

window.addEventListener('DOMContentLoaded', () => {
    showWelcome();
});
