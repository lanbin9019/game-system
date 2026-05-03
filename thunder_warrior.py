import pygame
import random
import sys

# 初始化Pygame
pygame.init()

# 游戏常量
WIDTH = 480
HEIGHT = 700
FPS = 30  # 降低整体游戏速度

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

# 字体设置 - 支持中文
def get_chinese_font(size):
    # 尝试多种中文字体
    font_names = ['simhei', 'microsoftyahei', 'simsun', 'msyh', 'dengxian']
    for font_name in font_names:
        try:
            font_path = pygame.font.match_font(font_name)
            if font_path:
                return pygame.font.Font(font_path, size)
        except:
            continue
    # 如果找不到中文字体，使用默认字体
    return pygame.font.Font(None, size)

def draw_text(surf, text, size, x, y, color=WHITE):
    font = get_chinese_font(size)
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
        self.speedy = -8  # 降低子弹速度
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
        self.speedy = 5  # 降低敌人子弹速度

    def update(self):
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT:
            self.kill()

# 普通敌人类
class Enemy(pygame.sprite.Sprite):
    def __init__(self, level_config):
        pygame.sprite.Sprite.__init__(self)
        self.level_config = level_config
        self.size = random.randint(20, 40)
        self.image = pygame.Surface((self.size, self.size))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(0, WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        base_speed = random.randrange(1, 3)
        self.speedy = int(base_speed * level_config["enemy_speed_multiplier"])  # 根据关卡配置调整速度
        self.speedx = 0  # 垂直方向，不左右移动
        base_hp = 30
        self.hp = int(base_hp * level_config["enemy_hp_multiplier"])
        self.max_hp = self.hp
        self.points = self.max_hp
        self.exp_value = self.max_hp // 2
        self.last_shot = None  # 初始化为None，表示还未开始射击计时
        self.shoot_delay = level_config["enemy_shoot_delay"]  # 根据关卡配置调整射击延迟
        self.has_entered_screen = False  # 标记是否已进入屏幕

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        
        # 检查是否已进入屏幕边缘（只要有任何一部分进入屏幕就立即射击）
        if not self.has_entered_screen and self.rect.bottom >= 0:
            self.has_entered_screen = True
            # 设置为 shoot_delay 之前的时间，这样第一次检查就能立即满足射击条件
            self.last_shot = pygame.time.get_ticks() - self.shoot_delay
        
        if self.rect.top > HEIGHT + 10:
            self.rect.x = random.randrange(0, WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            base_speed = random.randrange(1, 3)
            self.speedy = int(base_speed * self.level_config["enemy_speed_multiplier"])
            self.has_entered_screen = False  # 重置状态
            self.last_shot = None  # 重置射击计时
        
        # 敌人射击 - 只有进入屏幕后才开始射击
        if self.has_entered_screen and self.last_shot is not None:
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
    def __init__(self, level_config):
        pygame.sprite.Sprite.__init__(self)
        self.level_config = level_config
        self.image = pygame.Surface((100, 80))
        self.image.fill(PURPLE)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.y = -100
        self.speedy = 2
        self.speedx = 5
        base_hp = 500
        self.hp = int(base_hp * level_config["boss_hp_multiplier"])
        self.max_hp = self.hp
        self.points = self.max_hp * 2
        self.exp_value = self.max_hp
        self.direction = 1
        self.last_shot = None  # 初始化为None，表示还未开始射击计时
        self.shoot_delay = level_config["boss_shoot_delay"]  # 根据关卡配置调整射击延迟
        self.last_special_shot = None  # 初始化为None
        self.special_shot_delay = 3000
        self.has_entered_position = False  # 标记是否已到达指定位置

    def update(self):
        # 入场动画
        if self.rect.y < 50:
            self.rect.y += self.speedy
        else:
            # 到达位置后开始射击计时
            if not self.has_entered_position:
                self.has_entered_position = True
                self.last_shot = pygame.time.get_ticks()
                self.last_special_shot = pygame.time.get_ticks()
            
            # 左右移动
            self.rect.x += self.speedx * self.direction
            if self.rect.right >= WIDTH or self.rect.left <= 0:
                self.direction *= -1
        
        # Boss射击 - 只有到达位置后才开始射击
        if self.has_entered_position and self.last_shot is not None:
            now = pygame.time.get_ticks()
            if now - self.last_shot > self.shoot_delay:
                self.last_shot = now
                self.shoot()
        
        # Boss特殊攻击 - 只有到达位置后才开始攻击
        if self.has_entered_position and self.last_special_shot is not None:
            now = pygame.time.get_ticks()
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
def spawn_enemy(level_config):
    enemy = Enemy(level_config)
    all_sprites.add(enemy)
    enemies.add(enemy)

# Boss生成函数
def spawn_boss(level_config):
    boss = Boss(level_config)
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

# 关卡配置 - 定义每个关卡的参数
# 游戏速度区间
MIN_FPS = 30
MAX_FPS = 60

LEVEL_CONFIG = {
    1: {
        "enemies_to_kill": 5,  # 第一关简单，击杀5个敌人后出现Boss
        "enemy_spawn_delay": 2500,  # 敌人生成间隔长
        "enemy_hp_multiplier": 0.6,  # 敌人血量低
        "enemy_speed_multiplier": 0.7,  # 敌人速度慢
        "enemy_shoot_delay": 3000,  # 敌人射击间隔长
        "boss_hp_multiplier": 0.6,  # Boss血量低
        "boss_shoot_delay": 2000,  # Boss射击间隔长
        "background": BLACK,
        "fps": MIN_FPS  # 第一关使用最小速度
    },
    2: {
        "enemies_to_kill": 8,
        "enemy_spawn_delay": 2200,
        "enemy_hp_multiplier": 0.8,
        "enemy_speed_multiplier": 0.8,
        "enemy_shoot_delay": 2500,
        "boss_hp_multiplier": 0.8,
        "boss_shoot_delay": 1800,
        "background": (20, 20, 40),
        "fps": 38  # 第二关速度
    },
    3: {
        "enemies_to_kill": 12,
        "enemy_spawn_delay": 1800,
        "enemy_hp_multiplier": 1.0,
        "enemy_speed_multiplier": 1.0,
        "enemy_shoot_delay": 2000,
        "boss_hp_multiplier": 1.0,
        "boss_shoot_delay": 1500,
        "background": (40, 20, 20),
        "fps": 45  # 第三关速度
    },
    4: {
        "enemies_to_kill": 15,
        "enemy_spawn_delay": 1500,
        "enemy_hp_multiplier": 1.3,
        "enemy_speed_multiplier": 1.2,
        "enemy_shoot_delay": 1800,
        "boss_hp_multiplier": 1.3,
        "boss_shoot_delay": 1300,
        "background": (20, 40, 40),
        "fps": 53  # 第四关速度
    },
    5: {
        "enemies_to_kill": 20,
        "enemy_spawn_delay": 1200,
        "enemy_hp_multiplier": 1.6,
        "enemy_speed_multiplier": 1.4,
        "enemy_shoot_delay": 1500,
        "boss_hp_multiplier": 1.6,
        "boss_shoot_delay": 1000,
        "background": (30, 30, 50),
        "fps": MAX_FPS  # 第五关及以后使用最大速度
    }
}

# 获取关卡配置的函数
def get_level_config(level):
    if level in LEVEL_CONFIG:
        return LEVEL_CONFIG[level]
    else:
        # 对于超过5关的关卡，使用递增的难度
        base_level = 5
        level_diff = level - base_level
        base_config = LEVEL_CONFIG[base_level].copy()
        base_config["enemies_to_kill"] = 20 + level_diff * 5
        base_config["enemy_spawn_delay"] = max(800, 1200 - level_diff * 50)
        base_config["enemy_hp_multiplier"] = 1.6 + level_diff * 0.3
        base_config["enemy_speed_multiplier"] = 1.4 + level_diff * 0.1
        base_config["enemy_shoot_delay"] = max(1000, 1500 - level_diff * 100)
        base_config["boss_hp_multiplier"] = 1.6 + level_diff * 0.3
        base_config["boss_shoot_delay"] = max(700, 1000 - level_diff * 50)
        base_config["fps"] = MAX_FPS  # 超过5关保持最大速度
        return base_config

# 关卡系统
class LevelSystem:
    def __init__(self):
        self.current_level = 1
        self.enemies_killed = 0
        self.config = get_level_config(self.current_level)
        self.enemies_to_kill = self.config["enemies_to_kill"]
        self.boss_spawned = False
        self.boss_defeated = False
        self.current_background = self.config["background"]
        self.level_switched = False  # 用于标记关卡是否切换

    def update(self, enemies_killed):
        self.enemies_killed = enemies_killed
        self.level_switched = False  # 重置标志
        
        # 检查是否该生成Boss
        if self.enemies_killed >= self.enemies_to_kill and not self.boss_spawned:
            self.boss_spawned = True
            spawn_boss(self.config)
        
        # 检查Boss是否被击败
        if self.boss_spawned and len(bosses) == 0:
            self.boss_defeated = True
        
        # 进入下一关
        if self.boss_defeated:
            self.next_level()

    def next_level(self):
        self.current_level += 1
        self.enemies_killed = 0
        self.config = get_level_config(self.current_level)
        self.enemies_to_kill = self.config["enemies_to_kill"]
        self.boss_spawned = False
        self.boss_defeated = False
        self.current_background = self.config["background"]
        self.level_switched = True  # 标记关卡切换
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
    
    # 敌人生成计时器 - 使用关卡配置
    enemy_spawn_delay = level_system.config["enemy_spawn_delay"]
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
        
        # 保持循环运行在正确的速度 - 使用关卡配置中的FPS
        clock.tick(level_system.config["fps"])
        
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # 生成敌人
        now = pygame.time.get_ticks()
        if now - last_enemy_spawn > enemy_spawn_delay and not level_system.boss_spawned:
            last_enemy_spawn = now
            spawn_enemy(level_system.config)
        
        # 更新关卡系统
        level_system.update(enemies_killed)
        
        # 检查关卡是否切换，如果切换则更新敌人生成延迟
        if level_system.level_switched:
            enemy_spawn_delay = level_system.config["enemy_spawn_delay"]
        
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
