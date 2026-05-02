# -*- coding: utf-8 -*-
"""关卡系统"""

import pygame
import random
from enemy import Enemy, Boss
from weapon import DroppedWeapon
from config import *

class Level:
    """关卡类"""
    
    def __init__(self, level_num, enemy_sprites, boss_sprites, weapon_images):
        self.level_num = level_num
        self.enemy_sprites = enemy_sprites
        self.boss_sprites = boss_sprites
        self.weapon_images = weapon_images
        
        # 关卡状态
        self.is_active = False
        self.is_complete = False
        self.is_boss_level = (level_num == MAX_LEVEL)
        
        # 敌人配置
        self.total_enemies = ENEMIES_PER_LEVEL[min(level_num - 1, len(ENEMIES_PER_LEVEL) - 1)]
        self.spawned_enemies = 0
        self.killed_enemies = 0
        self.enemies = []
        
        # Boss
        self.boss = None
        
        # 生成计时器
        self.spawn_timer = 0
        self.spawn_delay = 120  # 2秒
        
        # 关卡区域（控制敌人出现范围）
        self.level_start = 0
        self.level_end = LEVEL_WIDTH
        
        # 相机跟随
        self.camera_x = 0
        self.target_camera_x = 0
    
    def start(self):
        """开始关卡"""
        self.is_active = True
        self.is_complete = False
        self.spawned_enemies = 0
        self.killed_enemies = 0
        self.enemies = []
        self.boss = None
        self.spawn_timer = 0
        self.camera_x = 0
    
    def update(self, player, weapon_manager, particle_manager):
        """更新关卡"""
        if not self.is_active:
            return
        
        # 生成敌人
        self.update_spawning(player)
        
        # 更新敌人
        for enemy in self.enemies[:]:
            enemy.update()
            
            # 检查敌人是否死亡
            if enemy.is_dead:
                # 死亡动画完成后移除
                if enemy.animation_frame >= len(enemy.sprite_sheets.get('death', [])) - 1:
                    self.killed_enemies += 1
                    
                    # 有几率掉落武器
                    if random.random() < 0.3:
                        self.drop_weapon(enemy.rect.centerx, enemy.rect.bottom)
                    
                    # 增加分数
                    player.add_score(enemy.score_value)
                    
                    # 死亡特效
                    particle_manager.create_death_effect(enemy.rect.centerx, enemy.rect.centery)
                    
                    self.enemies.remove(enemy)
        
        # 更新Boss
        if self.boss and not self.boss.is_dead:
            self.boss.update()
        elif self.boss and self.boss.is_dead:
            # Boss死亡
            if self.boss.animation_frame >= len(self.boss.sprite_sheets.get('death', [])) - 1:
                player.add_score(self.boss.score_value)
                particle_manager.create_death_effect(self.boss.rect.centerx, self.boss.rect.centery)
                self.killed_enemies += 1
                self.boss = None
        
        # 更新相机
        self.update_camera(player)
        
        # 检查关卡是否完成
        self.check_completion()
    
    def update_spawning(self, player):
        """更新敌人生成"""
        if self.is_boss_level:
            # Boss关卡只生成Boss
            if self.boss is None and self.spawned_enemies < self.total_enemies:
                self.spawn_boss()
            return
        
        # 普通关卡生成敌人
        if self.spawned_enemies >= self.total_enemies:
            return
        
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_timer = 0
            
            # 限制同时存在的敌人数量
            active_enemies = len([e for e in self.enemies if not e.is_dead])
            if active_enemies < 5:
                self.spawn_enemy(player)
    
    def spawn_enemy(self, player):
        """生成一个敌人"""
        # 在屏幕外或屏幕边缘生成
        spawn_side = random.choice(['left', 'right'])
        
        if spawn_side == 'left':
            spawn_x = self.camera_x - 80
        else:
            spawn_x = self.camera_x + SCREEN_WIDTH + 20
        
        # 限制在关卡范围内
        spawn_x = max(0, min(spawn_x, LEVEL_WIDTH - 100))
        
        enemy = Enemy(spawn_x, GROUND_Y - 80, self.enemy_sprites, player)
        
        # 敌人面向玩家
        if player.rect.centerx < spawn_x:
            enemy.facing = -1
        else:
            enemy.facing = 1
        
        # 根据关卡增加难度
        enemy.max_hp = int(ENEMY_MAX_HP * (1 + self.level_num * 0.2))
        enemy.current_hp = enemy.max_hp
        enemy.attack_power = int(ENEMY_ATTACK_POWER * (1 + self.level_num * 0.15))
        enemy.move_speed = min(ENEMY_MOVE_SPEED * (1 + self.level_num * 0.1), 5)
        
        self.enemies.append(enemy)
        self.spawned_enemies += 1
    
    def spawn_boss(self):
        """生成Boss"""
        boss_x = LEVEL_WIDTH - 200
        boss_y = GROUND_Y - 120
        
        # 创建一个假的玩家引用，实际会在主循环中更新
        dummy_player = type('DummyPlayer', (), {
            'rect': pygame.Rect(100, GROUND_Y - 80, 64, 80),
            'centerx': 100,
            'centery': GROUND_Y - 40
        })()
        
        self.boss = Boss(boss_x, boss_y, self.boss_sprites, dummy_player)
        self.spawned_enemies += 1
    
    def update_camera(self, player):
        """更新相机位置"""
        # 相机跟随玩家，但有边界限制
        target_x = player.rect.centerx - SCREEN_WIDTH // 2
        
        # 边界限制
        target_x = max(0, min(target_x, LEVEL_WIDTH - SCREEN_WIDTH))
        
        # 平滑移动
        self.camera_x += (target_x - self.camera_x) * 0.1
    
    def check_completion(self):
        """检查关卡是否完成"""
        if self.is_complete:
            return
        
        # 检查是否所有敌人都已生成并击杀
        if self.spawned_enemies >= self.total_enemies:
            # 检查是否还有存活的敌人
            alive_enemies = [e for e in self.enemies if not e.is_dead]
            
            if self.is_boss_level:
                # Boss关卡检查Boss
                if self.boss is None or self.boss.is_dead:
                    self.is_complete = True
                    self.is_active = False
            else:
                # 普通关卡检查所有敌人
                if not alive_enemies:
                    self.is_complete = True
                    self.is_active = False
    
    def drop_weapon(self, x, y):
        """敌人死亡掉落武器"""
        weapon_types = ['bat', 'knife', 'bottle']
        weapon_type = random.choice(weapon_types)
        weapon_image = self.weapon_images.get(weapon_type)
        
        if weapon_image:
            dropped = DroppedWeapon(x, y - 50, weapon_type, weapon_image)
            # 添加到武器管理器（通过返回值处理）
            return dropped
        return None
    
    def get_active_enemies(self):
        """获取所有活跃敌人"""
        active = [e for e in self.enemies if not e.is_dead]
        if self.boss and not self.boss.is_dead:
            active.append(self.boss)
        return active
    
    def get_enemies_left(self):
        """获取剩余敌人数量"""
        alive = len([e for e in self.enemies if not e.is_dead])
        if self.boss and not self.boss.is_dead:
            alive += 1
        not_spawned = self.total_enemies - self.spawned_enemies
        return alive + max(0, not_spawned)
    
    def draw_background(self, surface, background_images):
        """绘制背景"""
        if 'backgrounds' in background_images:
            backgrounds = background_images['backgrounds']
            
            # 绘制街道背景
            if 'street' in backgrounds:
                street_bg = backgrounds['street']
                # 根据相机位置绘制
                bg_x = -self.camera_x % street_bg.get_width()
                surface.blit(street_bg, (bg_x - street_bg.get_width(), 0))
                surface.blit(street_bg, (bg_x, 0))
            
            # 绘制地面
            if 'ground' in backgrounds:
                ground = backgrounds['ground']
                ground_y = GROUND_Y
                # 绘制多个地面块
                for x in range(-1, SCREEN_WIDTH // ground.get_width() + 2):
                    draw_x = x * ground.get_width() - self.camera_x % ground.get_width()
                    surface.blit(ground, (draw_x, ground_y))
    
    def draw_enemies(self, surface):
        """绘制敌人"""
        for enemy in self.enemies:
            enemy.draw(surface, self.camera_x)
        
        if self.boss:
            self.boss.draw(surface, self.camera_x)


class LevelManager:
    """关卡管理器"""
    
    def __init__(self, enemy_sprites, boss_sprites, weapon_images, background_images):
        self.enemy_sprites = enemy_sprites
        self.boss_sprites = boss_sprites
        self.weapon_images = weapon_images
        self.background_images = background_images
        
        self.current_level_num = 1
        self.current_level = None
        self.level_complete = False
        self.transition_timer = 0
        self.is_transitioning = False
    
    def start_new_game(self):
        """开始新游戏"""
        self.current_level_num = 1
        self.level_complete = False
        self.is_transitioning = False
        self.transition_timer = 0
        self._create_level()
    
    def _create_level(self):
        """创建当前关卡"""
        self.current_level = Level(
            self.current_level_num,
            self.enemy_sprites,
            self.boss_sprites,
            self.weapon_images
        )
        self.current_level.start()
    
    def update(self, player, weapon_manager, particle_manager):
        """更新关卡管理器"""
        if self.is_transitioning:
            self.transition_timer -= 1
            if self.transition_timer <= 0:
                self.is_transitioning = False
                self._create_level()
            return
        
        if self.current_level is None:
            return
        
        # 更新Boss的玩家引用
        if self.current_level.boss:
            self.current_level.boss.player = player
        
        self.current_level.update(player, weapon_manager, particle_manager)
        
        # 检查关卡是否完成
        if self.current_level.is_complete:
            self.level_complete = True
    
    def next_level(self):
        """进入下一关"""
        if self.current_level_num >= MAX_LEVEL:
            # 游戏通关
            return False
        
        self.current_level_num += 1
        self.level_complete = False
        self.is_transitioning = True
        self.transition_timer = 120  # 2秒过渡
        return True
    
    def get_camera_x(self):
        """获取当前相机位置"""
        if self.current_level:
            return self.current_level.camera_x
        return 0
    
    def draw(self, surface):
        """绘制当前关卡"""
        if self.current_level:
            self.current_level.draw_background(surface, self.background_images)
            self.current_level.draw_enemies(surface)
    
    def draw_transition(self, surface):
        """绘制关卡过渡动画"""
        if not self.is_transitioning:
            return
        
        # 黑色覆盖层
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        alpha = int((self.transition_timer / 120) * 255)
        overlay.set_alpha(alpha)
        surface.blit(overlay, (0, 0))
        
        # 显示关卡文字
        if self.transition_timer < 60:
            # 尝试使用支持中文的字体
            chinese_fonts = ['microsoftyahei', 'simhei', 'simsun', 'msyh', 'arial']
            font = None
            
            for font_name in chinese_fonts:
                try:
                    font = pygame.font.SysFont(font_name, 64, bold=True)
                    break
                except:
                    continue
            
            if font is None:
                font = pygame.font.Font(None, 64)
            
            level_text = font.render(f"第 {self.current_level_num} 关", True, WHITE)
            text_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            surface.blit(level_text, text_rect)
