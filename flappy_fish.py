import sounddevice as sd
import numpy as np
from pygame import *
from random import randint
import os
import sys

def resource_path(relative_path):
    # Повертає правильний шлях і для .py, і для .exe
    try:
        base_path = sys._MEIPASS  # коли exe
    except Exception:
        base_path = os.path.abspath(".")  # коли py
    return os.path.join(base_path, relative_path)

print(sd.query_devices())

# АУДІО
sr = 16000
block = 256  # менше -> швидше реагує
mic_level = 0.0  # поточний рівень гучності (згладжений)


def audio_cb(indata, frames, time, status):
    # Фоновий колбек: рахуємо RMS і трохи згладжуємо
    global mic_level
    if status:
        return
    rms = float(np.sqrt(np.mean(indata ** 2)))
    mic_level = 0.85 * mic_level + 0.15 * rms
    print(f"RMS: {rms:.5f}  |  mic_level: {mic_level:.5f}")


# Ініціалізуємо всі модулі pygame
init()

# Ініціалізуємо звуковий міксер pygame
mixer.init()

# Встановлюємо розмір вікна гри (ширина, висота)
window_size = 1200, 800
# Створюємо вікно гри з заданим розміром
window = display.set_mode(window_size)
# Створюємо об'єкт Clock для контролю FPS (кадрів за секунду)
clock = time.Clock()

# Створюємо прямокутник гравця (x, y, ширина, висота)
# x=150 - позиція зліва, y - центр екрана мінус половина висоти гравця
player_rect = Rect(150, window_size[1] // 2 - 100, 100, 100)

# Завантажуємо зображення гравця з файлу
player_image = image.load(resource_path('player2.png'))  # Завантажуємо картинку
# Масштабуємо зображення під розмір прямокутника гравця
player_image = transform.scale(player_image, (player_rect.width, player_rect.height))

# Завантажуємо зображення труби з файлу
pipe_image = image.load(resource_path('pipe.png'))  # Завантажуємо картинку

# Завантажуємо звук
collision_sound = mixer.Sound(resource_path('collision.mp3'))
collision_sound.set_volume(0.5)  # Гучність 50%


def generate_pipes(count, pipe_width=140, gap=280, min_height=50, max_height=400, distance=650):
    pipes = []  # Список для зберігання всіх труб
    start_x = window_size[0]  # Початкова позиція за правим краєм екрана

    # Генеруємо задану кількість пар труб
    for i in range(count):
        # Випадкова висота для верхньої труби
        height = randint(min_height, max_height)

        # Створюємо верхню трубу (від верху екрана вниз)
        top_pipe = Rect(start_x, 0, pipe_width, height)

        # Створюємо нижню трубу (від gap після верхньої труби до низу екрана)
        bottom_pipe = Rect(start_x, height + gap, pipe_width, window_size[1] - (height + gap))

        # Додаємо обидві труби в список
        pipes.extend([top_pipe, bottom_pipe])

        # Зсуваємо позицію для наступної пари труб
        start_x += distance

    return pipes
def draw_controls_menu(surface, mode):
    lines = [
        "V  - Voice / Keys",
        "W  - Jump",
        "Space - Jump",
        "R  - Restart",
        "ESC - Quit",
        "",
        "Mode:"
    ]

    x, y = 20, 120

    # звичайні рядки
    for line in lines:
        text_surf = ui_font.render(line, True, 'black')
        surface.blit(text_surf, (x, y))
        y += 26

    # підсвічений режим
    if mode == "voice":
        mode_text = ui_font.render("VOICE", True, (0, 150, 0))   # зелений
    else:
        mode_text = ui_font.render("KEYS", True, (0, 70, 180))   # синій

    surface.blit(mode_text, (x + 70, y - 26))

pipes = generate_pipes(150)  # Генеруємо 150 пар труб (300 окремих труб)
main_font = font.Font(None, 100)  # Створюємо шрифт для відображення рахунку (розмір 100)
score = 0  # Змінна для підрахунку очок гравця
lose = False  # Прапорець стану гри (чи програв гравець)
ui_font = font.Font(None, 28)

wait = 40
y_vel = 0.0
gravity = 0.6
THRESH = 0.06      # поріг спрацьовування “стрибка” (підлаштуй під мікрофон)
IMPULSE = -8.0     # сила стрибка вгору
jump_cooldown = 0  # лічильник кадрів
running = True
control_mode = "voice"   # або "keys"

# Тримаємо відкритим аудіопотік, а всередині крутиться гра
with sd.InputStream(samplerate=sr, channels=1, blocksize=block, callback=audio_cb):
    # Головний ігровий циклв
    while running:
        for e in event.get():      # Обробляємо всі події (натискання кнопок, закриття вікна тощо)
            if e.type == QUIT:     # Якщо користувач закриває вікно
                running = False    # Виходимо з програми
            if e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    running = False

        # ЛОГІКА РУХУ, якщо голос гучніший за поріг — робимо "флап"
        # VOICE CONTROL
        if control_mode == "voice":
            if mic_level > THRESH and jump_cooldown == 0:
                y_vel = IMPULSE
                jump_cooldown = 20

        # KEYBOARD CONTROL
        if control_mode == "keys":
            keys = key.get_pressed()
            if (keys[K_w] or keys[K_SPACE]) and jump_cooldown == 0:
                y_vel = IMPULSE
                jump_cooldown = 20

        y_vel += gravity
        player_rect.y += int(y_vel)

        if jump_cooldown > 0:
            jump_cooldown -= 1

        window.fill('aqua')  # Заповнюємо екран блакитним кольором (фон неба)
        window.blit(player_image, player_rect)  # Малюємо гравця

        draw_controls_menu(window, control_mode)

        # Проходимо по всіх трубах ([:] створює копію списку для безпечного видалення)
        for pipe in pipes[:]:
            # Масштабуємо з оригіналу під розміри конкретної труби
            scaled = transform.scale(pipe_image, (pipe.width, pipe.height))
            if not lose:  # Якщо гра не закінчена, рухаємо труби вліво
                pipe.x -= 10  # Швидкість руху труб

            # draw.rect(window, 'green', pipe)  # Малюємо трубу зеленим кольором

            if pipe.y == 0:  # верхня труба — перевертаємо
                flipped = transform.flip(scaled, False, True)
                window.blit(flipped, pipe)
            else:  # нижня труба — звичайна
                window.blit(scaled, pipe)

            # Якщо труба вийшла за лівий край екрана
            if pipe.x <= -100:
                pipes.remove(pipe)  # Видаляємо її зі списку
                score += 0.5  # Додаємо 0.5 очка (по 0.5 за кожну трубу в парі = 1 бал за пару)

            # Перевіряємо зіткнення гравця з трубою
            if player_rect.colliderect(pipe):
                lose = True  # Гравець програв

        # Якщо труб залишилось менше 8, генеруємо нові
        if len(pipes) < 8:
            pipes += generate_pipes(150)

        # Створюємо текст з рахунком (перетворюємо float в int)
        score_text = main_font.render(f'{int(score)}', 1, 'black')
        # Розраховуємо позицію для центрування тексту
        center_text = window_size[0] // 2 - score_text.get_rect().w
        # Відображаємо рахунок на екрані (зверху по центру)
        window.blit(score_text, (center_text, 40))
        # Оновлюємо екран (показуємо все намальоване)
        display.update()
        # Обмежуємо гру до 60 кадрів за секунду
        clock.tick(60)

        # Отримуємо стан всіх клавіш на клавіатурі
        keys = key.get_pressed()

        # Якщо натиснута клавіша W і гра не закінчена - рухаємо гравця вгору
        if keys[K_w] and not lose:
            y_vel = IMPULSE

        # Якщо натиснута клавіша R і гра закінчена - перезапускаємо гру
        if keys[K_r] and lose:
            lose = False  # Скидаємо прапорець програшу
            score = 0  # Обнуляємо рахунок
            pipes = generate_pipes(150)  # Генеруємо нові труби
            player_rect.y = window_size[1] // 2 - 100  # Повертаємо гравця на початкову позицію
            y_vel = 0.0

        if keys[K_v] and lose:
            control_mode = "keys" if control_mode == "voice" else "voice"

        if player_rect.bottom > window_size[1]:
            player_rect.bottom = window_size[1]
            y_vel = 0.0

        if player_rect.top < 0:
            player_rect.top = 0
            if y_vel < 0:
                y_vel = 0.0

        if lose and wait > 1:
            collision_sound.play()
            for pipe in pipes:
                pipe.x += 10
            wait -= 1
        else:
            lose = False
            wait = 40

quit()