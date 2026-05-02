# -*- coding: utf-8 -*-
"""敌人AI类"""

import pygame
import random
from base_sprite import AnimatedSprite
from config import *

class Enemy(AnimatedSprite):
    """普通敌人类"""
    
    def __init__(self, x, y, sprites, player):
        super().__init__(x, y, 64, 80, sprites)
        self.player = player
        
        # 生命值
        self.max_hp = ENEMY_MAX_HP
        self.current_hp = ENEMY_MAX_HP
        
        # 攻击力
        self.attack_power = ENEMY_ATTACK_POWER
        
        # 速度
        self.move_speed = ENEMY_MOVE_SPEED
        
        # AI状态
        self.ai_state = 'idle'  # idle, patrol, chase, attack, hurt, dead
        self.state_timer = 0
        self.patrol_direction = random.choice([-1, 1])
        self.patrol_distance = 0
        
        # 攻击状态
        self.attack_cooldown = 0
        self.attack_range = 60
        self.attack_hitbox = None
        self.has_hit = False
        
        # 分数
        self.score_value = ENEMY_SCORE
    
    def update(self):
        """更新敌人状态"""
        if self.is_dead:
            super().update()
            return
        
        # 更新计时器
        if self.state_timer > 0:
            self.state_timer -= 1
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 受击硬直
        if self.is_hurt:
            super().update()
            return
        
        # 攻击中
        if self.is_attacking:
            self.update_attack()
            super().update()
            return
        
        # AI决策
        self.update_ai()
        
        # 选择动画
        if not self.on_ground:
            if self.current_animation != 'jump':
                self.set_animation('jump')
        elif self.is_moving:
            if self.current_animation != 'walk':
                self.set_animation('walk')
        else:
            if self.current_animation != 'idle' and not self.is_attacking:
                self.set_animation('idle')
        
        super().update()
    
    def update_ai(self):
        """更新AI逻辑"""
        player_distance = abs(self.player.rect.centerx - self.rect.centerx)
        player_y_diff = abs(self.player.rect.centery - self.rect.centery)
        
        # 判断是否在攻击范围内
        if player_distance < self.attack_range and player_y_diff < 50:
            if self.attack_cooldown <= 0:
                self.start_attack()
                return
        
        # 判断是否应该追击
        chase_distance = 300
        if player_distance < chase_distance:
            # 面向玩家
            if self.player.rect.centerx < self.rect.centerx:
                self.facing = -1
            else:
                self.facing = 1
            
            # 移动向玩家
            if player_distance > self.attack_range:
                self.velocity_x = self.facing * self.move_speed
                self.is_moving = True
            else:
                self.velocity_x = 0
                self.is_moving = False
            
            self.ai_state = 'chase'
        else:
            # 巡逻模式
            self.patrol()
    
    def patrol(self):
        """巡逻行为"""
        self.patrol_distance += abs(self.velocity_x)
        
        # 巡逻一定距离后转向
        if self.patrol_distance > 200:
            self.patrol_direction *= -1
            self.patrol_distance = 0
        
        self.facing = self.patrol_direction
        self.velocity_x = self.patrol_direction * self.move_speed * 0.5
        self.is_moving = True
        self.ai_state = 'patrol'
    
    def start_attack(self):
        """开始攻击"""
        self.is_attacking = True
        self.attack_frame = 0
        self.has_hit = False
        self.velocity_x = 0
        self.is_moving = False
        self.set_animation('attack', loop=False)
        
        # 确保面向玩家
        if self.player.rect.centerx < self.rect.centerx:
            self.facing = -1
        else:
            self.facing = 1
    
    def update_attack(self):
        """更新攻击状态"""
        attack_frames = self.sprite_sheets.get('attack', [])
        if not attack_frames:
            self.finish_attack()
            return
        
        self.animation_timer += ATTACK_ANIM_SPEED
        
        if self.animation_timer >= 1.0:
            self.animation_timer = 0.0
            self.attack_frame += 1
            
            # 攻击判定
            if self.attack_frame == len(attack_frames) // 2:
                self.create_attack_hitbox()
            
            # 攻击结束
            if self.attack_frame >= len(attack_frames):
                self.finish_attack()
        
        # 更新图像
        frame_index = min(self.attack_frame, len(attack_frames) - 1)
        self.image = attack_frames[frame_index]
        if self.facing == -1:
            self.image = pygame.transform.flip(self.image, True, False)
    
    def create_attack_hitbox(self):
        """创建攻击判定"""
        attack_width = 50
        attack_height = 40
        
        hitbox_x = self.rect.x + (self.rect.width if self.facing == 1 else -attack_width)
        hitbox_y = self.rect.y + 20
        
        self.attack_hitbox = pygame.Rect(hitbox_x, hitbox_y, attack_width, attack_height)
    
    def finish_attack(self):
        """结束攻击"""
        self.is_attacking = False
        self.attack_hitbox = None
        self.attack_cooldown = 60  # 敌人攻击冷却较长
    
    def get_attack_damage(self):
        """获取攻击伤害"""
        return self.attack_power
    
    def die(self):
        """死亡"""
        super().die()
        self.velocity_x = 0
        self.is_moving = False


class Boss(Enemy):
    """Boss类"""
    
    def __init__(self, x, y, sprites, player):
        super().__init__(x, y, sprites, player)
        # Boss更大
        self.rect.width = 96
        self.rect.height = 120
        
        # Boss属性
        self.max_hp = BOSS_MAX_HP
        self.current_hp = BOSS_MAX_HP
        self.attack_power = BOSS_ATTACK_POWER
        self.move_speed = BOSS_MOVE_SPEED
        self.attack_range = 80
        self.score_value = BOSS_SCORE
        
        # Boss特殊攻击
        self.special_attack_cooldown = 0
        self.is_special_attack = False
        
        # Boss阶段
        self.phase = 1
        self.phase_transition = False
    
    def update(self):
        """更新Boss状态"""
        if self.is_dead:
            super(Enemy, self).update()
            return
        
        # 检查阶段变化
        self.check_phase()
        
        # 特殊攻击冷却
        if self.special_attack_cooldown > 0:
            self.special_attack_cooldown -= 1
        
        super().update()
    
    def check_phase(self):
        """检查Boss阶段"""
        hp_percent = self.current_hp / self.max_hp
        
        if hp_percent < 0.3 and self.phase < 3:
            self.phase = 3
            self.phase_transition = True
        elif hp_percent < 0.6 and self.phase < 2:
            self.phase = 2
            self.phase_transition = True
        
        if self.phase_transition:
            # 阶段转换时的效果
            self.move_speed = BOSS_MOVE_SPEED * (1 + self.phase * 0.2)
            self.attack_power = BOSS_ATTACK_POWER * (1 + self.phase * 0.15)
            self.phase_transition = False
    
    def update_ai(self):
        """Boss专用AI"""
        player_distance = abs(self.player.rect.centerx - self.rect.centerx)
        player_y_diff = abs(self.player.rect.centery - self.rect.centery)
        
        # 特殊攻击
        if self.phase >= 2 and self.special_attack_cooldown <= 0 and random.random() < 0.02:
            self.start_special_attack()
            return
        
        # 普通攻击
        if player_distance < self.attack_range and player_y_diff < 50:
            if self.attack_cooldown <= 0:
                self.start_attack()
                return
        
        # 追击
        chase_distance = 400
        if player_distance < chase_distance:
            if self.player.rect.centerx < self.rect.centerx:
                self.facing = -1
            else:
                self.facing = 1
            
            if player_distance > self.attack_range:
                # Boss移动更快
                speed_mod = 1.0
                if self.phase >= 2:
                    speed_mod = 1.3
                self.velocity_x = self.facing * self.move_speed * speed_mod
                self.is_moving = True
            else:
                self.velocity_x = 0
                self.is_moving = False
        else:
            # Boss不巡逻，直接等待或缓慢移动
            self.velocity_x = 0
            self.is_moving = False
    
    def start_special_attack(self):
        """开始特殊攻击"""
        self.is_attacking = True
        self.is_special_attack = True
        self.attack_frame = 0
        self.has_hit = False
        self.velocity_x = 0
        self.is_moving = False
        self.set_animation('attack', loop=False)
        self.special_attack_cooldown = 180  # 较长冷却
    
    def finish_attack(self):
        """结束攻击"""
        super().finish_attack()
        self.is_special_attack = False
    
    def get_attack_damage(self):
        """获取攻击伤害（特殊攻击伤害更高）"""
        if self.is_special_attack:
            return self.attack_power * 2
        return self.attack_power
