# -*- coding: utf-8 -*-
"""碰撞检测管理器"""

import pygame
from config import *

class CollisionManager:
    """碰撞检测管理器"""
    
    def __init__(self):
        pass
    
    def check_player_attack_enemies(self, player, enemies):
        """检测玩家攻击是否命中敌人"""
        if not player.is_attacking or not player.attack_hitbox or player.has_hit:
            return []
        
        hit_enemies = []
        
        for enemy in enemies:
            if enemy.is_dead:
                continue
            
            # 简单的碰撞检测
            if player.attack_hitbox.colliderect(enemy.rect):
                # 命中
                damage = player.get_attack_damage()
                
                # 连招加成
                if player.combo_count >= 2:
                    damage += (player.combo_count - 1) * 10
                
                # 武器消耗
                if player.weapon:
                    player.use_weapon()
                
                # 应用伤害
                knockback = PLAYER_KNOCKBACK * player.facing
                stun_time = ENEMY_HIT_STUN
                
                if enemy.take_damage(damage, knockback, stun_time):
                    hit_enemies.append(enemy)
                    player.has_hit = True
                    
                    # 连招奖励
                    if player.combo_count > 1:
                        player.add_score(SCORE_COMBO_BONUS)
        
        return hit_enemies
    
    def check_enemy_attack_player(self, enemies, player):
        """检测敌人攻击是否命中玩家"""
        if player.is_dead or player.is_invincible:
            return False
        
        for enemy in enemies:
            if enemy.is_dead or not enemy.is_attacking or not enemy.attack_hitbox or enemy.has_hit:
                continue
            
            if enemy.attack_hitbox.colliderect(player.rect):
                # 玩家被命中
                damage = enemy.get_attack_damage()
                knockback = ENEMY_KNOCKBACK * enemy.facing
                stun_time = PLAYER_HIT_STUN
                
                if player.take_damage(damage, knockback, stun_time):
                    enemy.has_hit = True
                    return True
        
        return False
    
    def check_boss_attack_player(self, boss, player):
        """检测Boss攻击是否命中玩家"""
        if player.is_dead or player.is_invincible:
            return False
        
        if not boss or boss.is_dead or not boss.is_attacking or not boss.attack_hitbox or boss.has_hit:
            return False
        
        if boss.attack_hitbox.colliderect(player.rect):
            damage = boss.get_attack_damage()
            knockback = BOSS_KNOCKBACK * boss.facing
            stun_time = PLAYER_HIT_STUN
            
            if player.take_damage(damage, knockback, stun_time):
                boss.has_hit = True
                return True
        
        return False
    
    def check_enemy_collisions(self, enemies):
        """检测敌人之间的碰撞，防止重叠"""
        for i, enemy1 in enumerate(enemies):
            if enemy1.is_dead:
                continue
            
            for j, enemy2 in enumerate(enemies):
                if i >= j or enemy2.is_dead:
                    continue
                
                if enemy1.rect.colliderect(enemy2.rect):
                    # 简单的分离
                    dx = enemy1.rect.centerx - enemy2.rect.centerx
                    
                    if dx > 0:
                        enemy1.rect.x += 2
                        enemy2.rect.x -= 2
                    else:
                        enemy1.rect.x -= 2
                        enemy2.rect.x += 2
    
    def check_player_bounds(self, player, level_width):
        """检测玩家边界限制"""
        # 左边界
        if player.rect.left < 0:
            player.rect.left = 0
            player.velocity_x = 0
        
        # 右边界
        if player.rect.right > level_width:
            player.rect.right = level_width
            player.velocity_x = 0
    
    def check_enemy_bounds(self, enemies, level_width):
        """检测敌人边界限制"""
        for enemy in enemies:
            if enemy.is_dead:
                continue
            
            if enemy.rect.left < 0:
                enemy.rect.left = 0
                enemy.velocity_x = 0
            
            if enemy.rect.right > level_width:
                enemy.rect.right = level_width
                enemy.velocity_x = 0


class ParticleEffect(pygame.sprite.Sprite):
    """粒子效果（打击特效）"""
    
    def __init__(self, x, y, effect_type='hit'):
        super().__init__()
        self.effect_type = effect_type
        self.lifetime = 20
        self.timer = 0
        
        # 创建效果图像
        self.image = self._create_effect_image()
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        
        # 动画参数
        self.scale = 1.0
        self.alpha = 255
    
    def _create_effect_image(self):
        """创建特效图像"""
        size = 40
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        if self.effect_type == 'hit':
            # 打击效果 - 星形
            color = YELLOW
            pygame.draw.circle(surface, color, (size//2, size//2), 15)
            pygame.draw.circle(surface, WHITE, (size//2, size//2), 10)
        elif self.effect_type == 'critical':
            # 暴击效果
            color = RED
            pygame.draw.polygon(surface, color, [
                (size//2, 0), (size, size//2), (size//2, size), (0, size//2)
            ])
            pygame.draw.polygon(surface, ORANGE, [
                (size//2, 8), (size-8, size//2), (size//2, size-8), (8, size//2)
            ])
        elif self.effect_type == 'death':
            # 死亡效果
            color = GRAY
            for i in range(8):
                angle = i * 45
                import math
                x = size//2 + int(math.cos(math.radians(angle)) * 15)
                y = size//2 + int(math.sin(math.radians(angle)) * 15)
                pygame.draw.circle(surface, color, (x, y), 5)
        
        return surface
    
    def update(self):
        """更新粒子"""
        self.timer += 1
        
        # 缩放动画
        self.scale = 1.0 + (self.timer / self.lifetime) * 0.5
        
        # 淡出
        self.alpha = 255 - int((self.timer / self.lifetime) * 255)
        
        if self.timer >= self.lifetime:
            self.kill()
    
    def draw(self, surface, camera_x=0):
        """绘制粒子"""
        if self.alpha <= 0:
            return
        
        # 缩放图像
        scaled_size = int(self.image.get_width() * self.scale)
        scaled_image = pygame.transform.scale(self.image, (scaled_size, scaled_size))
        
        # 设置透明度
        scaled_image.set_alpha(self.alpha)
        
        # 居中绘制
        draw_x = self.rect.centerx - camera_x - scaled_size // 2
        draw_y = self.rect.centery - scaled_size // 2
        
        surface.blit(scaled_image, (draw_x, draw_y))


class ParticleManager:
    """粒子管理器"""
    
    def __init__(self):
        self.particles = pygame.sprite.Group()
    
    def create_hit_effect(self, x, y, is_critical=False):
        """创建打击效果"""
        effect_type = 'critical' if is_critical else 'hit'
        particle = ParticleEffect(x, y, effect_type)
        self.particles.add(particle)
    
    def create_death_effect(self, x, y):
        """创建死亡效果"""
        particle = ParticleEffect(x, y, 'death')
        self.particles.add(particle)
    
    def update(self):
        """更新所有粒子"""
        self.particles.update()
    
    def draw(self, surface, camera_x=0):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(surface, camera_x)
    
    def clear(self):
        """清除所有粒子"""
        self.particles.empty()
