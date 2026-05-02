# -*- coding: utf-8 -*-
"""素材自动生成模块"""

import pygame
from config import *

class AssetGenerator:
    """游戏素材生成器"""
    
    def __init__(self):
        self.images = {}
        
    def generate_all_assets(self):
        """生成所有游戏素材"""
        self.generate_player_sprites()
        self.generate_enemy_sprites()
        self.generate_boss_sprites()
        self.generate_weapon_sprites()
        self.generate_background()
        self.generate_ui_assets()
        return self.images
    
    def generate_player_sprites(self):
        """生成玩家精灵"""
        player_sprites = {}
        
        # 站立帧
        player_sprites['idle'] = self._create_player_anim('idle')
        
        # 行走帧
        player_sprites['walk'] = self._create_player_anim('walk')
        
        # 跳跃帧
        player_sprites['jump'] = self._create_player_anim('jump')
        
        # 攻击帧（拳击）
        player_sprites['punch'] = self._create_player_anim('punch')
        
        # 攻击帧（踢腿）
        player_sprites['kick'] = self._create_player_anim('kick')
        
        # 受击帧
        player_sprites['hit'] = self._create_player_anim('hit')
        
        # 死亡帧
        player_sprites['death'] = self._create_player_anim('death')
        
        self.images['player'] = player_sprites
    
    def _create_player_anim(self, action):
        """创建玩家动画帧"""
        frames = []
        if action == 'idle':
            for i in range(2):
                frame = self._draw_player_frame(i, 'idle')
                frames.append(frame)
        elif action == 'walk':
            for i in range(4):
                frame = self._draw_player_frame(i, 'walk')
                frames.append(frame)
        elif action == 'jump':
            for i in range(3):
                frame = self._draw_player_frame(i, 'jump')
                frames.append(frame)
        elif action == 'punch':
            for i in range(4):
                frame = self._draw_player_frame(i, 'punch')
                frames.append(frame)
        elif action == 'kick':
            for i in range(4):
                frame = self._draw_player_frame(i, 'kick')
                frames.append(frame)
        elif action == 'hit':
            for i in range(2):
                frame = self._draw_player_frame(i, 'hit')
                frames.append(frame)
        elif action == 'death':
            for i in range(5):
                frame = self._draw_player_frame(i, 'death')
                frames.append(frame)
        return frames
    
    def _draw_player_frame(self, frame_num, action):
        """绘制玩家单帧"""
        surface = pygame.Surface((64, 80), pygame.SRCALPHA)
        
        # 基本颜色
        skin_color = (255, 200, 150)
        hair_color = (50, 30, 10)
        shirt_color = (200, 50, 50)
        pants_color = (50, 50, 150)
        shoe_color = (30, 30, 30)
        
        # 根据动作和帧绘制不同姿态
        if action == 'idle':
            self._draw_idle_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'walk':
            self._draw_walk_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'jump':
            self._draw_jump_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'punch':
            self._draw_punch_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'kick':
            self._draw_kick_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'hit':
            self._draw_hit_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'death':
            self._draw_death_pose(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        
        return surface
    
    def _draw_idle_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制站立姿态"""
        offset = 0 if frame == 0 else 2
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        
        # 眼睛
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂
        pygame.draw.rect(surface, skin, (18, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38, 30, 8, 18))
        
        # 腿
        pygame.draw.rect(surface, pants, (24, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33, 73, 7, 5))
    
    def _draw_walk_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制行走姿态"""
        leg_offset = -3 if frame % 2 == 0 else 3
        arm_offset = 3 if frame % 2 == 0 else -3
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂（摆动）
        pygame.draw.rect(surface, skin, (18 + arm_offset, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38 - arm_offset, 30, 8, 18))
        
        # 腿（迈步）
        pygame.draw.rect(surface, pants, (24 + leg_offset, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33 - leg_offset, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24 + leg_offset, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33 - leg_offset, 73, 7, 5))
    
    def _draw_jump_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制跳跃姿态"""
        y_offset = -5 if frame == 0 else (-10 if frame == 1 else -3)
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15 + y_offset), 12)
        pygame.draw.circle(surface, skin, (32, 18 + y_offset), 10)
        pygame.draw.circle(surface, BLACK, (28, 16 + y_offset), 2)
        pygame.draw.circle(surface, BLACK, (36, 16 + y_offset), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28 + y_offset, 16, 25))
        
        # 手臂（上举）
        pygame.draw.rect(surface, skin, (18, 20 + y_offset, 8, 18))
        pygame.draw.rect(surface, skin, (38, 20 + y_offset, 8, 18))
        
        # 腿（弯曲）
        pygame.draw.rect(surface, pants, (20, 53 + y_offset, 10, 15))
        pygame.draw.rect(surface, pants, (34, 53 + y_offset, 10, 15))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (20, 66 + y_offset, 10, 5))
        pygame.draw.rect(surface, shoes, (34, 66 + y_offset, 10, 5))
    
    def _draw_punch_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制拳击姿态"""
        arm_extend = frame * 5  # 手臂伸展程度
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂（一拳伸出）
        pygame.draw.rect(surface, skin, (18, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38 + arm_extend, 30, 8, 18))
        
        # 拳头
        if frame >= 2:
            pygame.draw.circle(surface, skin, (50 + arm_extend, 34), 6)
        
        # 腿
        pygame.draw.rect(surface, pants, (24, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33, 73, 7, 5))
    
    def _draw_kick_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制踢腿姿态"""
        leg_extend = frame * 8
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂（平衡）
        pygame.draw.rect(surface, skin, (10, 25, 8, 18))
        pygame.draw.rect(surface, skin, (46, 25, 8, 18))
        
        # 腿（踢腿）
        pygame.draw.rect(surface, pants, (24, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33 + leg_extend, 50, 7, 18))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33 + leg_extend, 65, 7, 5))
    
    def _draw_hit_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制受击姿态"""
        shake = 3 if frame == 0 else -3
        
        # 头（偏）
        pygame.draw.circle(surface, hair, (32 + shake, 15), 12)
        pygame.draw.circle(surface, skin, (32 + shake, 18), 10)
        pygame.draw.circle(surface, BLACK, (28 + shake, 16), 2)
        pygame.draw.circle(surface, BLACK, (36 + shake, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24 + shake, 28, 16, 25))
        
        # 手臂（疼痛表情
        pygame.draw.rect(surface, skin, (18 + shake, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38 + shake, 30, 8, 18))
        
        # 腿
        pygame.draw.rect(surface, pants, (24 + shake, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33 + shake, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24 + shake, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33 + shake, 73, 7, 5))
    
    def _draw_death_pose(self, surface, skin, hair, shirt, pants, shoes, frame):
        """绘制死亡姿态"""
        angle = frame * 18  # 倒下角度
        
        # 简单的倒下动画
        if frame < 3:
            y_offset = frame * 5
            # 头
            pygame.draw.circle(surface, hair, (32, 15 + y_offset), 12)
            pygame.draw.circle(surface, skin, (32, 18 + y_offset), 10)
            # X形眼睛
            pygame.draw.line(surface, BLACK, (26, 16 + y_offset), (30, 20 + y_offset), 2)
            pygame.draw.line(surface, BLACK, (30, 16 + y_offset), (26, 20 + y_offset), 2)
            pygame.draw.line(surface, BLACK, (34, 16 + y_offset), (38, 20 + y_offset), 2)
            pygame.draw.line(surface, BLACK, (38, 16 + y_offset), (34, 20 + y_offset), 2)
        else:
            # 完全倒下
            pygame.draw.circle(surface, hair, (50, 70), 8)
            pygame.draw.circle(surface, skin, (50, 70), 6)
    
    def generate_enemy_sprites(self):
        """生成敌人精灵"""
        enemy_sprites = {}
        
        # 站立帧
        enemy_sprites['idle'] = self._create_enemy_anim('idle')
        
        # 行走帧
        enemy_sprites['walk'] = self._create_enemy_anim('walk')
        
        # 攻击帧
        enemy_sprites['attack'] = self._create_enemy_anim('attack')
        
        # 受击帧
        enemy_sprites['hit'] = self._create_enemy_anim('hit')
        
        # 死亡帧
        enemy_sprites['death'] = self._create_enemy_anim('death')
        
        self.images['enemy'] = enemy_sprites
    
    def _create_enemy_anim(self, action):
        """创建敌人动画帧"""
        frames = []
        if action == 'idle':
            for i in range(2):
                frame = self._draw_enemy_frame(i, 'idle')
                frames.append(frame)
        elif action == 'walk':
            for i in range(4):
                frame = self._draw_enemy_frame(i, 'walk')
                frames.append(frame)
        elif action == 'attack':
            for i in range(4):
                frame = self._draw_enemy_frame(i, 'attack')
                frames.append(frame)
        elif action == 'hit':
            for i in range(2):
                frame = self._draw_enemy_frame(i, 'hit')
                frames.append(frame)
        elif action == 'death':
            for i in range(5):
                frame = self._draw_enemy_frame(i, 'death')
                frames.append(frame)
        return frames
    
    def _draw_enemy_frame(self, frame_num, action):
        """绘制敌人单帧"""
        surface = pygame.Surface((64, 80), pygame.SRCALPHA)
        
        # 敌人颜色（不同配色）
        skin_color = (220, 180, 140)
        hair_color = (30, 30, 30)
        shirt_color = (50, 100, 50)  # 绿色衣服
        pants_color = (80, 80, 80)
        shoe_color = (20, 20, 20)
        
        if action == 'idle':
            self._draw_enemy_idle(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'walk':
            self._draw_enemy_walk(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'attack':
            self._draw_enemy_attack(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'hit':
            self._draw_enemy_hit(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        elif action == 'death':
            self._draw_enemy_death(surface, skin_color, hair_color, shirt_color, pants_color, shoe_color, frame_num)
        
        return surface
    
    def _draw_enemy_idle(self, surface, skin, hair, shirt, pants, shoes, frame):
        """敌人站立"""
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂
        pygame.draw.rect(surface, skin, (18, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38, 30, 8, 18))
        
        # 腿
        pygame.draw.rect(surface, pants, (24, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33, 73, 7, 5))
    
    def _draw_enemy_walk(self, surface, skin, hair, shirt, pants, shoes, frame):
        """敌人行走"""
        leg_offset = -3 if frame % 2 == 0 else 3
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂
        pygame.draw.rect(surface, skin, (18, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38, 30, 8, 18))
        
        # 腿
        pygame.draw.rect(surface, pants, (24 + leg_offset, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33 - leg_offset, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24 + leg_offset, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33 - leg_offset, 73, 7, 5))
    
    def _draw_enemy_attack(self, surface, skin, hair, shirt, pants, shoes, frame):
        """敌人攻击"""
        arm_extend = frame * 4
        
        # 头
        pygame.draw.circle(surface, hair, (32, 15), 12)
        pygame.draw.circle(surface, skin, (32, 18), 10)
        pygame.draw.circle(surface, BLACK, (28, 16), 2)
        pygame.draw.circle(surface, BLACK, (36, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24, 28, 16, 25))
        
        # 手臂（攻击）
        pygame.draw.rect(surface, skin, (18, 30, 8, 18))
        pygame.draw.rect(surface, skin, (38 + arm_extend, 30, 8, 18))
        
        # 腿
        pygame.draw.rect(surface, pants, (24, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33, 53, 7, 22))
        
        # 鞋子
        pygame.draw.rect(surface, shoes, (24, 73, 7, 5))
        pygame.draw.rect(surface, shoes, (33, 73, 7, 5))
    
    def _draw_enemy_hit(self, surface, skin, hair, shirt, pants, shoes, frame):
        """敌人受击"""
        shake = 3 if frame == 0 else -3
        
        # 头
        pygame.draw.circle(surface, hair, (32 + shake, 15), 12)
        pygame.draw.circle(surface, skin, (32 + shake, 18), 10)
        pygame.draw.circle(surface, BLACK, (28 + shake, 16), 2)
        pygame.draw.circle(surface, BLACK, (36 + shake, 16), 2)
        
        # 身体
        pygame.draw.rect(surface, shirt, (24 + shake, 28, 16, 25))
        
        # 腿
        pygame.draw.rect(surface, pants, (24 + shake, 53, 7, 22))
        pygame.draw.rect(surface, pants, (33 + shake, 53, 7, 22))
    
    def _draw_enemy_death(self, surface, skin, hair, shirt, pants, shoes, frame):
        """敌人死亡"""
        if frame < 3:
            y_offset = frame * 5
            pygame.draw.circle(surface, hair, (32, 15 + y_offset), 12)
            pygame.draw.circle(surface, skin, (32, 18 + y_offset), 10)
        else:
            pygame.draw.circle(surface, hair, (50, 70), 8)
            pygame.draw.circle(surface, skin, (50, 70), 6)
    
    def generate_boss_sprites(self):
        """生成Boss精灵"""
        boss_sprites = {}
        
        # 站立帧
        boss_sprites['idle'] = self._create_boss_anim('idle')
        
        # 行走帧
        boss_sprites['walk'] = self._create_boss_anim('walk')
        
        # 攻击帧
        boss_sprites['attack'] = self._create_boss_anim('attack')
        
        # 受击帧
        boss_sprites['hit'] = self._create_boss_anim('hit')
        
        # 死亡帧
        boss_sprites['death'] = self._create_boss_anim('death')
        
        self.images['boss'] = boss_sprites
    
    def _create_boss_anim(self, action):
        """创建Boss动画帧"""
        frames = []
        if action == 'idle':
            for i in range(2):
                frame = self._draw_boss_frame(i, 'idle')
                frames.append(frame)
        elif action == 'walk':
            for i in range(4):
                frame = self._draw_boss_frame(i, 'walk')
                frames.append(frame)
        elif action == 'attack':
            for i in range(5):
                frame = self._draw_boss_frame(i, 'attack')
                frames.append(frame)
        elif action == 'hit':
            for i in range(2):
                frame = self._draw_boss_frame(i, 'hit')
                frames.append(frame)
        elif action == 'death':
            for i in range(6):
                frame = self._draw_boss_frame(i, 'death')
                frames.append(frame)
        return frames
    
    def _draw_boss_frame(self, frame_num, action):
        """绘制Boss单帧（更大尺寸）"""
        surface = pygame.Surface((96, 120), pygame.SRCALPHA)
        
        # Boss颜色
        skin = (200, 160, 130)
        hair = (20, 20, 20)
        shirt = (150, 30, 30)
        pants = (40, 40, 40)
        shoes = (10, 10, 10)
        
        # 简单绘制更大的Boss
        if action == 'idle':
            # 头
            pygame.draw.circle(surface, hair, (48, 20), 18)
            pygame.draw.circle(surface, skin, (48, 25), 15)
            pygame.draw.circle(surface, BLACK, (42, 22), 3)
            pygame.draw.circle(surface, BLACK, (54, 22), 3)
            
            # 身体
            pygame.draw.rect(surface, shirt, (32, 40, 32, 40))
            
            # 手臂
            pygame.draw.rect(surface, skin, (20, 42, 14, 28))
            pygame.draw.rect(surface, skin, (62, 42, 14, 28))
            
            # 腿
            pygame.draw.rect(surface, pants, (34, 80, 12, 35))
            pygame.draw.rect(surface, pants, (50, 80, 12, 35))
            
            # 鞋子
            pygame.draw.rect(surface, shoes, (34, 110, 12, 8))
            pygame.draw.rect(surface, shoes, (50, 110, 12, 8))
        else:
            # 其他动作使用简化版本
            pygame.draw.rect(surface, shirt, (32, 40, 32, 40))
            pygame.draw.circle(surface, hair, (48, 20), 18)
            pygame.draw.circle(surface, skin, (48, 25), 15)
        
        return surface
    
    def generate_weapon_sprites(self):
        """生成武器精灵"""
        weapons = {}
        
        # 棒球棍
        bat_surface = pygame.Surface((40, 12), pygame.SRCALPHA)
        pygame.draw.rect(bat_surface, BROWN, (0, 0, 40, 12))
        pygame.draw.rect(bat_surface, DARK_BROWN, (0, 3, 40, 3))
        weapons['bat'] = bat_surface
        
        # 小刀
        knife_surface = pygame.Surface((30, 10), pygame.SRCALPHA)
        pygame.draw.rect(knife_surface, GRAY, (0, 0, 20, 10))
        pygame.draw.rect(knife_surface, BROWN, (20, 2, 10, 6))
        weapons['knife'] = knife_surface
        
        # 瓶子
        bottle_surface = pygame.Surface((20, 30), pygame.SRCALPHA)
        pygame.draw.rect(bottle_surface, GREEN, (5, 0, 10, 30))
        pygame.draw.rect(bottle_surface, DARK_GREEN, (5, 0, 10, 5))
        weapons['bottle'] = bottle_surface
        
        self.images['weapons'] = weapons
    
    def generate_background(self):
        """生成背景素材"""
        backgrounds = {}
        
        # 街道背景
        street_bg = self._create_street_background()
        backgrounds['street'] = street_bg
        
        # 地面
        ground = self._create_ground()
        backgrounds['ground'] = ground
        
        # 建筑物
        buildings = self._create_buildings()
        backgrounds['buildings'] = buildings
        
        self.images['backgrounds'] = backgrounds
    
    def _create_street_background(self):
        """创建街道背景"""
        surface = pygame.Surface((LEVEL_WIDTH, SCREEN_HEIGHT))
        
        # 天空
        pygame.draw.rect(surface, SKY_BLUE, (0, 0, LEVEL_WIDTH, GROUND_Y - 50))
        
        # 远处的建筑物
        for i in range(0, LEVEL_WIDTH, 200):
            # 建筑物颜色随机高度
            height = 150 + (i % 3) * 30
            color = (100 + (i % 50), 100 + (i % 40), 120)
            pygame.draw.rect(surface, color, (i, GROUND_Y - 50 - height, 180, height))
            
            # 窗户
            for y in range(GROUND_Y - 50 - height + 20, GROUND_Y - 50, 40):
                for x in range(i + 20, i + 160, 40):
                    pygame.draw.rect(surface, YELLOW, (x, y, 25, 25))
                    pygame.draw.rect(surface, BLACK, (x, y, 25, 25), 1)
        
        # 街景装饰
        for i in range(100, LEVEL_WIDTH, 400):
            # 路灯
            pygame.draw.rect(surface, BLACK, (i, GROUND_Y - 150, 8, 100))
            pygame.draw.circle(surface, YELLOW, (i + 4, GROUND_Y - 155), 15)
        
        return surface
    
    def _create_ground(self):
        """创建地面"""
        surface = pygame.Surface((LEVEL_WIDTH, 120))
        
        # 地面主色
        pygame.draw.rect(surface, DARK_GRAY, (0, 0, LEVEL_WIDTH, 120))
        
        # 人行道
        pygame.draw.rect(surface, GRAY, (0, 0, LEVEL_WIDTH, 30))
        
        # 路面纹理
        for i in range(0, LEVEL_WIDTH, 80):
            pygame.draw.rect(surface, YELLOW, (i, 60, 40, 5))
        
        return surface
    
    def _create_buildings(self):
        """创建可交互的建筑物"""
        buildings = []
        
        # 商店
        shop = pygame.Surface((200, 200))
        pygame.draw.rect(shop, BROWN, (0, 0, 200, 200))
        pygame.draw.rect(shop, RED, (20, 20, 160, 60))
        for i in range(40, 160, 60):
            pygame.draw.rect(shop, GLASS, (i, 30, 40, 40))
        buildings.append(shop)
        
        return buildings
    
    def generate_ui_assets(self):
        """生成UI素材"""
        ui = {}
        
        # 血条背景
        hp_bar_bg = pygame.Surface((200, 20))
        hp_bar_bg.fill(DARK_GRAY)
        pygame.draw.rect(hp_bar_bg, BLACK, (0, 0, 200, 20), 2)
        ui['hp_bar_bg'] = hp_bar_bg
        
        # 血条前景
        hp_bar_fill = pygame.Surface((196, 16))
        hp_bar_fill.fill(RED)
        ui['hp_bar_fill'] = hp_bar_fill
        
        # Boss血条
        boss_hp_bg = pygame.Surface((400, 30))
        boss_hp_bg.fill(DARK_GRAY)
        pygame.draw.rect(boss_hp_bg, BLACK, (0, 0, 400, 30), 3)
        ui['boss_hp_bg'] = boss_hp_bg
        
        self.images['ui'] = ui
    
    def flip_sprite(self, surface):
        """水平翻转精灵"""
        return pygame.transform.flip(surface, True, False)
