# -*- coding: utf-8 -*-
"""双截龙 - 横版清关格斗游戏主入口"""

import pygame
import sys

# 初始化Pygame
pygame.init()
pygame.font.init()
pygame.mixer.init()

# 导入游戏模块
from config import *
from assets_generator import AssetGenerator
from player import Player
from enemy import Enemy, Boss
from weapon import WeaponManager
from collision_manager import CollisionManager, ParticleManager
from ui_system import UISystem
from level_system import LevelManager


class Game:
    """游戏主类"""
    
    def __init__(self):
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        
        # 游戏时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.game_state = 'menu'  # menu, playing, paused, game_over, victory
        self.running = True
        
        # 生成游戏素材
        self.asset_generator = AssetGenerator()
        self.assets = self.asset_generator.generate_all_assets()
        
        # 游戏对象
        self.player = None
        self.enemies = []
        self.weapon_manager = None
        self.collision_manager = None
        self.particle_manager = None
        self.ui_system = None
        self.level_manager = None
        
        # 输入状态
        self.keys = None
        self.previous_keys = None
        
        # 相机
        self.camera_x = 0
        
        # 初始化游戏组件
        self.init_game()
    
    def init_game(self):
        """初始化游戏组件"""
        # UI系统
        self.ui_system = UISystem(self.assets.get('ui', {}))
        self.ui_system.init_fonts()
        
        # 粒子管理器
        self.particle_manager = ParticleManager()
        
        # 碰撞管理器
        self.collision_manager = CollisionManager()
    
    def start_new_game(self):
        """开始新游戏"""
        # 创建玩家
        self.player = Player(100, GROUND_Y - 80, self.assets.get('player', {}))
        
        # 武器管理器
        self.weapon_manager = WeaponManager(self.assets.get('weapons', {}))
        
        # 关卡管理器
        self.level_manager = LevelManager(
            self.assets.get('enemy', {}),
            self.assets.get('boss', {}),
            self.assets.get('weapons', {}),
            self.assets
        )
        self.level_manager.start_new_game()
        
        # 重置粒子
        self.particle_manager.clear()
        
        # 设置游戏状态
        self.game_state = 'playing'
        self.camera_x = 0
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # 键盘按下事件
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                
                # 暂停
                if event.key == pygame.K_p and self.game_state == 'playing':
                    self.game_state = 'paused'
                elif event.key == pygame.K_p and self.game_state == 'paused':
                    self.game_state = 'playing'
                
                # 重新开始
                if event.key == pygame.K_r:
                    if self.game_state in ['game_over', 'victory']:
                        self.start_new_game()
                
                # 菜单开始游戏
                if event.key == pygame.K_RETURN and self.game_state == 'menu':
                    self.start_new_game()
                
                # 攻击输入（单次按下）
                if self.game_state == 'playing' and self.player:
                    # 检测攻击按键按下
                    if event.key in [pygame.K_j, pygame.K_z]:
                        self.player.input_punch = True
                    if event.key in [pygame.K_k, pygame.K_x]:
                        self.player.input_kick = True
            
            # 键盘松开事件
            if event.type == pygame.KEYUP:
                if self.player:
                    if event.key in [pygame.K_j, pygame.K_z]:
                        self.player.input_punch = False
                    if event.key in [pygame.K_k, pygame.K_x]:
                        self.player.input_kick = False
    
    def update(self):
        """更新游戏状态"""
        if self.game_state == 'menu':
            self.update_menu()
        elif self.game_state == 'playing':
            self.update_playing()
        elif self.game_state == 'paused':
            pass  # 暂停状态不更新
        elif self.game_state in ['game_over', 'victory']:
            self.update_game_over()
    
    def update_menu(self):
        """更新菜单"""
        self.ui_system.update()
    
    def update_playing(self):
        """更新游戏进行中"""
        # 获取键盘输入
        self.keys = pygame.key.get_pressed()
        
        # 更新UI
        self.ui_system.update()
        
        # 更新玩家
        if self.player:
            self.player.handle_input(self.keys)
            self.player.update()
        
        # 更新关卡管理器
        if self.level_manager:
            self.level_manager.update(self.player, self.weapon_manager, self.particle_manager)
            
            # 获取相机位置
            self.camera_x = self.level_manager.get_camera_x()
            
            # 检查关卡完成
            if self.level_manager.level_complete:
                if not self.level_manager.next_level():
                    # 游戏通关
                    self.game_state = 'victory'
        
        # 更新武器管理器
        if self.weapon_manager:
            self.weapon_manager.update(LEVEL_WIDTH)
            
            # 检查武器拾取
            if self.player:
                self.weapon_manager.check_pickup(self.player)
        
        # 碰撞检测
        self.handle_collisions()
        
        # 更新粒子
        self.particle_manager.update()
        
        # 检查游戏结束
        if self.player and self.player.is_dead:
            if self.player.lives > 0:
                self.player.respawn()
            else:
                self.game_state = 'game_over'
        
        # 保存按键状态
        self.previous_keys = self.keys
    
    def handle_collisions(self):
        """处理所有碰撞"""
        if not self.player or not self.collision_manager:
            return
        
        # 获取活跃敌人
        active_enemies = []
        if self.level_manager and self.level_manager.current_level:
            active_enemies = self.level_manager.current_level.get_active_enemies()
        
        # 玩家攻击敌人
        hit_enemies = self.collision_manager.check_player_attack_enemies(self.player, active_enemies)
        
        for enemy in hit_enemies:
            # 创建打击特效
            is_critical = self.player.combo_count >= 3
            self.particle_manager.create_hit_effect(enemy.rect.centerx, enemy.rect.centery, is_critical)
            
            # 如果敌人死亡
            if enemy.is_dead:
                pass  # 分数等在关卡系统处理
        
        # 敌人攻击玩家
        enemies_without_boss = [e for e in active_enemies if not isinstance(e, Boss)]
        if self.collision_manager.check_enemy_attack_player(enemies_without_boss, self.player):
            self.ui_system.trigger_damage_flash()
        
        # Boss攻击玩家
        boss = None
        if self.level_manager and self.level_manager.current_level:
            boss = self.level_manager.current_level.boss
        
        if boss and self.collision_manager.check_boss_attack_player(boss, self.player):
            self.ui_system.trigger_damage_flash()
        
        # 敌人之间的碰撞
        self.collision_manager.check_enemy_collisions(active_enemies)
        
        # 边界检测
        self.collision_manager.check_player_bounds(self.player, LEVEL_WIDTH)
        self.collision_manager.check_enemy_bounds(active_enemies, LEVEL_WIDTH)
    
    def update_game_over(self):
        """更新游戏结束/胜利"""
        self.ui_system.update()
    
    def draw(self):
        """绘制游戏画面"""
        # 填充背景
        self.screen.fill(BLACK)
        
        if self.game_state == 'menu':
            self.draw_menu()
        elif self.game_state in ['playing', 'paused']:
            self.draw_playing()
            if self.game_state == 'paused':
                self.ui_system.draw_pause(self.screen)
        elif self.game_state == 'game_over':
            self.draw_playing()  # 先绘制游戏画面
            self.draw_game_over()
        elif self.game_state == 'victory':
            self.draw_playing()  # 先绘制游戏画面
            self.draw_victory()
        
        # 更新显示
        pygame.display.flip()
    
    def draw_menu(self):
        """绘制菜单"""
        # 渐变背景
        for y in range(SCREEN_HEIGHT):
            color = (0, 0, int(y / SCREEN_HEIGHT * 100))
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # 标题
        if self.ui_system.font_large:
            title_text = self.ui_system.font_large.render("双截龙", True, RED)
            text_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
            self.screen.blit(title_text, text_rect)
        
        if self.ui_system.font_medium:
            subtitle = self.ui_system.font_medium.render("横版清关格斗", True, ORANGE)
            text_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60))
            self.screen.blit(subtitle, text_rect)
            
            # 开始提示
            start_text = self.ui_system.font_medium.render("按 回车 开始游戏", True, WHITE)
            text_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            if self.ui_system.flash_visible:
                self.screen.blit(start_text, text_rect)
        
        # 操作说明
        if self.ui_system.font_small:
            instructions = [
                "操作说明：",
                "方向键/WASD - 移动",
                "空格键 - 跳跃",
                "J/Z - 拳击",
                "K/X - 踢腿",
                "P - 暂停"
            ]
            
            for i, text in enumerate(instructions):
                instr_text = self.ui_system.font_small.render(text, True, LIGHT_GRAY)
                self.screen.blit(instr_text, (50, SCREEN_HEIGHT - 200 + i * 25))
    
    def draw_playing(self):
        """绘制游戏进行中"""
        # 绘制关卡背景和敌人
        if self.level_manager:
            self.level_manager.draw(self.screen)
            
            # 绘制过渡
            self.level_manager.draw_transition(self.screen)
        
        # 绘制武器
        if self.weapon_manager:
            self.weapon_manager.draw(self.screen, self.camera_x)
        
        # 绘制玩家
        if self.player:
            self.player.draw(self.screen, self.camera_x)
        
        # 绘制粒子
        if self.particle_manager:
            self.particle_manager.draw(self.screen, self.camera_x)
        
        # 绘制UI
        self.draw_ui()
        
        # 受伤闪烁
        self.ui_system.draw_damage_flash(self.screen)
    
    def draw_ui(self):
        """绘制UI元素"""
        if not self.player or not self.ui_system:
            return
        
        # 玩家血条
        self.ui_system.draw_player_hp(self.screen, self.player)
        
        # 分数
        self.ui_system.draw_score(self.screen, self.player)
        
        # 关卡
        if self.level_manager:
            self.ui_system.draw_level(self.screen, self.level_manager.current_level_num)
            
            # Boss血条
            if self.level_manager.current_level and self.level_manager.current_level.boss:
                self.ui_system.draw_boss_hp(self.screen, self.level_manager.current_level.boss)
            
            # 敌人数量
            enemies_left = self.level_manager.current_level.get_enemies_left() if self.level_manager.current_level else 0
            self.ui_system.draw_enemy_count(self.screen, enemies_left)
        
        # 连击
        self.ui_system.draw_combo(self.screen, self.player)
        
        # 武器信息
        self.ui_system.draw_weapon_info(self.screen, self.player)
    
    def draw_game_over(self):
        """绘制游戏结束"""
        if self.player:
            self.ui_system.draw_game_over(self.screen, self.player.score)
    
    def draw_victory(self):
        """绘制胜利"""
        if self.player:
            self.ui_system.draw_victory(self.screen, self.player.score)
    
    def run(self):
        """游戏主循环"""
        while self.running:
            # 处理事件
            self.handle_events()
            
            # 更新游戏
            self.update()
            
            # 绘制画面
            self.draw()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出游戏
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    game = Game()
    game.run()


if __name__ == '__main__':
    main()
