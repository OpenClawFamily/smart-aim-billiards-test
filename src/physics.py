"""
物理引擎模块
台球物理模拟：碰撞检测、球体运动、摩擦力、反弹
"""

import math
from typing import List, Tuple, Optional
import pygame


class Vector2:
    """二维向量类"""
    
    def __init__(self, x: float = 0, y: float = 0):
        self.x = x
        self.y = y
    
    def __add__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2':
        return Vector2(self.x * scalar, self.y * scalar)
    
    def __truediv__(self, scalar: float) -> 'Vector2':
        return Vector2(self.x / scalar, self.y / scalar) if scalar != 0 else Vector2()
    
    def __repr__(self) -> str:
        return f"Vector2({self.x}, {self.y})"
    
    @property
    def magnitude(self) -> float:
        """向量的模（长度）"""
        return math.sqrt(self.x ** 2 + self.y ** 2)
    
    @property
    def normalized(self) -> 'Vector2':
        """归一化向量"""
        mag = self.magnitude
        if mag == 0:
            return Vector2()
        return Vector2(self.x / mag, self.y / mag)
    
    def dot(self, other: 'Vector2') -> float:
        """点积"""
        return self.x * other.x + self.y * other.y
    
    def distance_to(self, other: 'Vector2') -> float:
        """到另一个点的距离"""
        return (self - other).magnitude
    
    def copy(self) -> 'Vector2':
        """复制向量"""
        return Vector2(self.x, self.y)


class Ball:
    """台球类"""
    
    # 台球半径
    RADIUS = 15
    
    # 摩擦系数（每帧速度衰减）
    FRICTION = 0.985
    
    # 最小速度（低于此值视为静止）
    MIN_VELOCITY = 0.1
    
    def __init__(self, x: float, y: float, color: Tuple[int, int, int] = (255, 255, 255), ball_id: int = 0):
        self.position = Vector2(x, y)
        self.velocity = Vector2()
        self.color = color
        self.ball_id = ball_id
        self.is_moving = False
    
    @property
    def x(self) -> float:
        return self.position.x
    
    @property
    def y(self) -> float:
        return self.position.y
    
    def apply_force(self, force: Vector2):
        """施加力（改变速度）"""
        self.velocity = self.velocity + force
        if self.velocity.magnitude > 0:
            self.is_moving = True
    
    def update(self):
        """更新球的位置和状态"""
        # 更新位置
        self.position = self.position + self.velocity
        
        # 应用摩擦力
        self.velocity = self.velocity * self.FRICTION
        
        # 检查是否静止
        if self.velocity.magnitude < self.MIN_VELOCITY:
            self.velocity = Vector2()
            self.is_moving = False
    
    def draw(self, screen: pygame.Surface):
        """绘制球"""
        pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), self.RADIUS)
        # 绘制球的边框使其更立体
        pygame.draw.circle(screen, (0, 0, 0), (int(self.position.x), int(self.position.y)), self.RADIUS, 1)
        
        # 如果球在移动，绘制运动方向的微小指示
        if self.is_moving:
            direction = self.velocity.normalized
            end_x = self.position.x + direction.x * (self.RADIUS - 3)
            end_y = self.position.y + direction.y * (self.RADIUS - 3)
            pygame.draw.circle(screen, (200, 200, 200), (int(end_x), int(end_y)), 3)


class Table:
    """球桌类"""
    
    def __init__(self, x: int, y: int, width: int, height: int, pocket_radius: int = 25):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.pocket_radius = pocket_radius
        
        # 计算球桌的有效区域（考虑边框）
        self.play_area_left = x + 20
        self.play_area_right = x + width - 20
        self.play_area_top = y + 20
        self.play_area_bottom = y + height - 20
        
        # 袋口位置（六个袋口）
        self.pockets = self._create_pockets()
    
    def _create_pockets(self) -> List[Tuple[float, float]]:
        """创建袋口位置"""
        pockets = []
        corner_offset = 10
        
        # 四个角落
        pockets.append((self.x + corner_offset, self.y + corner_offset))  # 左上
        pockets.append((self.x + self.width - corner_offset, self.y + corner_offset))  # 右上
        pockets.append((self.x + corner_offset, self.y + self.height - corner_offset))  # 左下
        pockets.append((self.x + self.width - corner_offset, self.y + self.height - corner_offset))  # 右下
        
        # 两个中袋
        middle_x = self.x + self.width // 2
        pockets.append((middle_x, self.y + 5))  # 上中
        pockets.append((middle_x, self.y + self.height - 5))  # 下中
        
        return pockets
    
    def check_pocket(self, ball: Ball) -> bool:
        """检查球是否进袋"""
        for pocket in self.pockets:
            distance = ball.position.distance_to(Vector2(*pocket))
            if distance < self.pocket_radius:
                return True
        return False
    
    def check_boundary_collision(self, ball: Ball) -> bool:
        """检查边界碰撞并处理反弹"""
        collided = False
        
        # 左边界
        if ball.position.x - ball.RADIUS < self.play_area_left:
            ball.position.x = self.play_area_left + ball.RADIUS
            ball.velocity.x = -ball.velocity.x * 0.9  # 0.9 是反弹系数
            collided = True
        
        # 右边界
        if ball.position.x + ball.RADIUS > self.play_area_right:
            ball.position.x = self.play_area_right - ball.RADIUS
            ball.velocity.x = -ball.velocity.x * 0.9
            collided = True
        
        # 上边界
        if ball.position.y - ball.RADIUS < self.play_area_top:
            ball.position.y = self.play_area_top + ball.RADIUS
            ball.velocity.y = -ball.velocity.y * 0.9
            collided = True
        
        # 下边界
        if ball.position.y + ball.RADIUS > self.play_area_bottom:
            ball.position.y = self.play_area_bottom - ball.RADIUS
            ball.velocity.y = -ball.velocity.y * 0.9
            collided = True
        
        return collided
    
    def draw(self, screen: pygame.Surface):
        """绘制球桌"""
        # 绘制外框（棕色边框）
        pygame.draw.rect(screen, (139, 69, 19), 
                        (self.x - 10, self.y - 10, self.width + 20, self.height + 20), 10)
        
        # 绘制内框（边界线）
        pygame.draw.rect(screen, (80, 40, 10), 
                        (self.x, self.y, self.width, self.height), 3)
        
        # 绘制袋口
        for pocket in self.pockets:
            pygame.draw.circle(screen, (0, 0, 0), (int(pocket[0]), int(pocket[1])), self.pocket_radius)


class PhysicsEngine:
    """物理引擎主类"""
    
    def __init__(self, table: Table):
        self.table = table
        self.balls: List[Ball] = []
    
    def add_ball(self, ball: Ball):
        """添加球"""
        self.balls.append(ball)
    
    def remove_ball(self, ball: Ball):
        """移除球"""
        if ball in self.balls:
            self.balls.remove(ball)
    
    def check_ball_collision(self, ball1: Ball, ball2: Ball) -> bool:
        """检查两球是否碰撞"""
        distance = ball1.position.distance_to(ball2.position)
        return distance < ball1.RADIUS + ball2.RADIUS
    
    def resolve_ball_collision(self, ball1: Ball, ball2: Ball):
        """解决两球之间的碰撞"""
        # 计算碰撞法向量
        collision_vector = ball2.position - ball1.position
        normal = collision_vector.normalized
        
        # 分离重叠的球
        distance = ball1.position.distance_to(ball2.position)
        overlap = (ball1.RADIUS + ball2.RADIUS) - distance
        if overlap > 0:
            separation = normal * (overlap / 2)
            ball1.position = ball1.position - separation
            ball2.position = ball2.position + separation
        
        # 计算相对速度
        relative_velocity = ball1.velocity - ball2.velocity
        
        # 沿碰撞法向量的速度分量
        velocity_along_normal = relative_velocity.dot(normal)
        
        # 如果球正在分离，不处理
        if velocity_along_normal > 0:
            return
        
        # 恢复系数（弹性碰撞）
        restitution = 0.95
        
        # 计算冲量标量
        j = -(1 + restitution) * velocity_along_normal
        
        # 假设两球质量相同
        # 冲量向量
        impulse = normal * j
        
        # 应用冲量
        ball1.velocity = ball1.velocity + impulse
        ball2.velocity = ball2.velocity - impulse
    
    def update(self):
        """更新所有球的物理状态"""
        # 更新每个球的位置
        for ball in self.balls:
            ball.update()
        
        # 检查边界碰撞
        for ball in self.balls:
            self.table.check_boundary_collision(ball)
        
        # 检查球与球之间的碰撞
        for i in range(len(self.balls)):
            for j in range(i + 1, len(self.balls)):
                if self.check_ball_collision(self.balls[i], self.balls[j]):
                    self.resolve_ball_collision(self.balls[i], self.balls[j])
        
        # 检查进袋
        balls_to_remove = []
        for ball in self.balls:
            if self.table.check_pocket(ball):
                balls_to_remove.append(ball)
        
        for ball in balls_to_remove:
            self.remove_ball(ball)
    
    def draw(self, screen: pygame.Surface):
        """绘制所有球"""
        for ball in self.balls:
            ball.draw(screen)
    
    def get_striking_ball(self, cue_ball: Ball) -> Optional[Ball]:
        """获取被瞄准的球（用于显示瞄准线）"""
        if not cue_ball.is_moving:
            for ball in self.balls:
                if ball != cue_ball and ball.position.distance_to(cue_ball.position) < 200:
                    return ball
        return None


# 测试代码
if __name__ == "__main__":
    print("物理引擎模块测试")
    print("=" * 50)
    
    # 测试向量类
    v1 = Vector2(3, 4)
    print(f"向量 v1 = {v1}, 模 = {v1.magnitude}")
    
    v2 = Vector2(1, 0)
    print(f"向量 v2 = {v2}, 点积 v1·v2 = {v1.dot(v2)}")
    
    # 测试球类
    ball = Ball(100, 100, (255, 255, 255))
    print(f"\n球初始位置: ({ball.x}, {ball.y})")
    print(f"球是否静止: {not ball.is_moving}")
    
    # 施加力
    ball.apply_force(Vector2(10, 5))
    print(f"施加力后速度: ({ball.velocity.x:.2f}, {ball.velocity.y:.2f})")
    
    # 测试球桌
    table = Table(100, 100, 800, 400)
    print(f"\n球桌区域: ({table.play_area_left}, {table.play_area_top}) - ({table.play_area_right}, {table.play_area_bottom})")
    print(f"袋口数量: {len(table.pockets)}")
    
    # 测试物理引擎
    physics = PhysicsEngine(table)
    physics.add_ball(Ball(200, 200))
    physics.add_ball(Ball(250, 200))
    print(f"\n物理引擎中的球数量: {len(physics.balls)}")
    
    print("\n" + "=" * 50)
    print("物理引擎模块测试完成")
