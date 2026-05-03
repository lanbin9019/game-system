import pygame
import random
import sys

# 初始化Pygame
pygame.init()

# 游戏常量
WIDTH = 480
HEIGHT = 700
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)

# 创建游戏窗口
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("雷霆战机")
clock = pygame.time.Clock()

# 字体设置
font_name = pygame.font.match_font('arial')
def draw_text(surf, text, size, x, y, color=WHITE):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)

# 玩家飞机类
class Player(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((50, 40))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.speedy = 0
        self.score = 0
        self.total_score = 0
        self.experience = 0
        self.level = 1
        self.experience_to_next = 100
        self.hp = 100
        self.max_hp = 100
        self.shoot_delay = 500
        self.last_shot = pygame.time.get_ticks()
        self.bullet_power = 10
        self.bullet_count = 1

    def update(self):
        # 鼠标控制
        mouse_pos = pygame.mouse.get_pos()
        self.rect.centerx = mouse_pos[0]
        self.rect.centery = mouse_pos[1]
        
        # 边界检查
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT
        if self.rect.top < 0:
            self.rect.top = 0
        
        # 自动射击
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot()

    def shoot(self):
        if self.bullet_count == 1:
            bullet = Bullet(self.rect.centerx, self.rect.top, self.bullet_power)
            all_sprites.add(bullet)
            bullets.add(bullet)
        elif self.bullet_count == 2:
            bullet1 = Bullet(self.rect.centerx - 15, self.rect.top, self.bullet_power)
            bullet2 = Bullet(self.rect.centerx + 15, self.rect.top, self.bullet_power)
            all_sprites.add(bullet1)
            all_sprites.add(bullet2)
            bullets.add(bullet1)
            bullets.add(bullet2)
        elif self.bullet_count >= 3:
            bullet1 = Bullet(self.rect.centerx - 20, self.rect.top, self.bullet_power)
            bullet2 = Bullet(self.rect.centerx, self.rect.top, self.bullet_power)
            bullet3 = Bullet(self.rect.centerx + 20, self.rect.top, self.bullet_power)
            all_sprites.add(bullet1)
            all_sprites.add(bullet2)
            all_sprites.add(bullet3)
            bullets.add(bullet1)
            bullets.add(bullet2)
            bullets.add(bullet3)

    def gain_experience(self, exp):
        self.experience += exp
        if self.experience >= self.experience_to_next:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.experience -= self.experience_to_next
        self.experience_to_next = int(self.experience_to_next * 1.5)
        self.bullet_power += 5
        if self.level % 2 == 0 and self.bullet_count < 3:
            self.bullet_count += 1
        self.hp = self.max_hp

# 子弹类
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, power=10):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((10, 20))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -10
        self.power = power

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()

# 敌人子弹类
class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((8, 16))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.top = y
        self.rect.centerx = x
        self.speedy = 7

    def update(self):
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT:
            self.kill()

# 普通敌人类
class Enemy(pygame.sprite.Sprite):
    def __init__(self, level=1):
        pygame.sprite.Sprite.__init__(self)
        self.size = random.randint(20, 40)
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(0, WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speedy = random.randrange(1, 5)
        self.speedx = random.randrange(-3, 3)
        self.hp = 20 + level * 10
        self.max_hp = self.hp
        self.points = self.max_hp
        self.exp_value = self.max_hp // 2
        self.level = level
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = 2000 - level * 100
        if self.shoot_delay < 500:
            self.shoot_delay = 500

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(0, WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.speedy = random.randrange(1, 5)
        
        # 敌人射击
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot()

    def shoot(self):
        bullet = EnemyBullet(self.rect.centerx, self.rect.bottom)
        all_sprites.add(bullet)
        enemy_bullets.add(bullet)

# Boss类
class Boss(pygame.sprite.Sprite):
    def __init__(self, level):
        pygame.sprite.Sprite.__init__(self)
        self.level = level
        self.image = pygame.Surface((100, 80))
        self.image.fill(PURPLE)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.y = -100
        self.speedy = 2
        self.speedx = 5
        self.hp = 500 + level * 200
        self.max_hp = self.hp
        self.points = self.max_hp * 2
        self.exp_value = self.max_hp
        self.direction = 1
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = 1000 - level * 50
        if self.shoot_delay < 300:
            self.shoot_delay = 300
        self.last_special_shot = pygame.time.get_ticks()
        self.special_shot_delay = 3000

    def update(self):
        # 入场动画
        if self.rect.y < 50:
            self.rect.y += self.speedy
        else:
            # 左右移动
            self.rect.x += self.speedx * self.direction
            if self.rect.right >= WIDTH or self.rect.left <= 0:
                self.direction *= -1
        
        # Boss射击
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            self.shoot()
        
        # Boss特殊攻击
        if now - self.last_special_shot > self.special_shot_delay:
            self.last_special_shot = now
            self.special_attack()

    def shoot(self):
        for i in range(3):
            bullet = EnemyBullet(self.rect.centerx + (i - 1) * 30, self.rect.bottom)
            all_sprites.add(bullet)
            enemy_bullets.add(bullet)

    def special_attack(self):
        for i in range(5):
            bullet = EnemyBullet(self.rect.centerx + (i - 2) * 40, self.rect.bottom)
            bullet.speedy = 5
            all_sprites.add(bullet)
            enemy_bullets.add(bullet)

# 敌人生成函数
def spawn_enemy(level):
    enemy = Enemy(level)
    all_sprites.add(enemy)
    enemies.add(enemy)

# Boss生成函数
def spawn_boss(level):
    global boss
    boss = Boss(level)
    all_sprites.add(boss)
    bosses.add(boss)

# 绘制血条
def draw_hp_bar(surf, x, y, hp, max_hp, color=GREEN, back_color=RED):
    if hp < 0:
        hp = 0
    bar_length = 100
    bar_height = 10
    fill = (hp / max_hp) * bar_length
    outline_rect = pygame.Rect(x, y, bar_length, bar_height)
    fill_rect = pygame.Rect(x, y, fill, bar_height)
    pygame.draw.rect(surf, back_color, outline_rect)
    pygame.draw.rect(surf, color, fill_rect)
    pygame.draw.rect(surf, WHITE, outline_rect, 2)

# 绘制经验条
def draw_exp_bar(surf, x, y, exp, exp_to_next):
    if exp_to_next == 0:
        return
    bar_length = 100
    bar_height = 5
    fill = (exp / exp_to_next) * bar_length
    outline_rect = pygame.Rect(x, y, bar_length, bar_height)
    fill_rect = pygame.Rect(x, y, fill, bar_height)
    pygame.draw.rect(surf, BLUE, fill_rect)
    pygame.draw.rect(surf, WHITE, outline_rect, 1)

# 开始界面
def show_start_screen():
    screen.fill(BLACK)
    draw_text(screen, "雷霆战机", 64, WIDTH / 2, HEIGHT / 4, YELLOW)
    draw_text(screen, "用鼠标控制飞机移动", 22, WIDTH / 2, HEIGHT / 2)
    draw_text(screen, "自动射击，击杀敌人得分", 22, WIDTH / 2, HEIGHT / 2 + 40)
    draw_text(screen, "按任意键开始", 18, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP or event.type == pygame.MOUSEBUTTONUP:
                waiting = False

# 游戏结束界面
def show_game_over_screen(score, level, total_score):
    screen.fill(BLACK)
    draw_text(screen, "游戏结束", 64, WIDTH / 2, HEIGHT / 4, RED)
    draw_text(screen, "最终等级: " + str(level), 22, WIDTH / 2, HEIGHT / 2 - 40)
    draw_text(screen, "本局得分: " + str(score), 22, WIDTH / 2, HEIGHT / 2)
    draw_text(screen, "总得分: " + str(total_score), 28, WIDTH / 2, HEIGHT / 2 + 40, YELLOW)
    draw_text(screen, "按任意键重新开始", 18, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP or event.type == pygame.MOUSEBUTTONUP:
                waiting = False

# 关卡系统
class LevelSystem:
    def __init__(self):
        self.current_level = 1
        self.enemies_killed = 0
        self.enemies_to_kill = 10
        self.boss_spawned = False
        self.boss_defeated = False
        self.level_backgrounds = [BLACK, (20, 20, 40), (40, 20, 20), (20, 40, 40), (30, 30, 50)]
        self.current_background = self.level_backgrounds[0]

    def update(self, enemies_killed):
        self.enemies_killed = enemies_killed
        
        # 检查是否该生成Boss
        if self.enemies_killed >= self.enemies_to_kill and not self.boss_spawned:
            self.boss_spawned = True
            spawn_boss(self.current_level)
        
        # 检查Boss是否被击败
        if self.boss_spawned and len(bosses) == 0:
            self.boss_defeated = True
        
        # 进入下一关
        if self.boss_defeated:
            self.next_level()

    def next_level(self):
        self.current_level += 1
        self.enemies_killed = 0
        self.enemies_to_kill = 10 + self.current_level * 5
        self.boss_spawned = False
        self.boss_defeated = False
        self.current_background = self.level_backgrounds[self.current_level % len(self.level_backgrounds)]
        # 清除所有敌人和子弹
        for enemy in enemies:
            enemy.kill()
        for bullet in enemy_bullets:
            bullet.kill()

# 游戏主循环
def game_loop():
    global all_sprites, bullets, enemies, enemy_bullets, bosses
    
    # 初始化游戏组
    all_sprites = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    enemy_bullets = pygame.sprite.Group()
    bosses = pygame.sprite.Group()
    
    player = Player()
    all_sprites.add(player)
    
    level_system = LevelSystem()
    
    running = True
    game_over = False
    enemies_killed = 0
    
    # 敌人生成计时器
    enemy_spawn_delay = 1500
    last_enemy_spawn = pygame.time.get_ticks()
    
    while running:
        if game_over:
            player.total_score += player.score
            show_game_over_screen(player.score, player.level, player.total_score)
            # 重新开始游戏
            all_sprites = pygame.sprite.Group()
            bullets = pygame.sprite.Group()
            enemies = pygame.sprite.Group()
            enemy_bullets = pygame.sprite.Group()
            bosses = pygame.sprite.Group()
            
            player = Player()
            player.total_score = 0
            all_sprites.add(player)
            
            level_system = LevelSystem()
            enemies_killed = 0
            last_enemy_spawn = pygame.time.get_ticks()
            game_over = False
        
        # 保持循环运行在正确的速度
        clock.tick(FPS)
        
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # 生成敌人
        now = pygame.time.get_ticks()
        if now - last_enemy_spawn > enemy_spawn_delay and not level_system.boss_spawned:
            last_enemy_spawn = now
            spawn_enemy(level_system.current_level)
        
        # 更新关卡系统
        level_system.update(enemies_killed)
        
        # 更新所有精灵
        all_sprites.update()
        
        # 检查玩家子弹是否击中敌人
        hits = pygame.sprite.groupcollide(enemies, bullets, False, True)
        for enemy, bullet_list in hits.items():
            for bullet in bullet_list:
                enemy.hp -= bullet.power
                if enemy.hp <= 0:
                    player.score += enemy.points
                    player.total_score += enemy.points
                    player.gain_experience(enemy.exp_value)
                    enemy.kill()
                    enemies_killed += 1
        
        # 检查玩家子弹是否击中Boss
        hits = pygame.sprite.groupcollide(bosses, bullets, False, True)
        for boss, bullet_list in hits.items():
            for bullet in bullet_list:
                boss.hp -= bullet.power
                if boss.hp <= 0:
                    player.score += boss.points
                    player.total_score += boss.points
                    player.gain_experience(boss.exp_value)
                    boss.kill()
        
        # 检查敌人是否击中玩家
        hits = pygame.sprite.spritecollide(player, enemies, True)
        for hit in hits:
            player.hp -= 20
            if player.hp <= 0:
                game_over = True
        
        # 检查敌人子弹是否击中玩家
        hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
        for hit in hits:
            player.hp -= 10
            if player.hp <= 0:
                game_over = True
        
        # 检查Boss是否击中玩家
        hits = pygame.sprite.spritecollide(player, bosses, False)
        for hit in hits:
            player.hp -= 30
            if player.hp <= 0:
                game_over = True
        
        # 绘制/渲染
        screen.fill(level_system.current_background)
        all_sprites.draw(screen)
        
        # 绘制UI
        draw_text(screen, "分数: " + str(player.score), 18, WIDTH / 2, 10)
        draw_text(screen, "等级: " + str(player.level), 18, WIDTH - 80, 10)
        draw_text(screen, "关卡: " + str(level_system.current_level), 18, 80, 10)
        
        # 绘制血条和经验条
        draw_hp_bar(screen, 5, HEIGHT - 25, player.hp, player.max_hp)
        draw_exp_bar(screen, 5, HEIGHT - 35, player.experience, player.experience_to_next)
        
        # 如果有Boss，显示Boss血条
        for boss in bosses:
            draw_hp_bar(screen, WIDTH / 2 - 150, 40, boss.hp, boss.max_hp, RED, PURPLE)
            draw_text(screen, "BOSS", 14, WIDTH / 2, 20, RED)
        
        # 翻转显示缓冲区
        pygame.display.flip()

# 游戏主程序
def main():
    show_start_screen()
    game_loop()
    pygame.quit()

if __name__ == "__main__":
    main()
