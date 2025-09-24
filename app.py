import pygame
import random
from pygame import mixer

# تشغيل مكتبة باي-جيم
pygame.init()

# إعداد الشاشة
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Space War")
icon = pygame.image.load('title.png')
pygame.display.set_icon(icon)

# خلفية
background = pygame.image.load('background.jpg')

# الصوت
mixer.music.load("background.wav")
mixer.music.play(-1)

# اللاعب
playerImg = pygame.image.load('playerimg.png')
playerX = 370
playerY = 480
playerX_change = 0

# النقاط
score_value = 0
font = pygame.font.SysFont('Arial.ttf', 40)
textX = 10
textY = 10


def show_score(x, y):
    score = font.render("Score : " + str(score_value), True, (255, 255, 255))
    screen.blit(score, (x, y))


# نص Game Over
over_font = pygame.font.SysFont('Arial.ttf', 64)
small_font = pygame.font.SysFont('Arial.ttf', 24)
game_over = False


def game_over_screen():
    dark_overlay = pygame.Surface((800, 600))
    dark_overlay.set_alpha(180)
    dark_overlay.fill((0, 0, 0))
    screen.blit(dark_overlay, (0, 0))
    over_text = over_font.render("GAME OVER", True, (255, 0, 0))
    screen.blit(over_text, (800 // 2 - over_text.get_width() // 2, 250))
    prompt = small_font.render("Click R To Try Again or Q To Exit", True, (255, 255, 255))
    screen.blit(prompt, (800 // 2 - prompt.get_width() // 2, 320))


# الأعداء
enemyImg = []
enemyX = []
enemyY = []
enemyX_change = []
enemyY_change = []
num_of_enemy = 6

# نطاق ظهور الأعداء
X_min = 100
X_max = 700
Y_min = 50
Y_max = 200

for i in range(num_of_enemy):
    enemyImg.append(pygame.image.load('enemy.png'))
    enemyX.append(random.randint(X_min, X_max))
    enemyY.append(random.randint(Y_min, Y_max))
    enemyX_change.append(0.2)
    enemyY_change.append(30)

# الرصاص
bulletImg = pygame.image.load('bullet.png')
bullets = []
bulletY_change = 1


def fire_bullet(x, y):
    bullets.append({"x": x + 16, "y": y + 10, "state": "fire"})


def bullet_movement():
    global bullets
    for bullet in bullets[:]:
        screen.blit(bulletImg, (bullet["x"], bullet["y"]))
        bullet["y"] -= bulletY_change
        if bullet["y"] <= 0:
            bullets.remove(bullet)


def player(x, y):
    screen.blit(playerImg, (x, y))


def enemy(x, y, i):
    screen.blit(enemyImg[i], (x, y))


def destroy(enemyX, enemyY, bulletX, bulletY):
    enemy_rect = pygame.Rect(enemyX, enemyY, enemyImg[0].get_width(), enemyImg[0].get_height())
    bullet_rect = pygame.Rect(bulletX, bulletY, bulletImg.get_width(), bulletImg.get_height())
    return enemy_rect.colliderect(bullet_rect)


# الخط الأحمر
lineY = 380


# إعادة تشغيل اللعبة
def reset_game():
    global bullets, score_value, playerX, playerX_change, enemyX, enemyY, enemyX_change, enemyY_change, game_over
    bullets = []
    score_value = 0
    playerX = 370
    playerX_change = 0
    for i in range(num_of_enemy):
        enemyX[i] = random.randint(X_min, X_max)
        enemyY[i] = random.randint(Y_min, Y_max)
        enemyX_change[i] = 0.2
        enemyY_change[i] = 30
    game_over = False


# حلقة اللعبة
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if not game_over:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    playerX_change = -1
                if event.key == pygame.K_RIGHT:
                    playerX_change = 1
                if event.key == pygame.K_SPACE:
                    bullet_sound = mixer.Sound("laser.wav")
                    bullet_sound.play()
                    fire_bullet(playerX, playerY)

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                    playerX_change = 0
        else:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_game()
                if event.key == pygame.K_q:
                    running = False

    # الخلفية
    screen.fill((0, 0, 0))
    screen.blit(background, (0, 0))

    # الخط الأحمر
    pygame.draw.line(screen, (255, 0, 0), (0, lineY), (800, lineY), 1)

    if not game_over:
        # تحريك اللاعب
        playerX += playerX_change
        if playerX <= 0:
            playerX = 0
        elif playerX >= 736:
            playerX = 736

        # حركة الأعداء
        for i in range(num_of_enemy):
            enemyX[i] += enemyX_change[i]

            if enemyX[i] <= 0:
                enemyX_change[i] = abs(enemyX_change[i])
                enemyY[i] += enemyY_change[i]
                enemyX_change[i] *= 1.05  # زيادة السرعة تدريجياً
            elif enemyX[i] >= 736:
                enemyX_change[i] = -abs(enemyX_change[i])
                enemyY[i] += enemyY_change[i]
                enemyX_change[i] *= 1.05  # زيادة السرعة تدريجياً

        # Game Over بعد تحديث جميع الأعداء
        for i in range(num_of_enemy):
            if (enemyY[i] + enemyImg[i].get_height()) >= lineY:
                game_over = True
                break

        # فحص التصادم مع الرصاص
        for i in range(num_of_enemy):
            for bullet in bullets[:]:
                if destroy(enemyX[i], enemyY[i], bullet["x"], bullet["y"]):
                    destroy_sound = mixer.Sound("explosion.wav")
                    destroy_sound.play()
                    score_value += 1
                    enemyX[i] = random.randint(X_min, X_max)
                    enemyY[i] = random.randint(Y_min, Y_max)
                    enemyX_change[i] = 0.2
                    bullets.remove(bullet)

        # رسم الأعداء
        for i in range(num_of_enemy):
            enemy(enemyX[i], enemyY[i], i)

        # تحريك الرصاص
        bullet_movement()

        # رسم اللاعب
        player(playerX, playerY)

    # عرض النقاط
    show_score(textX, textY)

    # شاشة Game Over
    if game_over:
        game_over_screen()

    pygame.display.update()
