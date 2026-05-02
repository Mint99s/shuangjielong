# -*- coding: utf-8 -*-
"""武器系统"""

import pygame
import random
import math
from config import *

class Weapon(pygame.sprite.Sprite):
    """武器类"""
    
    def __init__(self, x, y, weapon_type, weapon_image):
        super().__init__()
        self.weapon_type = weapon_type
        self.image = weapon_image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 武器属性
        if weapon_type == 'bat':
            self.damage = WEAPON_DAMAGE
            self.durability = BAT_DURABILITY
            self.range = WEAPON_RANGE
        elif weapon_type == 'knife':
            self.damage = WEAPON_DAMAGE + 5
            self.durability = KNIFE_DURABILITY
            self.range = WEAPON_RANGE - 10
        elif weapon_type == 'bottle':
            self.damage = WEAPON_DAMAGE - 3
            self.durability = 3
            self.range = WEAPON_RANGE - 20
        else:
            self.damage = WEAPON_DAMAGE
            self.durability = 5
            self.range = WEAPON_RANGE
        
        # 物理状态
        self.velocity_y = 0
        self.on_ground = False
        self.bob_offset = 0
        self.bob_timer = 0
        
        # 闪烁效果（表示可拾取）
        self.glow_timer = 0
        self.is_glowing = False
    
    def update(self):
        """更新武器状态"""
        # 应用重力
        if not self.on_ground:
            self.velocity_y += GRAVITY * 0.5
        
        self.rect.y += self.velocity_y
        
        # 地面检测
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.velocity_y = 0
            self.on_ground = True
        
        # 上下浮动效果
        if self.on_ground:
            self.bob_timer += 0.1
            self.bob_offset = int(math.sin(self.bob_timer) * 3)
        
        # 闪烁效果
        self.glow_timer += 0.1
        self.is_glowing = (self.glow_timer % 2) < 1
    
    def draw(self, surface, camera_x=0):
        """绘制武器"""
        draw_x = self.rect.x - camera_x
        draw_y = self.rect.y + self.bob_offset
        
        # 发光效果
        if self.is_glowing:
            # 绘制发光光环
            glow_surface = pygame.Surface((self.rect.width + 10, self.rect.height + 10), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (255, 255, 100, 100),
                              (glow_surface.get_width() // 2, glow_surface.get_height() // 2),
                              glow_surface.get_width() // 2)
            surface.blit(glow_surface, (draw_x - 5, draw_y - 5))
        
        surface.blit(self.image, (draw_x, draw_y))


class WeaponManager:
    """武器管理器"""
    
    def __init__(self, weapon_images):
        self.weapon_images = weapon_images
        self.weapons = pygame.sprite.Group()
        self.spawn_timer = 0
        self.spawn_interval = 300  # 约5秒
        
        # 可用武器类型
        self.available_weapons = ['bat', 'knife', 'bottle']
    
    def update(self, level_width):
        """更新武器管理器"""
        self.weapons.update()
        
        # 定期生成武器
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            # 随机生成武器
            if len(self.weapons) < 5:  # 限制场上武器数量
                self.spawn_weapon(level_width)
    
    def spawn_weapon(self, level_width):
        """在随机位置生成武器"""
        weapon_type = random.choice(self.available_weapons)
        weapon_image = self.weapon_images.get(weapon_type)
        
        if weapon_image is None:
            return
        
        # 随机位置（在屏幕可见范围内
        x = random.randint(100, level_width - 100)
        y = GROUND_Y - 50  # 从空中掉落
        
        weapon = Weapon(x, y, weapon_type, weapon_image)
        self.weapons.add(weapon)
    
    def check_pickup(self, player):
        """检查玩家是否可以拾取武器"""
        for weapon in self.weapons:
            if player.rect.colliderect(weapon.rect):
                # 玩家拾取武器
                player.pickup_weapon(weapon.weapon_type, weapon.durability)
                self.weapons.remove(weapon)
                return True
        return False
    
    def draw(self, surface, camera_x=0):
        """绘制所有武器"""
        for weapon in self.weapons:
            weapon.draw(surface, camera_x)
    
    def clear(self):
        """清除所有武器"""
        self.weapons.empty()
        self.spawn_timer = 0


class DroppedWeapon(Weapon):
    """敌人掉落的武器"""
    
    def __init__(self, x, y, weapon_type, weapon_image):
        super().__init__(x, y, weapon_type, weapon_image)
        # 掉落时给一个向上的初速度
        self.velocity_y = -8
        self.on_ground = False
    
    def update(self):
        """更新掉落武器"""
        super().update()
        # 掉落的武器在地面上停留一段时间后消失
        if self.on_ground:
            if not hasattr(self, 'despawn_timer'):
                self.despawn_timer = 600  # 约10秒
            self.despawn_timer -= 1
            if self.despawn_timer <= 0:
                self.kill()
