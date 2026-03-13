#!/usr/bin/env python3
"""
Smart-Aim 台球瞄准模拟器
基于 Python Pygame 的台球瞄准模拟器
包含物理引擎、瞄准系统、视觉辅助
"""

import pygame
import sys
import math
from src.physics import Ball, Table, PhysicsEngine, Vector2

# 初始化 Pygame
pygame.init()

# 屏幕设置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Smart-Aim 台球瞄准模拟器")

# 颜色定义
WHITE = (255, 255, 255)
GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# 球桌位置和大小
TABLE_X = 100
TABLE_Y = 150
TABLE_WIDTH = 1000
TABLE_HEIGHT = 500


class GameState:
    """游戏状态"""
    AIMING = "aiming"
    SHOOTING = "shooting"
    SIMULATING = "simulating"


def main():
    """主函数"""
    clock = pygame.time.Clock()
    
    # 创建球桌
    table = Table(TABLE_X, TABLE_Y, TABLE_WIDTH, TABLE_HEIGHT)
    
    # 创建物理引擎
    physics = PhysicsEngine(table)
    
    # 创建球
    # 母球（白球）
    cue_ball = Ball(TABLE_X + 200, TABLE_Y + TABLE_HEIGHT // 2, WHITE, 0)
    physics.add_ball(cue_ball)
    
    # 目标球（红球）
    target_ball = Ball(TABLE_X + 600, TABLE_Y + TABLE_HEIGHT // 2, RED, 1)
    physics.add_ball(target_ball)
    
    # 其他彩球
    colors = [
        (255, 255, 0),   # 黄
        (0, 0, 255),     # 蓝
        (255, 0, 0),     # 红
        (128, 0, 128),   # 紫
        (255, 165, 0),   # 橙
        (0, 128, 0),     # 绿
        (128, 0, 0),     # 棕
        (0, 0, 0),       # 黑
    ]
    
    # 三角形摆放球
    start_x = TABLE_X + 750
    start_y = TABLE_Y + TABLE_HEIGHT // 2
    ball_id = 2
    for row in range(5):
        for col in range(row + 1):
            x = start_x + row * (Ball.RADIUS * 2 + 2)
            y = start_y - row * Ball.RADIUS + col * (Ball.RADIUS * 2 + 2)
            if ball_id < 10:
                physics.add_ball(Ball(x, y, colors[(ball_id - 2) % len(colors)], ball_id))
                ball_id += 1
    
    # 游戏状态
    state = GameState.AIMING
    
    # 鼠标拖拽相关
    is_dragging = False
    drag_start = None
    drag_end = None
    
    # 瞄准线相关
    aim_line_length = 100
    
    running = True
    
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    # 重置球的位置
                    cue_ball.position = Vector2(TABLE_X + 200, TABLE_Y + TABLE_HEIGHT // 2)
                    cue_ball.velocity = Vector2()
                    cue_ball.is_moving = False
                    state = GameState.AIMING
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and state == GameState.AIMING:  # 左键
                    is_dragging = True
                    drag_start = Vector2(event.pos[0], event.pos[1])
            elif event.type == pygame.MOUSEMOTION:
                if is_dragging:
                    drag_end = Vector2(event.pos[0], event.pos[1])
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and is_dragging and state == GameState.AIMING:
                    is_dragging = False
                    if drag_start and drag_end:
                        # 计算击球力度
                        force_vector = drag_start - drag_end
                        force_magnitude = force_vector.magnitude
                        
                        # 限制最大力度
                        max_force = 30
                        if force_magnitude > max_force:
                            force_vector = force_vector.normalized * max_force
                        
                        # 施加力到母球
                        if force_magnitude > 1:
                            cue_ball.apply_force(force_vector)
                            state = GameState.SIMULATING
        
        # 绘制背景
        SCREEN.fill(GREEN)
        
        # 绘制球桌
        table.draw(SCREEN)
        
        # 绘制球
        physics.draw(SCREEN)
        
        # 绘制瞄准线（当母球静止时）
        if state == GameState.AIMING and not cue_ball.is_moving:
            mouse_pos = pygame.mouse.get_pos()
            
            # 计算从母球到鼠标的方向
            aim_direction = Vector2(
                mouse_pos[0] - cue_ball.x,
                mouse_pos[1] - cue_ball.y
            ).normalized
            
            # 绘制瞄准线
            aim_end_x = cue_ball.x + aim_direction.x * aim_line_length
            aim_end_y = cue_ball.y + aim_direction.y * aim_line_length
            
            # 主瞄准线（白色）
            pygame.draw.line(SCREEN, WHITE, 
                           (cue_ball.x, cue_ball.y), 
                           (aim_end_x, aim_end_y), 2)
            
            # 预测线（显示球的运动方向）
            # 反向延长线（显示球的回弹方向）
            pygame.draw.line(SCREEN, GRAY,
                           (cue_ball.x, cue_ball.y),
                           (cue_ball.x - aim_direction.x * 30, cue_ball.y - aim_direction.y * 30), 1)
        
        # 绘制拖拽线（力度指示器）
        if is_dragging and drag_start and drag_end:
            # 绘制从球到鼠标的拖拽线
            pygame.draw.line(SCREEN, YELLOW,
                           (cue_ball.x, cue_ball.y),
                           (drag_end.x, drag_end.y), 2)
            
            # 绘制力度圈
            force_vector = drag_start - drag_end
            force_magnitude = min(force_vector.magnitude / 5, 30)
            
            # 力度圈颜色从绿到红
            force_ratio = force_magnitude / 30
            force_color = (
                int(255 * force_ratio),
                int(255 * (1 - force_ratio)),
                0
            )
            pygame.draw.circle(SCREEN, force_color,
                             (int(cue_ball.x), int(cue_ball.y)),
                             int(10 + force_magnitude), 2)
        
        # 更新物理（当球在运动时）
        if state == GameState.SIMULATING:
            physics.update()
            
            # 检查所有球是否静止
            all_stopped = all(not ball.is_moving for ball in physics.balls)
            if all_stopped:
                state = GameState.AIMING
        
        # 绘制游戏信息
        font = pygame.font.Font(None, 36)
        
        # 显示状态
        state_text = {
            GameState.AIMING: "瞄准中 - 点击拖拽鼠标击球",
            GameState.SIMULATING: "球运动中..."
        }
        text = font.render(state_text[state], True, WHITE)
        SCREEN.blit(text, (20, 20))
        
        # 显示操作提示
        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("按 R 键重置母球位置", True, WHITE)
        SCREEN.blit(hint, (20, 60))
        
        # 显示球的数量
        ball_count = hint_font.render(f"球数量: {len(physics.balls)}", True, WHITE)
        SCREEN.blit(ball_count, (20, 90))
        
        # 刷新显示
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(60)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
