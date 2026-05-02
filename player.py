# -*- coding: utf-8 -*-
"""玩家角色类"""

import pygame
from base_sprite import AnimatedSprite
from config import *

class Player(AnimatedSprite):
    """玩家角色类"""
    
    def __init__(self, x, y, sprites):
        super().__init__(x, y, 64, 80, sprites)
        self.is_player = True
        
        # 生命值
        self.max_hp = PLAYER_MAX_HP
        self.current_hp = PLAYER_MAX_HP
        
        # 攻击力
        self.attack_power = PLAYER_ATTACK_POWER
        self.kick_power = PLAYER_KICK_POWER
        self.combo_power = PLAYER_COMBO_POWER
        
        # 速度
        self.move_speed = MOVE_SPEED
        self.jump_force = JUMP_FORCE
        
        # 连招系统
        self.combo_count = 0
        self.combo_timer = 0
        self.last_attack_type = None
        
        # 武器系统
        self.weapon = None
        self.weapon_durability = 0
        
        # 攻击状态
        self.attack_type = None
        self.attack_frame = 0
        self.attack_cooldown = 0
        self.attack_hitbox = None
        self.has_hit = False
        
        # 攻击动画计时器（独立于基类动画系统）
        self.attack_animation_timer = 0.0
        
        # 输入状态
        self.input_left = False
        self.input_right = False
        self.input_up = False
        self.input_down = False
        self.input_punch = False
        self.input_kick = False
        self.input_jump = False
        
        # 单次按键检测
        self.prev_input_punch = False
        self.prev_input_kick = False
        self.punch_just_pressed = False
        self.kick_just_pressed = False
        
        # 分数
        self.score = 0
        self.lives = 3
        
        # 攻击超时保护（防止卡死）
        self.attack_timeout = 0
        self.MAX_ATTACK_FRAMES = 60
    
    def handle_input(self, keys):
        """处理键盘输入"""
        if self.is_hurt or self.is_dead:
            return
        
        # 保存上一帧的攻击输入状态
        self.prev_input_punch = self.input_punch
        self.prev_input_kick = self.input_kick
        
        # 移动输入
        self.input_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        self.input_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        self.input_up = keys[pygame.K_UP] or keys[pygame.K_w]
        self.input_down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        self.input_jump = keys[pygame.K_SPACE]
        
        # 攻击输入（持续状态）
        current_punch = keys[pygame.K_j] or keys[pygame.K_z]
        current_kick = keys[pygame.K_k] or keys[pygame.K_x]
        
        # 单次按下检测（上一帧未按下，当前帧按下）
        self.punch_just_pressed = current_punch and not self.prev_input_punch
        self.kick_just_pressed = current_kick and not self.prev_input_kick
        
        # 更新持续状态
        self.input_punch = current_punch
        self.input_kick = current_kick
    
    def update(self):
        """更新玩家状态"""
        if self.is_dead:
            super().update()
            return
        
        # 更新冷却
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # 更新连招计时器
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo_count = 0
                self.last_attack_type = None
        
        # 攻击超时保护
        if self.is_attacking:
            self.attack_timeout += 1
            if self.attack_timeout > self.MAX_ATTACK_FRAMES:
                # 超时强制结束攻击
                self.force_finish_attack()
        
        # 受击硬直时不能操作
        if self.is_hurt:
            super().update()
            return
        
        # 处理攻击
        if self.is_attacking:
            self.update_attack()
            return
        
        # 重置攻击超时计时器
        self.attack_timeout = 0
        
        # 处理移动
        self.handle_movement()
        
        # 处理攻击输入（使用单次按下检测）
        if self.attack_cooldown <= 0:
            if self.punch_just_pressed:
                self.start_punch()
            elif self.kick_just_pressed:
                self.start_kick()
        
        # 选择合适的动画
        if not self.on_ground:
            if self.current_animation != 'jump':
                self.set_animation('jump')
        elif self.is_moving:
            if self.current_animation != 'walk':
                self.set_animation('walk')
        else:
            if self.current_animation not in ['punch', 'kick', 'hit', 'death', 'jump']:
                if self.current_animation != 'idle':
                    self.set_animation('idle')
        
        super().update()
    
    def handle_movement(self):
        """处理移动逻辑"""
        self.velocity_x = 0
        self.is_moving = False
        
        if self.input_left:
            self.velocity_x = -self.move_speed
            self.facing = -1
            self.is_moving = True
        
        if self.input_right:
            self.velocity_x = self.move_speed
            self.facing = 1
            self.is_moving = True
        
        # 跳跃
        if self.input_jump and self.on_ground:
            self.velocity_y = self.jump_force
            self.on_ground = False
            self.is_jumping = True
        
        # 边界限制
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LEVEL_WIDTH:
            self.rect.right = LEVEL_WIDTH
    
    def start_punch(self):
        """开始拳击攻击"""
        self.is_attacking = True
        self.attack_type = 'punch'
        self.attack_frame = 0
        self.attack_animation_timer = 0.0
        self.has_hit = False
        self.velocity_x = 0
        self.attack_timeout = 0
        
        # 设置动画（不循环）
        self.set_animation('punch', loop=False, speed=ATTACK_ANIM_SPEED)
        
        # 连招检测
        if self.last_attack_type == 'punch' and self.combo_timer > 0:
            self.combo_count += 1
        else:
            self.combo_count = 1
        
        # 限制最大连招数
        if self.combo_count > COMBO_MAX:
            self.combo_count = 1
        
        self.last_attack_type = 'punch'
        self.combo_timer = COMBO_TIMEOUT
    
    def start_kick(self):
        """开始踢腿攻击"""
        self.is_attacking = True
        self.attack_type = 'kick'
        self.attack_frame = 0
        self.attack_animation_timer = 0.0
        self.has_hit = False
        self.velocity_x = 0
        self.attack_timeout = 0
        
        # 设置动画（不循环）
        self.set_animation('kick', loop=False, speed=ATTACK_ANIM_SPEED)
        
        # 连招检测
        if self.last_attack_type == 'kick' and self.combo_timer > 0:
            self.combo_count += 1
        else:
            self.combo_count = 1
        
        # 限制最大连招数
        if self.combo_count > COMBO_MAX:
            self.combo_count = 1
        
        self.last_attack_type = 'kick'
        self.combo_timer = COMBO_TIMEOUT
    
    def update_attack(self):
        """更新攻击状态（使用独立的动画计时器）"""
        # 获取攻击动画帧
        attack_frames = self.sprite_sheets.get(self.attack_type, [])
        if not attack_frames or len(attack_frames) == 0:
            self.force_finish_attack()
            return
        
        # 更新独立的攻击动画计时器
        self.attack_animation_timer += ATTACK_ANIM_SPEED
        
        # 检查是否需要推进到下一帧
        if self.attack_animation_timer >= 1.0:
            self.attack_animation_timer = 0.0
            self.attack_frame += 1
            
            # 攻击判定帧（中间帧）
            if self.attack_frame == len(attack_frames) // 2:
                self.create_attack_hitbox()
            
            # 攻击结束
            if self.attack_frame >= len(attack_frames):
                self.finish_attack()
                return
        
        # 更新图像（手动管理，不依赖基类动画系统）
        frame_index = min(self.attack_frame, len(attack_frames) - 1)
        self.image = attack_frames[frame_index]
        if self.facing == -1:
            self.image = pygame.transform.flip(self.image, True, False)
    
    def create_attack_hitbox(self):
        """创建攻击判定区域"""
        attack_width = 50
        attack_height = 40
        
        if self.attack_type == 'kick':
            attack_width = 60
            attack_height = 30
        
        # 武器攻击范围更大
        if self.weapon:
            attack_width = WEAPON_RANGE
        
        hitbox_x = self.rect.x + (self.rect.width if self.facing == 1 else -attack_width)
        hitbox_y = self.rect.y + 20
        
        self.attack_hitbox = pygame.Rect(hitbox_x, hitbox_y, attack_width, attack_height)
    
    def finish_attack(self):
        """正常结束攻击"""
        self.is_attacking = False
        self.attack_type = None
        self.attack_hitbox = None
        self.attack_cooldown = 8  # 攻击后小冷却
        self.attack_frame = 0
        self.attack_animation_timer = 0.0
        self.attack_timeout = 0
        
        # 连招结束后重置
        if self.combo_count >= COMBO_MAX:
            self.combo_count = 0
            self.last_attack_type = None
            self.combo_timer = 0
        
        # 重置为idle动画
        self.set_animation('idle')
    
    def force_finish_attack(self):
        """强制结束攻击（用于超时保护）"""
        self.is_attacking = False
        self.attack_type = None
        self.attack_hitbox = None
        self.attack_cooldown = 5
        self.attack_frame = 0
        self.attack_animation_timer = 0.0
        self.attack_timeout = 0
        
        # 强制重置连招状态
        self.combo_count = 0
        self.last_attack_type = None
        self.combo_timer = 0
        
        # 重置为idle动画
        self.set_animation('idle')
    
    def get_attack_damage(self):
        """获取当前攻击伤害"""
        base_damage = self.attack_power if self.attack_type == 'punch' else self.kick_power
        
        # 武器加成
        if self.weapon:
            base_damage = WEAPON_DAMAGE
        
        # 连招加成
        if self.combo_count > 1:
            base_damage += (self.combo_count - 1) * 5
        
        return base_damage
    
    def pickup_weapon(self, weapon_type, durability):
        """拾取武器"""
        self.weapon = weapon_type
        self.weapon_durability = durability
    
    def use_weapon(self):
        """使用武器（消耗耐久）"""
        if self.weapon:
            self.weapon_durability -= 1
            if self.weapon_durability <= 0:
                self.weapon = None
                self.weapon_durability = 0
    
    def add_score(self, points):
        """增加分数"""
        self.score += points
        
        # 每1000分加一条命
        if self.score >= 1000 * self.lives:
            self.lives += 1
    
    def respawn(self):
        """重生"""
        if self.lives > 0:
            self.lives -= 1
            self.current_hp = self.max_hp
            self.is_dead = False
            self.rect.x = 100
            self.rect.y = GROUND_Y - self.rect.height
            
            # 重置所有状态
            self.is_attacking = False
            self.attack_type = None
            self.attack_frame = 0
            self.attack_animation_timer = 0.0
            self.attack_timeout = 0
            self.combo_count = 0
            self.combo_timer = 0
            self.last_attack_type = None
            
            self.set_animation('idle')
    
    def on_animation_finish(self):
        """动画完成回调"""
        if self.current_animation == 'death':
            pass
        elif self.current_animation == 'hit':
            self.is_hurt = False
            self.set_animation('idle')
