import pygame
import random


class Camera:
    def __init__(self, level_width, screen_width):
        self.x = 0
        self.level_width = level_width
        self.screen_width = screen_width
        self.locked = False
        self.lock_x = 0

    def update(self, player_x, player_width):
        if not self.locked:
            target_x = player_x - self.screen_width // 2 + player_width // 2
            self.x = max(0, min(target_x, self.level_width - self.screen_width))
        else:
            self.x = self.lock_x

    def lock_to_boss_arena(self):
        self.locked = True
        self.lock_x = 3500 - self.screen_width // 2

    def unlock(self):
        self.locked = False

    def apply(self, entity):
        return entity.x - self.x, entity.y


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
        self.image = image
        self.health = 1
        self.max_health = 1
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

    def update(self, platforms, pipes, enemies, lava_pits, boss=None):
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

        # Ограничение по левому краю
        if self.x < 0:
            self.x = 0

        on_ground = False

        # Проверка столкновений с платформами и трубами
        for obj in platforms + pipes:
            # Столкновение сверху
            if (self.y + self.height >= obj.y and
                    self.y + self.height <= obj.y + obj.height and
                    self.x + self.width > obj.x and
                    self.x < obj.x + obj.width and
                    self.vel_y > 0):

                self.y = obj.y - self.height
                self.vel_y = 0
                self.is_jumping = False
                on_ground = True

            # Столкновение снизу
            elif (self.y <= obj.y + obj.height and
                  self.y >= obj.y and
                  self.x + self.width > obj.x and
                  self.x < obj.x + obj.width and
                  self.vel_y < 0):

                self.y = obj.y + obj.height
                self.vel_y = 0

        # Проверка столкновений по X
        for obj in platforms + pipes:
            if (self.x + self.width > obj.x and
                    self.x < obj.x + obj.width and
                    self.y + self.height > obj.y and
                    self.y < obj.y + obj.height):

                if old_x + self.width <= obj.x:
                    self.x = obj.x - self.width
                elif old_x >= obj.x + obj.width:
                    self.x = obj.x + obj.width

        # Проверка столкновений с врагами
        for enemy in enemies:
            if (self.x + self.width > enemy.x and
                    self.x < enemy.x + enemy.width and
                    self.y + self.height > enemy.y and
                    self.y < enemy.y + enemy.height):
                self.take_damage()
                return on_ground

        # Проверка столкновений с лавой
        for lava in lava_pits:
            if (self.x + self.width > lava.x and
                    self.x < lava.x + lava.width and
                    self.y + self.height > lava.y and
                    self.y < lava.y + lava.height):
                self.take_damage()
                return on_ground

        # Проверка столкновений с боссом - ТОЛЬКО УРОН ОТ БОКОВЫХ СТОЛКНОВЕНИЙ
        if boss and boss.active:
            if (self.x + self.width > boss.x and
                    self.x < boss.x + boss.width and
                    self.y + self.height > boss.y and
                    self.y < boss.y + boss.height):

                # АТАКА СВЕРХУ - игрок прыгает на босса
                if (self.vel_y > 0 and  # Падает вниз
                        self.y + self.height > boss.y and
                        self.y < boss.y + 20 and  # Верхняя часть босса
                        self.x + self.width > boss.x + 10 and  # Центральная часть босса
                        self.x < boss.x + boss.width - 10):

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
        if self.y > 600:  # SCREEN_HEIGHT
            self.die()

        return on_ground

    def die(self):
        self.alive = False

    def respawn(self):
        self.x = 100
        self.y = 450
        self.vel_y = 0
        self.vel_x = 0
        self.is_jumping = False
        self.alive = True
        self.health = 1
        self.invincible = False


class Enemy:
    def __init__(self, x, y, image, move_range=100, speed=2):
        self.width = 40
        self.height = 40
        self.x = x
        self.y = y
        self.start_x = x
        self.move_range = move_range
        self.speed = speed
        self.direction = 1
        self.color = (255, 0, 255)
        self.image = image
        self.flipped_image = pygame.transform.flip(self.image, True, False)

    def update(self):
        self.x += self.speed * self.direction
        if self.x > self.start_x + self.move_range:
            self.direction = -1
        elif self.x < self.start_x:
            self.direction = 1

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        if self.direction > 0:
            surface.blit(self.image, (x, y))
        else:
            surface.blit(self.flipped_image, (x, y))


class Boss:
    def __init__(self, x, y, image):
        self.width = 80
        self.height = 60
        self.x = x
        self.y = y
        self.speed = 3
        self.health = 10  # ИСПРАВЛЕНО: 10 HP для финального босса!
        self.max_health = 10
        self.active = False
        self.color = (255, 255, 255)
        self.image = image
        self.invincible_timer = 0
        self.spawned = False

    def update(self, player_x, player_y):
        if not self.active:
            return

        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        # Следуем за игроком
        if player_x < self.x:
            self.x -= self.speed
        elif player_x > self.x:
            self.x += self.speed

        # Ограничиваем движение в пределах арены
        self.x = max(3500, min(self.x, 4300 - self.width))

    def take_damage(self):
        if self.invincible_timer <= 0:
            self.health -= 1
            self.invincible_timer = 30
            if self.health <= 0:
                self.active = False

    def draw(self, surface, camera):
        if self.active:
            x, y = camera.apply(self)
            if self.invincible_timer <= 0 or self.invincible_timer % 10 < 5:
                surface.blit(self.image, (x, y))


class Platform:
    def __init__(self, x, y, width, height, color=(139, 69, 19), is_brick=False):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.is_brick = is_brick

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        if self.is_brick:
            # Текстура кирпича
            pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))
            # Линии между кирпичами
            for i in range(0, self.width, 20):
                pygame.draw.line(surface, (100, 40, 10), (x + i, y), (x + i, y + self.height), 2)
            for i in range(0, self.height, 10):
                pygame.draw.line(surface, (100, 40, 10), (x, y + i), (x + self.width, y + i), 2)
        else:
            pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))


class Pipe:
    def __init__(self, x, height, color=(0, 150, 0)):
        self.x = x
        self.y = 550 - height
        self.width = 60
        self.height = height
        self.color = color

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        pygame.draw.rect(surface, self.color, (x, y, self.width, self.height))
        pygame.draw.rect(surface, (0, 100, 0), (x, y, self.width, 20))


class Lava:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.animation_timer = 0

    def update(self):
        self.animation_timer += 1

    def draw(self, surface, camera):
        x, y = camera.apply(self)
        base_color = (255, 100, 0)
        if (self.animation_timer // 10) % 2 == 0:
            highlight_color = (255, 200, 50)
        else:
            highlight_color = (255, 150, 30)

        pygame.draw.rect(surface, base_color, (x, y, self.width, self.height))
        for i in range(0, self.width, 40):
            wave_x = x + i + (self.animation_timer % 40)
            pygame.draw.ellipse(surface, highlight_color, (wave_x, y - 10, 60, 20))


class Finish:
    def __init__(self, x, y, image):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 80
        self.image = image
        self.visible = False

    def show(self):
        self.visible = True

    def draw(self, surface, camera):
        if self.visible:
            x, y = camera.apply(self)
            surface.blit(self.image, (x, y))


class Level3:
    def __init__(self, screen_width, screen_height, player_image, enemy_image, boss_image, finish_image,
                 player_controller):
        self.SCREEN_WIDTH = screen_width
        self.SCREEN_HEIGHT = screen_height
        self.LEVEL_WIDTH = 4500

        self.player_controller = player_controller
        self.player = Player(100, screen_height - 150, player_image)
        self.camera = Camera(self.LEVEL_WIDTH, screen_width)
        self.game_won = False

        self.platforms = []
        self.pipes = []
        self.enemies = []
        self.lava_pits = []

        self.boss = Boss(3900, 450, boss_image)
        self.boss_active = False
        self.boss_triggered = False

        self.finish = Finish(4400, 450, finish_image)
        self.entrance_wall = Platform(3450, 300, 50, 300, (80, 80, 80), True)
        self.exit_wall = Platform(4350, 300, 50, 300, (80, 80, 80), True)

        self.create_level(enemy_image)

    def create_level(self, enemy_image):
        # Основная земля (кирпичная)
        self.platforms.append(Platform(0, self.SCREEN_HEIGHT - 50, self.LEVEL_WIDTH, 50, (120, 60, 20), True))

        # Лава
        self.lava_pits.append(Lava(200, self.SCREEN_HEIGHT - 30, 300, 30))
        self.lava_pits.append(Lava(800, self.SCREEN_HEIGHT - 30, 400, 30))
        self.lava_pits.append(Lava(1500, self.SCREEN_HEIGHT - 30, 500, 30))
        self.lava_pits.append(Lava(2200, self.SCREEN_HEIGHT - 30, 400, 30))

        # Кирпичные платформы
        brick_color = (150, 70, 20)
        dark_brick_color = (120, 50, 15)

        # Платформы до арены босса
        self.platforms.append(Platform(100, self.SCREEN_HEIGHT - 150, 80, 20, brick_color, True))
        self.platforms.append(Platform(250, self.SCREEN_HEIGHT - 200, 80, 20, brick_color, True))
        self.platforms.append(Platform(400, self.SCREEN_HEIGHT - 250, 80, 20, brick_color, True))
        self.platforms.append(Platform(700, self.SCREEN_HEIGHT - 150, 80, 20, brick_color, True))
        self.platforms.append(Platform(900, self.SCREEN_HEIGHT - 300, 100, 20, dark_brick_color, True))
        self.platforms.append(Platform(1100, self.SCREEN_HEIGHT - 350, 100, 20, dark_brick_color, True))
        self.platforms.append(Platform(1300, self.SCREEN_HEIGHT - 400, 100, 20, dark_brick_color, True))
        self.platforms.append(Platform(1700, self.SCREEN_HEIGHT - 300, 100, 20, dark_brick_color, True))
        self.platforms.append(Platform(1900, self.SCREEN_HEIGHT - 200, 60, 20, brick_color, True))
        self.platforms.append(Platform(2100, self.SCREEN_HEIGHT - 300, 60, 20, brick_color, True))
        self.platforms.append(Platform(2300, self.SCREEN_HEIGHT - 200, 60, 20, brick_color, True))
        self.platforms.append(Platform(2400, self.SCREEN_HEIGHT - 150, 200, 20, dark_brick_color, True))
        self.platforms.append(Platform(2700, self.SCREEN_HEIGHT - 220, 150, 20, dark_brick_color, True))
        self.platforms.append(Platform(2900, self.SCREEN_HEIGHT - 280, 200, 20, dark_brick_color, True))
        self.platforms.append(Platform(3200, self.SCREEN_HEIGHT - 220, 150, 20, dark_brick_color, True))
        self.platforms.append(Platform(3400, self.SCREEN_HEIGHT - 150, 200, 20, dark_brick_color, True))

        # Трубы
        self.pipes.append(Pipe(1200, 120, (0, 80, 0)))
        self.pipes.append(Pipe(1800, 150, (0, 80, 0)))
        self.pipes.append(Pipe(2500, 180, (0, 80, 0)))

        # АРЕНА БОССА
        # Пол арены
        self.platforms.append(Platform(3450, 550, 900, 50, (100, 100, 100), True))
        # Боковые стены арены
        self.platforms.append(Platform(3450, 0, 50, 300, (80, 80, 80), True))
        self.platforms.append(Platform(3450, 550, 50, 50, (80, 80, 80), True))
        self.platforms.append(Platform(4350, 0, 50, 300, (80, 80, 80), True))
        self.platforms.append(Platform(4350, 550, 50, 50, (80, 80, 80), True))

        # Враги (только до арены)
        self.enemies.append(Enemy(300, self.SCREEN_HEIGHT - 240, enemy_image, move_range=80))
        self.enemies.append(Enemy(600, self.SCREEN_HEIGHT - 240, enemy_image, move_range=80))
        self.enemies.append(Enemy(950, self.SCREEN_HEIGHT - 340, enemy_image, move_range=60))
        self.enemies.append(Enemy(1350, self.SCREEN_HEIGHT - 440, enemy_image, move_range=80))
        self.enemies.append(Enemy(1750, self.SCREEN_HEIGHT - 340, enemy_image, move_range=60))
        self.enemies.append(Enemy(2150, self.SCREEN_HEIGHT - 340, enemy_image, move_range=40))
        self.enemies.append(Enemy(2450, self.SCREEN_HEIGHT - 190, enemy_image, move_range=120))
        self.enemies.append(Enemy(2750, self.SCREEN_HEIGHT - 260, enemy_image, move_range=80))
        self.enemies.append(Enemy(2950, self.SCREEN_HEIGHT - 320, enemy_image, move_range=100))
        self.enemies.append(Enemy(3250, self.SCREEN_HEIGHT - 260, enemy_image, move_range=80))

    def update(self):
        self.player.update(self.platforms, self.pipes, self.enemies, self.lava_pits,
                           self.boss if self.boss_active else None)

        # Обновляем камеру
        if self.boss_active:
            self.camera.lock_to_boss_arena()
        else:
            self.camera.update(self.player.x, self.player.width)

        for enemy in self.enemies:
            enemy.update()

        for lava in self.lava_pits:
            lava.update()

        # Активация босса при входе на арену
        if not self.boss_triggered and self.player.x > 3450 and self.player.y < 500:
            self.boss_triggered = True
            self.boss_active = True
            self.boss.active = True
            # Закрываем вход
            self.platforms.append(self.entrance_wall)
            # Фиксируем камеру на арене
            self.camera.lock_to_boss_arena()

        if self.boss_active:
            self.boss.update(self.player.x, self.player.y)

            # Если босс побежден - открываем выход
            if not self.boss.active and self.boss_active:
                self.boss_active = False
                # Убираем стену перед финишем
                if self.exit_wall in self.platforms:
                    self.platforms.remove(self.exit_wall)
                self.finish.show()
                # Разблокируем камеру
                self.camera.unlock()

        # Проверка победы
        if self.finish.visible:
            if (self.player.x + self.player.width > self.finish.x and
                    self.player.x < self.finish.x + self.finish.width and
                    self.player.y + self.player.height > self.finish.y and
                    self.player.y < self.finish.y + self.finish.height):
                self.game_won = True

    def draw(self, surface, camera):
        # Фон замка - серый кирпич
        surface.fill((60, 60, 70))

        # Рисуем кирпичный фон для всего уровня
        brick_size = 40
        for y in range(0, self.SCREEN_HEIGHT, brick_size):
            for x in range(0, self.LEVEL_WIDTH, brick_size):
                brick_x = x - camera.x
                brick_y = y - 0
                if -brick_size <= brick_x <= self.SCREEN_WIDTH:
                    color = (80, 80, 90) if (x // brick_size + y // brick_size) % 2 == 0 else (70, 70, 80)
                    pygame.draw.rect(surface, color, (brick_x, brick_y, brick_size, brick_size))
                    pygame.draw.line(surface, (50, 50, 60), (brick_x, brick_y), (brick_x + brick_size, brick_y), 2)
                    pygame.draw.line(surface, (50, 50, 60), (brick_x, brick_y), (brick_x, brick_y + brick_size), 2)

        # Отрисовка в правильном порядке
        for lava in self.lava_pits:
            lava.draw(surface, camera)

        for platform in self.platforms:
            platform.draw(surface, camera)

        for pipe in self.pipes:
            pipe.draw(surface, camera)

        for enemy in self.enemies:
            enemy.draw(surface, camera)

        # Босс
        if self.boss_active:
            self.boss.draw(surface, camera)

        # Финиш
        self.finish.draw(surface, camera)

        # Игрок
        self.player.draw(surface, camera)

    def check_win_condition(self):
        return self.game_won

    def reset_level(self):
        self.player.respawn()
        self.camera = Camera(self.LEVEL_WIDTH, self.SCREEN_WIDTH)
        self.game_won = False
        self.boss_active = False
        self.boss_triggered = False
        self.boss.active = False
        self.boss.health = self.boss.max_health  # Восстанавливаем 10 HP
        self.boss.x = 3900
        self.boss.y = 450
        self.finish.visible = False

        # Восстанавливаем стены
        if self.entrance_wall not in self.platforms:
            self.platforms.append(self.entrance_wall)
        if self.exit_wall not in self.platforms:
            self.platforms.append(self.exit_wall)