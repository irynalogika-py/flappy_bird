from pygame import *
from random import randint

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
# x=150 - позиція зліва, y - центр екрану мінус половина висоти гравця
player_rect = Rect(150, window_size[1] // 2 - 100, 100, 100)

# Завантажуємо зображення гравця з файлу (замініть 'player.png' на ваш файл)
try:
    player_image = image.load('player.png')  # Завантажуємо картинку
    # Масштабуємо зображення під розмір прямокутника гравця
    player_image = transform.scale(player_image, (player_rect.width, player_rect.height))
except:
    # Якщо файл не знайдено, створюємо запасне зображення (червоний квадрат)
    player_image = Surface((player_rect.width, player_rect.height))
    player_image.fill('red')
    print("Увага: Файл 'player.png' не знайдено! Використовується червоний квадрат.")

collision_sound = mixer.Sound('collision.mp3')
collision_sound.set_volume(0.5)  # Гучність 50%

def generate_pipes(count, pipe_width=140, gap=280, min_height=50, max_height=440, distance=650):
    """
    Генерує пари труб (верхню та нижню) для гри типу Flappy Bird
    Параметри:
    count - кількість пар труб
    pipe_width - ширина кожної труби
    gap - відстань між верхньою і нижньою трубою (простір для польоту)
    min_height - мінімальна висота верхньої труби
    max_height - максимальна висота верхньої труби
    distance - горизонтальна відстань між парами труб
    """
    pipes = []  # Список для зберігання всіх труб
    start_x = window_size[0]  # Початкова позиція за правим краєм екрану

    # Генеруємо задану кількість пар труб
    for i in range(count):
        # Випадкова висота для верхньої труби
        height = randint(min_height, max_height)

        # Створюємо верхню трубу (від верху екрану вниз)
        top_pipe = Rect(start_x, 0, pipe_width, height)

        # Створюємо нижню трубу (від gap після верхньої труби до низу екрану)
        bottom_pipe = Rect(start_x, height + gap, pipe_width, window_size[1] - (height + gap))

        # Додаємо обидві труби в список
        pipes.extend([top_pipe, bottom_pipe])

        # Зсуваємо позицію для наступної пари труб
        start_x += distance

    return pipes

pipes = generate_pipes(150)   # Генеруємо 150 пар труб (300 окремих труб)
main_font = font.Font(None, 100)   # Створюємо шрифт для відображення рахунку (розмір 100)
score = 0   # Змінна для підрахунку очок гравця
lose = False    # Прапорець стану гри (чи програв гравець)
y_vel = 2   # Швидкість падіння гравця після програшу

# Головний ігровий циклв
while True:
    for e in event.get():     # Обробляємо всі події (натискання кнопок, закриття вікна тощо)
        if e.type == QUIT: # Якщо користувач закриває вікно
            quit()        # Виходимо з програми

    window.fill('sky blue') # Заповнюємо екран блакитним кольором (фон неба)
    window.blit(player_image, player_rect)  # Малюємо гравця
    
    # Проходимо по всіх трубах ([:] створює копію списку для безпечного видалення)
    for pipe in pipes[:]:
        if not lose:      # Якщо гра не закінчена, рухаємо труби вліво
            pipe.x -= 10      # Швидкість руху труб
        draw.rect(window, 'green', pipe)     # Малюємо трубу зеленим кольором
        # Якщо труба вийшла за лівий край екрану
        if pipe.x <= -100:
            pipes.remove(pipe)    # Видаляємо її зі списку
            score += 0.5         # Додаємо 0.5 очка (по 0.5 за кожну трубу в парі = 1 бал за пару)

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
        player_rect.y -= 15

    # Якщо натиснута клавіша S і гра не закінчена - рухаємо гравця вниз
    if keys[K_s] and not lose:
        player_rect.y += 15

    # Якщо натиснута клавіша R і гра закінчена - перезапускаємо гру
    if keys[K_r] and lose:
        lose = False  # Скидаємо прапорець програшу
        score = 0  # Обнуляємо рахунок
        pipes = generate_pipes(150)  # Генеруємо нові труби
        player_rect.y = window_size[1] // 2 - 100  # Повертаємо гравця на початкову позицію
        y_vel = 2  # Скидаємо швидкість падіння

    # Якщо гравець торкнувся нижнього краю екрану
    if player_rect.y >= window_size[1] - player_rect.h:
        lose = True  # Гравець програв

    # Анімація падіння після програшу
    if lose:
        collision_sound.play()
        # Продовжуємо падіння тільки якщо гравець не надто далеко за екраном
        if player_rect.y < window_size[1] + 100:  # Дати трохи запасу
            player_rect.y += y_vel  # Рухаємо гравця вниз
            y_vel *= 1.1  # Прискорюємо падіння (ефект гравітації)