# -*- coding: utf-8 -*-
"""精灵基类和动画系统"""

import pygame
from config import *

class BaseSprite(pygame.sprite.Sprite):
    """游戏精灵基类"""
    
    def __init__(self, x, y, width, height):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.velocity_x = 0
        self.velocity_y = 0
        self.facing = 1  # 1 = 向右, -1 = 向左
        
        # 动画相关
        self.current_animation = 'idle'
        self.animation_frame = 0
        self.animation_timer = 0
        self.animation_speed = IDLE_ANIM_SPEED
        self.loop_animation = True
        
        # 状态标志
        self.is_moving = False
        self.is_jumping = False
        self.is_attacking = False
        self.is_hurt = False
        self.is_dead = False
        self.is_invincible = False
        
        # 物理状态
        self.on_ground = True
        self.knockback_x = 0
        self.hit_stun_timer = 0
        self.invincible_timer = 0
        
        # 精灵图像
        self.image = None
        self.sprite_sheets = {}
    
    def set_animation(self, animation_name, loop=True, speed=None):
        """设置当前动画"""
        if self.current_animation != animation_name:
            self.current_animation = animation_name
            self.animation_frame = 0
            self.animation_timer = 0
            self.loop_animation = loop
            if speed:
                self.animation_speed = speed
    
    def update_animation(self):
        """更新动画帧"""
        if self.current_animation not in self.sprite_sheets:
            return
        
        frames = self.sprite_sheets[self.current_animation]
        if not frames:
            return
        
        self.animation_timer += self.animation_speed
        
        if self.animation_timer >= 1.0:
            self.animation_timer = 0.0
            self.animation_frame += 1
            
            if self.animation_frame >= len(frames):
                if self.loop_animation:
                    self.animation_frame = 0
                else:
                    self.animation_frame = len(frames) - 1
                    # 动画结束处理
                    self.on_animation_finish()
        
        # 获取当前帧图像
        frame_index = int(self.animation_frame)
        if frame_index < len(frames):
            self.image = frames[frame_index]
            # 根据朝向翻转图像
            if self.facing == -1:
                self.image = pygame.transform.flip(self.image, True, False)
    
    def on_animation_finish(self):
        """动画完成回调"""
        pass
    
    def update_physics(self):
        """更新物理状态"""
        # 应用重力
        if not self.on_ground:
            self.velocity_y += GRAVITY
        
        # 应用击退
        if self.knockback_x != 0:
            self.velocity_x = self.knockback_x
            self.knockback_x *= 0.8
            if abs(self.knockback_x) < 0.5:
                self.knockback_x = 0
        
        # 应用速度
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # 地面检测
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.velocity_y = 0
            self.on_ground = True
            self.is_jumping = False
        
        # 更新计时器
        if self.hit_stun_timer > 0:
            self.hit_stun_timer -= 1
            self.is_hurt = self.hit_stun_timer > 0
        
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            self.is_invincible = self.invincible_timer > 0
    
    def take_damage(self, damage, knockback=0, stun_time=0):
        """受到伤害"""
        if self.is_invincible or self.is_dead:
            return False
        
        # 应用伤害
        self.current_hp -= damage
        if self.current_hp <= 0:
            self.current_hp = 0
            self.is_dead = True
            self.die()
        
        # 应用击退
        if knockback != 0:
            self.knockback_x = knockback * self.facing
        
        # 应用硬直
        if stun_time > 0:
            self.hit_stun_timer = stun_time
            self.is_hurt = True
        
        # 无敌时间
        self.invincible_timer = PLAYER_INVINCIBLE_TIME if hasattr(self, 'is_player') else 30
        self.is_invincible = self.invincible_timer > 0
        
        # 受击动画
        if not self.is_dead:
            self.set_animation('hit', loop=False)
        
        return True
    
    def die(self):
        """死亡处理"""
        self.set_animation('death', loop=False)
        self.velocity_x = 0
        self.velocity_y = 0
    
    def update(self):
        """更新精灵状态"""
        if not self.is_dead:
            self.update_physics()
        self.update_animation()
    
    def draw(self, surface, camera_x=0):
        """绘制精灵"""
        if self.image:
            draw_x = self.rect.x - camera_x
            # 无敌闪烁效果
            if self.is_invincible and (pygame.time.get_ticks() // 100) % 2 == 0:
                pass  # 不绘制，实现闪烁
            else:
                surface.blit(self.image, (draw_x, self.rect.y))
        
        # 调试用 - 绘制碰撞箱
        # pygame.draw.rect(surface, RED, (self.rect.x - camera_x, self.rect.y, self.rect.width, self.rect.height), 1)


class AnimatedSprite(BaseSprite):
    """带完整动画系统的精灵"""
    
    def __init__(self, x, y, width, height, sprites):
        super().__init__(x, y, width, height)
        self.sprite_sheets = sprites
        
        # 初始图像
        if 'idle' in self.sprite_sheets and self.sprite_sheets['idle']:
            self.image = self.sprite_sheets['idle'][0]
    
    def update_animation(self):
        """更新动画（重写以支持不同动画速度）"""
        if self.current_animation not in self.sprite_sheets:
            return
        
        frames = self.sprite_sheets[self.current_animation]
        if not frames:
            return
        
        # 根据动画类型设置速度
        if self.current_animation == 'walk':
            self.animation_speed = WALK_ANIM_SPEED
        elif self.current_animation == 'punch' or self.current_animation == 'kick' or self.current_animation == 'attack':
            self.animation_speed = ATTACK_ANIM_SPEED
        elif self.current_animation == 'jump':
            self.animation_speed = JUMP_ANIM_SPEED
        else:
            self.animation_speed = IDLE_ANIM_SPEED
        
        self.animation_timer += self.animation_speed
        
        if self.animation_timer >= 1.0:
            self.animation_timer = 0.0
            self.animation_frame += 1
            
            if self.animation_frame >= len(frames):
                if self.loop_animation:
                    self.animation_frame = 0
                else:
                    self.animation_frame = len(frames) - 1
                    self.on_animation_finish()
        
        # 获取当前帧
        frame_index = int(self.animation_frame)
        if frame_index < len(frames):
            self.image = frames[frame_index]
            if self.facing == -1:
                self.image = pygame.transform.flip(self.image, True, False)
