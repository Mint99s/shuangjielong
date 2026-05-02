# -*- coding: utf-8 -*-
"""UI系统"""

import pygame
from config import *

class UISystem:
    """UI系统"""
    
    def __init__(self, ui_images):
        self.ui_images = ui_images
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        
        # 闪烁效果
        self.flash_timer = 0
        self.flash_visible = True
        
        # 连击显示
        self.combo_display_timer = 0
        self.last_combo_count = 0
        
        # 受伤闪烁
        self.damage_flash_timer = 0
    
    def init_fonts(self):
        """初始化字体"""
        # 尝试使用支持中文的字体
        chinese_fonts = ['microsoftyahei', 'simhei', 'simsun', 'msyh', 'arial']
        
        font_large = None
        font_medium = None
        font_small = None
        
        for font_name in chinese_fonts:
            try:
                test_font = pygame.font.SysFont(font_name, 24)
                # 测试是否能渲染中文
                test_surface = test_font.render('测试', True, WHITE)
                # 如果能创建表面，说明字体可用
                font_large = pygame.font.SysFont(font_name, 48, bold=True)
                font_medium = pygame.font.SysFont(font_name, 32, bold=True)
                font_small = pygame.font.SysFont(font_name, 24)
                break
            except:
                continue
        
        # 如果没有找到合适的字体，使用默认字体
        if font_large is None:
            font_large = pygame.font.Font(None, 48)
            font_medium = pygame.font.Font(None, 32)
            font_small = pygame.font.Font(None, 24)
        
        self.font_large = font_large
        self.font_medium = font_medium
        self.font_small = font_small
    
    def update(self):
        """更新UI状态"""
        # 闪烁计时器
        self.flash_timer += 1
        if self.flash_timer >= 30:
            self.flash_timer = 0
            self.flash_visible = not self.flash_visible
        
        # 连击显示计时器
        if self.combo_display_timer > 0:
            self.combo_display_timer -= 1
        
        # 受伤闪烁
        if self.damage_flash_timer > 0:
            self.damage_flash_timer -= 1
    
    def draw_player_hp(self, surface, player, x=20, y=20):
        """绘制玩家血条"""
        if self.font_medium is None:
            self.init_fonts()
        
        # 绘制文字标签
        name_text = self.font_medium.render("玩家", True, WHITE)
        surface.blit(name_text, (x, y - 5))
        
        # 血条背景
        bar_width = 200
        bar_height = 20
        bar_bg = pygame.Rect(x, y + 25, bar_width, bar_height)
        pygame.draw.rect(surface, DARK_GRAY, bar_bg)
        pygame.draw.rect(surface, BLACK, bar_bg, 2)
        
        # 血条填充
        hp_percent = player.current_hp / player.max_hp
        fill_width = int((bar_width - 4) * hp_percent)
        
        # 根据血量改变颜色
        if hp_percent > 0.6:
            hp_color = GREEN
        elif hp_percent > 0.3:
            hp_color = YELLOW
        else:
            hp_color = RED
            # 低血量闪烁
            if self.flash_visible:
                hp_color = WHITE
        
        if fill_width > 0:
            bar_fill = pygame.Rect(x + 2, y + 27, fill_width, bar_height - 4)
            pygame.draw.rect(surface, hp_color, bar_fill)
        
        # 血量数值
        hp_text = self.font_small.render(f"{player.current_hp}/{player.max_hp}", True, WHITE)
        surface.blit(hp_text, (x + bar_width + 10, y + 25))
        
        # 生命数
        lives_text = self.font_small.render(f"生命: {player.lives}", True, WHITE)
        surface.blit(lives_text, (x, y + 50))
    
    def draw_boss_hp(self, surface, boss, x=200, y=20):
        """绘制Boss血条"""
        if boss is None or boss.is_dead:
            return
        
        if self.font_medium is None:
            self.init_fonts()
        
        # Boss名称
        name_text = self.font_medium.render("BOSS", True, RED)
        text_rect = name_text.get_rect(centerx=SCREEN_WIDTH // 2, y=y - 5)
        surface.blit(name_text, text_rect)
        
        # 血条背景
        bar_width = 400
        bar_height = 30
        bar_x = (SCREEN_WIDTH - bar_width) // 2
        bar_bg = pygame.Rect(bar_x, y + 25, bar_width, bar_height)
        pygame.draw.rect(surface, DARK_GRAY, bar_bg)
        pygame.draw.rect(surface, BLACK, bar_bg, 3)
        
        # 血条填充
        hp_percent = boss.current_hp / boss.max_hp
        fill_width = int((bar_width - 6) * hp_percent)
        
        # Boss血条颜色
        if boss.phase >= 3:
            hp_color = PURPLE
        elif boss.phase >= 2:
            hp_color = ORANGE
        else:
            hp_color = RED
        
        if fill_width > 0:
            bar_fill = pygame.Rect(bar_x + 3, y + 28, fill_width, bar_height - 6)
            pygame.draw.rect(surface, hp_color, bar_fill)
        
        # 阶段指示
        phase_text = self.font_small.render(f"阶段 {boss.phase}", True, WHITE)
        surface.blit(phase_text, (bar_x, y + 60))
        
        # 血量数值
        hp_text = self.font_small.render(f"{boss.current_hp}/{boss.max_hp}", True, WHITE)
        text_rect = hp_text.get_rect(centerx=SCREEN_WIDTH // 2, y=y + 28)
        surface.blit(hp_text, text_rect)
    
    def draw_score(self, surface, player, x=SCREEN_WIDTH - 200, y=20):
        """绘制分数"""
        if self.font_medium is None:
            self.init_fonts()
        
        score_text = self.font_medium.render(f"分数: {player.score}", True, YELLOW)
        surface.blit(score_text, (x, y))
    
    def draw_level(self, surface, current_level, x=SCREEN_WIDTH // 2, y=20):
        """绘制关卡信息"""
        if self.font_medium is None:
            self.init_fonts()
        
        level_text = self.font_medium.render(f"第 {current_level} 关", True, CYAN)
        text_rect = level_text.get_rect(centerx=x, y=y)
        surface.blit(level_text, text_rect)
    
    def draw_combo(self, surface, player, x=SCREEN_WIDTH // 2, y=100):
        """绘制连击"""
        if self.font_large is None:
            self.init_fonts()
        
        # 更新连击显示计时器
        if player.combo_count > 1 and player.combo_count != self.last_combo_count:
            self.combo_display_timer = 90  # 显示1.5秒
            self.last_combo_count = player.combo_count
        
        if self.combo_display_timer > 0 and self.last_combo_count > 1:
            combo_text = self.font_large.render(f"{self.last_combo_count} 连击!", True, ORANGE)
            text_rect = combo_text.get_rect(centerx=x, y=y)
            
            # 闪烁效果
            if self.combo_display_timer > 60 or self.flash_visible:
                surface.blit(combo_text, text_rect)
    
    def draw_weapon_info(self, surface, player, x=20, y=100):
        """绘制武器信息"""
        if player.weapon is None:
            return
        
        if self.font_small is None:
            self.init_fonts()
        
        weapon_names = {
            'bat': '棒球棍',
            'knife': '小刀',
            'bottle': '瓶子'
        }
        
        weapon_name = weapon_names.get(player.weapon, player.weapon)
        weapon_text = self.font_small.render(f"武器: {weapon_name}", True, WHITE)
        surface.blit(weapon_text, (x, y))
        
        durability_text = self.font_small.render(f"耐久: {player.weapon_durability}", True, WHITE)
        surface.blit(durability_text, (x, y + 25))
    
    def draw_enemy_count(self, surface, enemies_left, x=20, y=130):
        """绘制剩余敌人数量"""
        if self.font_small is None:
            self.init_fonts()
        
        count_text = self.font_small.render(f"敌人: {enemies_left}", True, WHITE)
        surface.blit(count_text, (x, y))
    
    def draw_game_over(self, surface, score, x=SCREEN_WIDTH // 2, y=SCREEN_HEIGHT // 2):
        """绘制游戏结束界面"""
        if self.font_large is None or self.font_medium is None:
            self.init_fonts()
        
        # 游戏结束文字
        game_over_text = self.font_large.render("游戏结束", True, RED)
        text_rect = game_over_text.get_rect(centerx=x, y=y - 50)
        surface.blit(game_over_text, text_rect)
        
        # 最终分数
        score_text = self.font_medium.render(f"最终分数: {score}", True, YELLOW)
        text_rect = score_text.get_rect(centerx=x, y=y + 20)
        surface.blit(score_text, text_rect)
        
        # 重新开始提示
        restart_text = self.font_small.render("按 R 重新开始", True, WHITE)
        text_rect = restart_text.get_rect(centerx=x, y=y + 80)
        if self.flash_visible:
            surface.blit(restart_text, text_rect)
    
    def draw_victory(self, surface, score, x=SCREEN_WIDTH // 2, y=SCREEN_HEIGHT // 2):
        """绘制胜利界面"""
        if self.font_large is None or self.font_medium is None:
            self.init_fonts()
        
        # 胜利文字
        victory_text = self.font_large.render("恭喜通关!", True, GREEN)
        text_rect = victory_text.get_rect(centerx=x, y=y - 50)
        surface.blit(victory_text, text_rect)
        
        # 最终分数
        score_text = self.font_medium.render(f"最终分数: {score}", True, YELLOW)
        text_rect = score_text.get_rect(centerx=x, y=y + 20)
        surface.blit(score_text, text_rect)
        
        # 重新开始提示
        restart_text = self.font_small.render("按 R 重新开始", True, WHITE)
        text_rect = restart_text.get_rect(centerx=x, y=y + 80)
        if self.flash_visible:
            surface.blit(restart_text, text_rect)
    
    def draw_pause(self, surface, x=SCREEN_WIDTH // 2, y=SCREEN_HEIGHT // 2):
        """绘制暂停界面"""
        if self.font_large is None:
            self.init_fonts()
        
        pause_text = self.font_large.render("游戏暂停", True, WHITE)
        text_rect = pause_text.get_rect(centerx=x, y=y)
        surface.blit(pause_text, text_rect)
        
        # 继续提示
        if self.font_small:
            resume_text = self.font_small.render("按 P 继续", True, WHITE)
            text_rect = resume_text.get_rect(centerx=x, y=y + 50)
            surface.blit(resume_text, text_rect)
    
    def draw_damage_flash(self, surface):
        """绘制受伤闪烁效果"""
        if self.damage_flash_timer > 0:
            # 创建半透明红色覆盖层
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surface.fill(RED)
            alpha = int((self.damage_flash_timer / 30) * 128)  # 最多半透明
            flash_surface.set_alpha(alpha)
            surface.blit(flash_surface, (0, 0))
    
    def trigger_damage_flash(self):
        """触发受伤闪烁"""
        self.damage_flash_timer = 30
