import pygame
import math


class Camera:
    def __init__(self, level_width, level_height, screen_width, screen_height):
        self.x = 0
        self.y = 0
        self.level_width = level_width
        self.level_height = level_height
        self.screen_width = screen_width
        self.screen_height = screen_height

    def update(self, player_x, player_y, player_width, player_height):
        # Горизонтальное слежение
        target_x = player_x - self.screen_width // 2 + player_width // 2
        self.x = max(0, min(target_x, self.level_width - self.screen_width))

        # Вертикальное слежение
        target_y = player_y - self.screen_height // 2 + player_height // 2
        self.y = min(target_y, self.level_height - self.screen_height)
        self.y = max(self.y, -self.level_height)

    def apply(self, entity):
        return entity.x - self.x, entity.y - self.y


class Player:
    def __init__(self, x, y, image):
        self.width = 40
        self.height = 40
        self.x = x
        self.y = y
        self.vel_y = 0
        self.vel_x = 0
        self.jump_power = -15
        self.gravity = 0.8
        self.is_jumping = False
        self.speed = 5
        self.color = (255, 0, 0)
        self.alive = True
        # ИЗМЕНЕНИЕ: теперь только 1 HP на 2 уровне
        self.health = 1
        self.max_health = 1
        self.image = image
        self.invincible = False
        self.invincible_timer = 0

    def draw(self, surface, camera):
        if self.alive:
            x, y = camera.apply(self)
            if not self.invincible or self.invincible_timer % 10 < 5:
                surface.blit(self.image, (x, y))

    def jump(self):
        if not self.is_jumping and self.alive:
            self.vel_y = self.jump_power
            self.is_jumping = True

    def move(self, direction):
        if not self.alive:
            return
        if direction == "left":
            self.vel_x = -self.speed
        elif direction == "right":
            self.vel_x = self.speed

    def stop_x(self):
        self.vel_x = 0

    def take_damage(self):
        if not self.invincible:
            self.health -= 1
            self.invincible = True
            self.invincible_timer = 60
            if self.health <= 0:
                self.die()

    def update(self, platforms, boss=None):
        if not self.alive:
            return False

        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False

        old_x, old_y = self.x, self.y

        # Гравитация
        self.vel_y += self.gravity
        self.y += self.vel_y

        # Движение по X
        self.x += self.vel_x

        # Ограничение по краям
        if self.x < 0:
            self.x = 0
        if self.x > 1150 - self.width:
            self.x = 1150 - self.width

        on_ground = False

        # Проверка столкновений с платформами
        for platform in platforms:
            # Столкновение сверху
            if (self.y + self.height >= platform.y and
                    self.y + self.height <= platform.y + platform.height and
                    self.x + self.width > platform.x and
                    self.x < platform.x + platform.width and
                    self.vel_y > 0):

                self.y = platform.y - self.height
                self.vel_y = 0
                self.is_jumping = False
                on_ground = True

            # Столкновение снизу
            elif (self.y <= platform.y + platform.height and
                  self.y >= platform.y and
                  self.x + self.width > platform.x and
                  self.x < platform.x + platform.width and
                  self.vel_y < 0):

                self.y = platform.y + platform.height
                self.vel_y = 0

        # Проверка столкновений по X
        for platform in platforms:
            if (self.x + self.width > platform.x and
                    self.x < platform.x + platform.width and
                    self.y + self.height > platform.y and
                    self.y < platform.y + platform.height):

                if old_x + self.width <= platform.x:
                    self.x = platform.x - self.width
                elif old_x >= platform.x + platform.width:
                    self.x = platform.x + platform.width

        # ПРОВЕРКА СТОЛКНОВЕНИЙ С БОССОМ
        if boss and boss.active and boss.spawned:
            # Проверяем столкновение с боссом
            if (self.x + self.width > boss.x and
                    self.x < boss.x + boss.width and
                    self.y + self.height > boss.y and
                    self.y < boss.y + boss.height):

                # АТАКА СВЕРХУ - игрок падает на голову босса
                if (self.vel_y > 0 and  # Падает вниз
                        self.y + self.height > boss.y and
                        self.y < boss.y + 30 and  # Верхняя часть босса
                        self.x + self.width > boss.x + 20 and  # Центральная часть босса
                        self.x < boss.x + boss.width - 20):

                    # Наносим урон боссу и отпрыгиваем
                    boss.take_damage()
                    self.vel_y = -12  # Сильный отскок
                    return on_ground

                # ПОЛУЧЕНИЕ УРОНА - все остальные столкновения
                else:
                    self.take_damage()
                    # Отталкиваем игрока от босса
                    if self.x < boss.x:
                        self.x = boss.x - self.width - 5
                    else:
                        self.x = boss.x + boss.width + 5
                    return on_ground

        # Проверка падения
        if self.y > 800:
            self.die()

        return on_ground

    def die(self):
        self.alive = False

    def respawn(self):
        self.x = 100
        self.y = 500
        self.vel_y = 0
        self.vel_x = 0
        self.is_jumping = False
        self.alive = True
        # ИЗМЕНЕНИЕ: при респавне тоже 1 HP
        self.health = 1
        self.invincible = False


class Boss:
    def __init__(self, x, y, image):
        self.width = 120
        self.height = 80
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.health = 10
        self.max_health = 10
        self.active = False
        self.spawned = False
        self.attack_timer = 0
        self.attack_type = 0  # 0 - прыжок, 1 - таран
        self.vel_y = 0
        self.vel_x = 0
        self.color = (255, 255, 255)
        self.image = image
        self.spawn_timer = 0
        self.invincible_timer = 0
        self.is_attacking = False  # Флаг активной атаки

    def update(self, player_x, player_y):
        if not self.active:
            return

        # Обновление таймера неуязвимости
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        if not self.spawned:
            self.spawn_timer += 1
            if self.spawn_timer < 60:
                return
            if self.y < self.start_y:
                self.y += 5
            else:
                self.y = self.start_y
                self.spawned = True
            return

        self.attack_timer += 1

        # Смена атаки каждые 3 секунды (180 кадров)
        if self.attack_timer > 180 and not self.is_attacking:
            self.attack_timer = 0
            self.attack_type = 1 - self.attack_type  # Чередуем атаки
            self.is_attacking = True

            if self.attack_type == 0:  # Атака прыжком
                self.vel_y = -18  # Прыжок вверх
            else:  # Атака тараном
                # Определяем направление тарана
                if player_x < self.x:
                    self.vel_x = -6  # Таран влево
                else:
                    self.vel_x = 6  # Таран вправо

        # ОБНОВЛЕНИЕ ПОЗИЦИИ В ЗАВИСИМОСТИ ОТ ТИПА АТАКИ
        if self.attack_type == 0:  # АТАКА ПРЫЖКОМ
            if self.is_attacking:
                self.vel_y += 0.8  # Гравитация для прыжка
                self.y += self.vel_y

                # Завершаем атаку прыжком когда вернулись на землю
                if self.y >= self.start_y:
                    self.y = self.start_y
                    self.vel_y = 0
                    self.is_attacking = False

        else:  # АТАКА ТАРАНОМ
            if self.is_attacking:
                self.x += self.vel_x

                # Ограничиваем движение тарана в пределах арены
                if self.x < 400:  # Левая граница арены
                    self.x = 400
                    self.vel_x = 0
                    self.is_attacking = False
                elif self.x > 800 - self.width:  # Правая граница арены
                    self.x = 800 - self.width
                    self.vel_x = 0
                    self.is_attacking = False

                # Завершаем атаку через время
                if self.attack_timer > 90:  # 1.5 секунды тарана
                    self.vel_x = 0
                    self.is_attacking = False

        # Если не в атаке - плавное движение к центру
        if not self.is_attacking and abs(self.x - self.start_x) > 5:
            if self.x < self.start_x:
                self.x += 2
            else:
                self.x -= 2

    def take_damage(self):
        # Босс неуязвим в течение короткого времени после получения урона
        if self.invincible_timer <= 0:
            self.health -= 1
            self.invincible_timer = 30  # 0.5 секунды неуязвимости
            if self.health <= 0:
                self.active = False

    def draw(self, surface, camera):
        if self.active:
            x, y = camera.apply(self)
            # Мигание при неуязвимости
            if self.invincible_timer <= 0 or self.invincible_timer % 10 < 5:
                surface.blit(self.image, (x, y))


class Platform:
    def __init__(self, x, y, width, height, color=(100, 100, 100)):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))


class Door:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 120
        self.opened = False

    def open(self):
        self.opened = True

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        if not self.opened:
            pygame.draw.rect(surface, (100, 70, 40), (x, y, self.width, self.height))
            pygame.draw.rect(surface, (70, 40, 10), (x + 30, y + 40, 20, 60))
        else:
            pygame.draw.rect(surface, (120, 90, 60), (x, y, self.width, self.height))
            pygame.draw.rect(surface, (15, 15, 35), (x + 60, y, 20, self.height))


class Finish:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 150
        self.flag_y = self.y + 10
        self.visible = False

    def show(self):
        self.visible = True

    def draw(self, surface, camera):
        if self.visible:
            x, y = camera.apply(self)
            pygame.draw.rect(surface, (128, 128, 128), (x, y, 5, self.height))
            pygame.draw.polygon(surface, (255, 0, 0), [
                (x + 5, self.flag_y),
                (x + 30, self.flag_y + 15),
                (x + 5, self.flag_y + 30)
            ])


class Level2:
    def __init__(self, screen_width, screen_height, player_image, enemy_image, boss_image, player_controller):
        self.SCREEN_WIDTH = screen_width
        self.SCREEN_HEIGHT = screen_height
        self.LEVEL_WIDTH = 1200
        self.LEVEL_HEIGHT = 2000

        self.player_controller = player_controller
        self.player = Player(100, 500, player_image)
        self.camera = Camera(self.LEVEL_WIDTH, self.LEVEL_HEIGHT, screen_width, screen_height)
        self.game_won = False

        self.platforms = []
        self.boss = Boss(600, -580, boss_image)
        self.boss_active = False
        self.boss_triggered = False
        self.door = Door(560, -670)
        # ФЛАЖОК ТЕПЕРЬ НА АРЕНЕ РЯДОМ С ДВЕРЬЮ
        self.finish = Finish(650, -600)  # Флажок появляется на арене после победы над боссом

        self.create_level()

    def create_level(self):
        # Основание башни
        self.platforms.append(Platform(0, 550, 1200, 50, (80, 80, 80)))

        # Стены башни
        self.platforms.append(Platform(0, 0, 50, 2000, (70, 70, 70)))
        self.platforms.append(Platform(1150, 0, 50, 2000, (70, 70, 70)))

        # ПРОСТОЙ ПУТЬ ВВЕРХ С ЛЕВОЙ СТОРОНЫ
        self.platforms.append(Platform(100, 450, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, 350, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, 250, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, 150, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, 50, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, -50, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, -150, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, -250, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, -350, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, -450, 80, 20, (90, 90, 90)))

        # ПЛАТФОРМЫ СБОКУ ОТ АРЕНЫ
        self.platforms.append(Platform(200, -500, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(300, -500, 80, 20, (90, 90, 90)))

        # АРЕНА БОССА (широкая платформа)
        self.platforms.append(Platform(400, -550, 400, 20, (120, 120, 120)))

        # Платформы после босса (теперь они не нужны для победы, но оставим для исследования)
        self.platforms.append(Platform(900, -500, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(1000, -450, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(900, -400, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(800, -350, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(700, -300, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(600, -250, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(500, -200, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(400, -150, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(300, -100, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(200, -50, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(100, 0, 80, 20, (90, 90, 90)))

        # Путь на самый верх (опционально)
        self.platforms.append(Platform(200, 50, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(300, 100, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(400, 150, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(500, 200, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(600, 250, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(700, 300, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(800, 350, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(900, 400, 80, 20, (90, 90, 90)))
        self.platforms.append(Platform(1000, 450, 80, 20, (90, 90, 90)))

        # Верхняя платформа (опционально)
        self.platforms.append(Platform(400, -1100, 400, 20, (80, 80, 80)))

        # Босс
        self.boss.x = 600
        self.boss.y = -800
        self.boss.start_x = 600
        self.boss.start_y = -580

    def update(self):
        self.player.update(self.platforms, self.boss if self.boss_active else None)
        self.camera.update(self.player.x, self.player.y, self.player.width, self.player.height)

        # Активация босса когда игрок на арене
        if not self.boss_triggered and self.player.y < -500 and self.player.x > 400 and self.player.x < 800:
            self.boss_triggered = True
            self.boss_active = True
            self.boss.active = True
            self.boss.y = -800
            self.boss.spawned = False
            self.boss.spawn_timer = 0

        if self.boss_active:
            self.boss.update(self.player.x, self.player.y)

            # КОГДА БОСС УМИРАЕТ - ОТКРЫВАЕМ ДВЕРЬ И ПОКАЗЫВАЕМ ФЛАЖОК НА АРЕНЕ
            if not self.boss.active and self.boss_active:
                self.door.open()
                self.finish.show()
                # Устанавливаем победу когда игрок касается флажка на арене
                if (self.player.x + self.player.width > self.finish.x and
                        self.player.x < self.finish.x + self.finish.width and
                        self.player.y + self.player.height > self.finish.y and
                        self.player.y < self.finish.y + self.finish.height):
                    self.game_won = True

    def draw(self, surface, camera):
        # Тёмный фон
        surface.fill((15, 15, 35))

        # Звёзды
        for i in range(0, self.LEVEL_WIDTH, 80):
            for j in range(0, self.LEVEL_HEIGHT, 80):
                star_x = i - camera.x * 0.7
                star_y = j - camera.y * 0.7
                if (0 <= star_x <= self.SCREEN_WIDTH and
                        0 <= star_y <= self.SCREEN_HEIGHT and
                        (i + j) % 160 == 0):
                    pygame.draw.circle(surface, (200, 200, 255), (int(star_x), int(star_y)), 2)

        # Башня
        tower_width = 200
        tower_x = 500
        pygame.draw.rect(surface, (60, 60, 60), (tower_x - camera.x, -camera.y, tower_width, 2000))

        # Окна
        for i in range(15):
            window_y = 100 + i * 120
            if window_y - camera.y > -50 and window_y - camera.y < self.SCREEN_HEIGHT + 50:
                pygame.draw.rect(surface, (255, 255, 150), (tower_x + 50 - camera.x, window_y - camera.y, 30, 50))
                pygame.draw.rect(surface, (255, 255, 150), (tower_x + 120 - camera.x, window_y - camera.y, 30, 50))

        # Платформы
        for platform in self.platforms:
            platform.draw(surface, camera)

        # Дверь
        self.door.draw(surface, camera)

        # Босс
        if self.boss_active:
            self.boss.draw(surface, camera)

        # ФИНИШ (флажок) - появляется на арене после победы над боссом
        self.finish.draw(surface, camera)

        # Игрок
        self.player.draw(surface, camera)

    def check_win_condition(self):
        # ПОБЕДА - когда игрок касается флажка на арене после победы над боссом
        return (self.player.x + self.player.width > self.finish.x and
                self.player.x < self.finish.x + self.finish.width and
                self.player.y + self.player.height > self.finish.y and
                self.player.y < self.finish.y + self.finish.height and
                self.finish.visible)

    def reset_level(self):
        self.player.respawn()
        self.camera = Camera(self.LEVEL_WIDTH, self.LEVEL_HEIGHT, self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        self.game_won = False
        self.boss_active = False
        self.boss_triggered = False
        self.boss.active = False
        self.boss.health = self.boss.max_health
        self.boss.x = 600
        self.boss.y = -800
        self.boss.spawned = False
        self.boss.spawn_timer = 0
        self.boss.invincible_timer = 0
        self.boss.is_attacking = False
        self.boss.vel_x = 0
        self.boss.vel_y = 0
        self.door.opened = False
        self.finish.visible = False