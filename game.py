import pygame
import sys
from pathlib import Path
from lvl1 import Level1
from lvl2 import Level2
from lvl3 import Level3
from move import PlayerController

def resource_path(relative_path: str) -> str:
    """Return the absolute path to a resource bundled with PyInstaller."""
    base_path = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return str(base_path / Path(relative_path))


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # Константы
        self.SCREEN_WIDTH = 800
        self.SCREEN_HEIGHT = 600
        self.FPS = 60

        # Цвета
        self.COLORS = {
            'WHITE': (255, 255, 255),
            'BLACK': (0, 0, 0),
            'DARK_BLUE': (25, 25, 50),
            'LIGHT_BLUE': (100, 100, 200),
            'GOLD': (255, 215, 0),
            'RED': (255, 0, 0),
            'GREEN': (0, 255, 0),
            'BROWN': (139, 69, 19),
            'SKY_BLUE': (135, 206, 235),
            'YELLOW': (255, 255, 0),
            'PURPLE': (128, 0, 128),
            'GRAY': (128, 128, 128),
            'ENEMY_COLOR': (255, 0, 255),
            'DARK_GREEN': (0, 100, 0),
            'DARK_GRAY': (50, 50, 50),
            'TOWER_GRAY': (80, 80, 80)
        }

        # Настройки экрана
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Runaway of Danya from mouses")
        self.clock = pygame.time.Clock()

        # Создание звуков
        self.sounds = self.create_sounds()

        # Загрузка текстур
        self.death_image = self.load_death_image()
        self.win_image = self.load_win_image()
        self.lvl2_image = self.load_lvl2_image()
        self.lvl3_image = self.load_lvl3_image()
        self.player_image = self.load_player_image()
        self.enemy_image = self.load_enemy_image()
        self.enemy2_image = self.load_enemy2_image()
        self.boss_image = self.load_boss_image()
        self.mainboss_image = self.load_mainboss_image()
        self.ira_image = self.load_ira_image()
        self.cgr_logo = self.load_cgr_logo()

        # Загрузка финальных картинок
        self.final_images = self.load_final_images()

        # Создание контроллера игрока
        self.player_controller = PlayerController(self.sounds)

        # Текущий уровень
        self.current_level = 1
        self.level = Level1(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image, self.enemy_image,
                            self.player_controller)

        # Слайды истории для уровня 1
        self.story_slides_lvl1 = [
            """В славном царстве под названием "Лиски" жила да была пара. 
Звали их Даня и Ира. Жили в своём укромном гнёздышке, не тужили.""",

            """Даня постоянно отправлялся в баталии местные под названием ПАБГ 
в отряде со своим верным дворфом Reny и разбойником Генациндереевым. 
Ире не нравились его походы ратные, из-за чего она на него часто 
обижалась, а тот как собачка извинялся""",

            """Долго ли, коротко ли, но спустя время решили они устроить свадьбу. 
Да не простую, а чтобы был пир на весь мир. Чтобы каждая тварь об этом 
знала. И их желание было исполнено. Все в славном королевстве об 
этом празднике знали.""",

            """За день до свадьбы, когда жених готовился к своей последней 
свободной попойке, а невеста выбирала место, где будет его отчитывать, 
в их дом ворвались окрошкины мыши во главе с их главарём, выкрали 
прекрасную деву из под его рук и унесли в своё государство""",

            """Не долго грустил наш молодец. Он быстро собрал свою небольшую 
волю в кулак, снарядил свои вещи и отправился в след за ними, чтобы 
спасти свою принцессу из этого плена."""
        ]

        # Слайды истории для уровня 2
        self.story_slides_lvl2 = [
            """Пройдя длинную дорогу, усеянную врагами, наш молодец оказался 
посреди дремучего леса, в конце которого виднелась огромная мышиная башня. 
К несчастью нашего героя, уже успело стемнеть. Позади себя Даня начал 
слышать небольшие шаги, которые всё ближе приближались к нему. 
Вдруг к его горлу приставили небольшой нож.""",

            """-Стоять, хуесос, -сказал нападающий
Наш герой тут же узнал его по голосу. Это был разбойник Генациндереев, 
с которым он ходил на бои ратные
-Постой, друг мой, -ответил Даня. -Ты меня не узнаёшь, это же я!
-Узнал я тебя, поэтому и позвал""",

            """-Тогда почему ты меня держишь? -с недоумением спросил молодец
-Это очень опасные земли, хуесос, мыши разбудили древнее зло, которое 
дремало в этих лесах. Сейчас оно охраняет башню. Лучше тебе туда не идти.
-Прости меня, Циндереев, но я должен пойти туда дабы спасти свою даму сердца.
-Не знаю, что ты в ней нашёл. Мне кажется она только мешает нашим приключениям.""",

            """-Это мой долг. Я люблю её всем сердцем. 
-Ну ладно, -ответил разбойник, опустив нож. -Решай как хочешь, держать тебя не буду.
-Спасибо, что понял меня. Раз здесь так опасно, мне нужна чья то помощь.
-Reny сейчас на рудниках, добывает деньги на новый скин для хозяина Буянова. 
Suafer погряз в своих идеях и попал в другой мир.""",

            """-А ты?
-А мне похуй. Удачи тебе, вхавхавхавхахвхавхав, -отсмеялся разбойник и 
быстро стал убегать отсюда. 
Наш герой и решительно посмотрел на башню, после чего 
незамедлительно ринулся к ней."""
        ]

        # Слайды истории для уровня 3
        self.story_slides_lvl3 = [
            """Раздавав страшное чудище своей огромной тушей, наш воин увидел, 
что оно начало преображаться. Лапки становились руками и ногами, 
а жучиное тело в человеческое.""",

            """Перед воином предстал великий (в очень узких кругах) герой 
Капитан Грибановка. Он встал, отряхнулся и посмотрел на него своим 
пронзительным взглядом.""",

            """-Не думал я, что меня сумеют расколдовать, -молвил герой. 
-Недюжую силу ты использовал, чтобы меня победить. 
-Я это сделал не ради спасения тебя, друг мой, -ответил Даня. 
-Мне нужно спасти свою даму сердца и жениться на ней.""",

            """-Ты явно очень храбр или очень глуп, но не мне судить. 
Однако послушай моего совета: тебе сама судьба дарова свободу, 
а теперь ты хочешь её снова у себя забрать?
-Не понимаю о чём ты, Капитан Грибановка.""",

            """-Скоро ты всё поймёшь мой друг, ну а теперь я позволю откланяться. 
Мне надо идти к себе домой, а то меня уже дети заждались.
-Ты уже женат?
-... 
Не отвечая на вопрос Дани, Капитан Грибановка быстро встал и побежал 
в другую сторону, оставляя нашего растерянного героя без всяких ответов.""",

            """Отряхнувшись после жестокого боя, наш герой открыл дверь 
в замок и устремился в покои короля крысы."""
        ]

        # Финальные слайды
        self.final_slides = [
            """После победы над финальной крысой, герой и его девушка наконец 
воссоединились и пошли наконец домой в своё царство. Данное событие ещё 
сильнее их сблизило и через несколько дней они сыграли такую свадьбу, 
что все другие королевства о нём слышали. Ничто не могло их более разделить""",

            """Спустя время Ира полностью ограничила своего спасителя от всего 
того, что он раньше любил. Его баталии в ПАБГе стали лишь только мечтами. 
Теперь он мог только приносить своей королеве тапочки, спать на койке рядом 
с ней и лакать молочко из небольшой миски. Поговаривают, что по ночам 
иногда можно услышать жалобный скулёж, но это уже другая история""",

            """Дворф Reny, после того, как запасы золота и пива исчерпались 
из всех рудников, вышел на свет божий и стал поджигать дома тёмных 
кочевых эльфов, включая на фон музыку погони из "Смешариков" """,

            """Разбойник Генациндереев решил открыть свой бизнес по продаже 
палёных скинов из КС2, из-за чего он вскоре попался полиции и устроился 
на нарах, где хуесосом мог быть каждый""",

            """Капитан Грибановка не оставил свои идеи по созданию детского 
приюта. Там он мог заботиться о детях и всячески им помогать до тех пор, 
как на него не вышел местный блюститель порядка и заставил покаяться 
в своих деяниях""",

            """Suafer так и остался в ином мире без шансов вернуться назад. 
Он хотел в нём создать свою балладу о королевстве, но вскоре сошёл с ума 
и ничего, кроме мяуканья и слова "пенис", не мог сказать""",

            """Алексею и Дмитрию настолько было похуй, что они даже не пришли 
(я забыл их ввести в сюжет)"""
        ]

    def create_sounds(self):
        jump_sound = pygame.mixer.Sound(buffer=bytes([128] * 1000))
        jump_sound.set_volume(0.3)

        slide_sound = pygame.mixer.Sound(buffer=bytes([200] * 500))
        slide_sound.set_volume(0.2)

        death_sound = pygame.mixer.Sound(buffer=bytes([50] * 2000))
        death_sound.set_volume(0.4)

        win_sound = pygame.mixer.Sound(buffer=bytes([150, 200, 150, 200] * 500))
        win_sound.set_volume(0.3)

        return {
            'jump': jump_sound,
            'slide': slide_sound,
            'death': death_sound,
            'win': win_sound
        }

    def load_cgr_logo(self):
        try:
            logo = pygame.image.load(resource_path("CGR.jpg"))
            logo = pygame.transform.scale(logo, (400, 300))
            return logo
        except Exception as e:
            logo = pygame.Surface((400, 300))
            logo.fill((0, 0, 0))
            font = pygame.font.Font(None, 36)
            text = font.render("CGR Games", True, self.COLORS['WHITE'])
            logo.blit(text, (150, 150))
            return logo

    def load_death_image(self):
        try:
            death_image = pygame.image.load(resource_path("dead.jpg"))
            death_image = pygame.transform.scale(death_image, (400, 300))
            return death_image
        except Exception as e:
            death_image = pygame.Surface((400, 300))
            death_image.fill((50, 50, 50))
            font = pygame.font.Font(None, 36)
            text = font.render("ОШИБКА: Файл dead.jpg не найден", True, self.COLORS['RED'])
            death_image.blit(text, (20, 150))
            return death_image

    def load_win_image(self):
        try:
            win_image = pygame.image.load(resource_path("win.jpg"))
            win_image = pygame.transform.scale(win_image, (400, 300))
            return win_image
        except Exception as e:
            win_image = pygame.Surface((400, 300))
            win_image.fill((50, 50, 150))
            font = pygame.font.Font(None, 36)
            text = font.render("ПОБЕДА! (win.jpg не найден)", True, self.COLORS['GOLD'])
            win_image.blit(text, (80, 150))
            return win_image

    def load_lvl2_image(self):
        try:
            lvl2_image = pygame.image.load(resource_path("lvl2.jpg"))
            lvl2_image = pygame.transform.scale(lvl2_image, (400, 300))
            return lvl2_image
        except Exception as e:
            lvl2_image = pygame.Surface((400, 300))
            lvl2_image.fill((0, 0, 50))
            font = pygame.font.Font(None, 36)
            text = font.render("Уровень 2 (lvl2.jpg не найден)", True, self.COLORS['LIGHT_BLUE'])
            lvl2_image.blit(text, (80, 150))
            return lvl2_image

    def load_lvl3_image(self):
        try:
            lvl3_image = pygame.image.load(resource_path("lvl3.2.jpg"))
            lvl3_image = pygame.transform.scale(lvl3_image, (400, 300))
            return lvl3_image
        except Exception as e:
            lvl3_image = pygame.Surface((400, 300))
            lvl3_image.fill((25, 20, 35))
            font = pygame.font.Font(None, 36)
            text = font.render("Уровень 3 (lvl3.2.jpg не найден)", True, self.COLORS['PURPLE'])
            lvl3_image.blit(text, (80, 150))
            return lvl3_image

    def load_player_image(self):
        try:
            player_image = pygame.image.load(resource_path("MC.png")).convert_alpha()
            player_image = pygame.transform.scale(player_image, (40, 40))
            return player_image
        except Exception as e:
            player_image = pygame.Surface((40, 40))
            player_image.fill(self.COLORS['RED'])
            return player_image

    def load_enemy_image(self):
        try:
            enemy_image = pygame.image.load(resource_path("mouse.png")).convert_alpha()
            enemy_image = pygame.transform.scale(enemy_image, (40, 40))
            return enemy_image
        except Exception as e:
            enemy_image = pygame.Surface((40, 40))
            enemy_image.fill(self.COLORS['ENEMY_COLOR'])
            return enemy_image

    def load_enemy2_image(self):
        try:
            enemy2_image = pygame.image.load(resource_path("enemy2.png")).convert_alpha()
            enemy2_image = pygame.transform.scale(enemy2_image, (40, 40))
            return enemy2_image
        except Exception as e:
            enemy2_image = pygame.Surface((40, 40))
            enemy2_image.fill(self.COLORS['WHITE'])
            return enemy2_image

    def load_boss_image(self):
        try:
            boss_image = pygame.image.load(resource_path("boss.png")).convert_alpha()
            boss_image = pygame.transform.scale(boss_image, (120, 80))
            return boss_image
        except Exception as e:
            boss_image = pygame.Surface((120, 80))
            boss_image.fill(self.COLORS['WHITE'])
            font = pygame.font.Font(None, 24)
            text = font.render("БОСС", True, self.COLORS['BLACK'])
            boss_image.blit(text, (40, 35))
            return boss_image

    def load_mainboss_image(self):
        try:
            boss_image = pygame.image.load(resource_path("mainboss.png")).convert_alpha()
            boss_image = pygame.transform.scale(boss_image, (80, 60))
            return boss_image
        except Exception as e:
            boss_image = pygame.Surface((80, 60))
            boss_image.fill((200, 0, 200))
            font = pygame.font.Font(None, 20)
            text = font.render("БОСС", True, self.COLORS['WHITE'])
            boss_image.blit(text, (20, 25))
            return boss_image

    def load_ira_image(self):
        try:
            ira_image = pygame.image.load(resource_path("ira.png")).convert_alpha()
            ira_image = pygame.transform.scale(ira_image, (60, 80))
            return ira_image
        except Exception as e:
            ira_image = pygame.Surface((60, 80))
            ira_image.fill((255, 200, 200))
            font = pygame.font.Font(None, 20)
            text = font.render("ИРА", True, self.COLORS['BLACK'])
            ira_image.blit(text, (20, 35))
            return ira_image

    def load_final_images(self):
        """Загрузка финальных картинок"""
        final_images = []
        for i in range(1, 8):  # fin1.jpg до fin7.jpg
            try:
                image = pygame.image.load(resource_path(f"fin/fin{i}.jpg"))
                image = pygame.transform.scale(image, (400, 300))
                final_images.append(image)
            except Exception as e:
                # Создаем заглушку если файл не найден
                image = pygame.Surface((400, 300))
                image.fill((50, 50, 50))
                font = pygame.font.Font(None, 24)
                text = font.render(f"ФИНАЛ {i} (fin{i}.jpg не найден)", True, self.COLORS['WHITE'])
                image.blit(text, (80, 150))
                final_images.append(image)
        return final_images

    def show_intro(self):
        """Показать интро с логотипом и названием игры"""
        font_large = pygame.font.Font(None, 72)
        font_medium = pygame.font.Font(None, 48)

        # Слайд 1: Логотип CGR Games
        start_time = pygame.time.get_ticks()
        running = True
        while running:
            current_time = pygame.time.get_ticks()
            elapsed = current_time - start_time

            # Плавное появление (2 секунды)
            alpha = min(255, elapsed // 8)
            # Плавное исчезновение (после 6 секунд)
            if elapsed > 6000:
                alpha = max(0, 255 - (elapsed - 6000) // 8)

            self.screen.fill((0, 0, 0))

            # Создаем поверхность для плавного альфа-смешения
            overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            overlay.set_alpha(alpha)

            # Логотип
            logo_x = self.SCREEN_WIDTH // 2 - self.cgr_logo.get_width() // 2
            logo_y = self.SCREEN_HEIGHT // 2 - self.cgr_logo.get_height() // 2 - 50
            overlay.blit(self.cgr_logo, (logo_x, logo_y))

            # Надпись CGR Games
            text = font_large.render("CGR Games", True, self.COLORS['WHITE'])
            text_x = self.SCREEN_WIDTH // 2 - text.get_width() // 2
            text_y = logo_y + self.cgr_logo.get_height() + 20
            overlay.blit(text, (text_x, text_y))

            self.screen.blit(overlay, (0, 0))

            # Пропуск по нажатию любой клавиши
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    return

            # Автоматический переход после 8 секунд
            if elapsed > 8000:
                break

            pygame.display.flip()
            self.clock.tick(self.FPS)

        # Слайд 2: Название игры
        start_time = pygame.time.get_ticks()
        running = True
        while running:
            current_time = pygame.time.get_ticks()
            elapsed = current_time - start_time

            # Плавное появление (2 секунды)
            alpha = min(255, elapsed // 8)
            # Плавное исчезновение (после 6 секунд)
            if elapsed > 6000:
                alpha = max(0, 255 - (elapsed - 6000) // 8)

            self.screen.fill((0, 0, 0))

            overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            overlay.set_alpha(alpha)

            # Название игры
            title = font_large.render("Runaway of Danya from mouses", True, self.COLORS['GOLD'])
            title_x = self.SCREEN_WIDTH // 2 - title.get_width() // 2
            title_y = self.SCREEN_HEIGHT // 2 - title.get_height() // 2

            overlay.blit(title, (title_x, title_y))

            self.screen.blit(overlay, (0, 0))

            # Пропуск по нажатию любой клавиши
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    return

            # Автоматический переход после 8 секунд
            if elapsed > 8000:
                break

            pygame.display.flip()
            self.clock.tick(self.FPS)

    class AnimatedText:
        def __init__(self, font, story_slides, screen_width, screen_height, level_image=None, is_final=False,
                     final_images=None):
            self.font = font
            self.story_slides = story_slides
            self.screen_width = screen_width
            self.screen_height = screen_height
            self.level_image = level_image
            self.final_images = final_images
            self.is_final = is_final
            self.current_slide = 0
            self.displayed_text = ""
            self.full_text = ""
            self.char_index = 0
            self.timer = 0
            self.char_delay = 3
            self.finished_typing = False

        def set_slide(self, slide_index):
            if 0 <= slide_index < len(self.story_slides):
                self.current_slide = slide_index
                self.full_text = self.story_slides[slide_index]
                self.displayed_text = ""
                self.char_index = 0
                self.timer = 0
                self.finished_typing = False

        def update(self):
            if not self.finished_typing:
                self.timer += 1
                if self.timer >= self.char_delay:
                    self.timer = 0
                    if self.char_index < len(self.full_text):
                        self.displayed_text += self.full_text[self.char_index]
                        self.char_index += 1
                    else:
                        self.finished_typing = True

        def skip_typing(self):
            self.displayed_text = self.full_text
            self.finished_typing = True

        def draw(self, surface, colors):
            if self.is_final:
                surface.fill((0, 0, 0))  # Черный фон для финальных титров
            else:
                surface.fill(colors['DARK_BLUE'])

            title_font = pygame.font.Font(None, 36)
            total_slides = len(self.story_slides)

            if self.is_final:
                title = title_font.render(f"Эпилог - Часть {self.current_slide + 1}/{total_slides}", True,
                                          colors['GOLD'])
            else:
                title = title_font.render(f"История - Слайд {self.current_slide + 1}/{total_slides}", True,
                                          colors['GOLD'])

            surface.blit(title, (self.screen_width // 2 - title.get_width() // 2, 50))

            # Показываем картинку
            if self.is_final and self.final_images and self.current_slide < len(self.final_images):
                # Для финальных слайдов используем fin1.jpg - fin7.jpg
                surface.blit(self.final_images[self.current_slide], (self.screen_width // 2 - 200, 100))
                y_offset = 420
            elif self.level_image and self.current_slide >= 1 and not self.is_final:
                # Для обычных уровней
                surface.blit(self.level_image, (self.screen_width // 2 - 200, 100))
                y_offset = 420
            else:
                y_offset = 120

            line_height = 30
            max_width = self.screen_width - 100

            words = self.displayed_text.split(' ')
            lines = []
            current_line = []

            for word in words:
                test_line = ' '.join(current_line + [word])
                test_surface = self.font.render(test_line, True, colors['WHITE'])

                if test_surface.get_width() <= max_width:
                    current_line.append(word)
                else:
                    lines.append(' '.join(current_line))
                    current_line = [word]

            if current_line:
                lines.append(' '.join(current_line))

            for line in lines:
                text_surface = self.font.render(line, True, colors['WHITE'])
                surface.blit(text_surface, (self.screen_width // 2 - text_surface.get_width() // 2, y_offset))
                y_offset += line_height

            if self.finished_typing:
                instruction = self.font.render("Нажмите любую клавишу для продолжения...", True, colors['LIGHT_BLUE'])
                surface.blit(instruction,
                             (self.screen_width // 2 - instruction.get_width() // 2, self.screen_height - 80))
            else:
                instruction = self.font.render("Нажмите любую клавишу для пропуска анимации...", True,
                                               colors['LIGHT_BLUE'])
                surface.blit(instruction,
                             (self.screen_width // 2 - instruction.get_width() // 2, self.screen_height - 80))

            slide_info = self.font.render(f"{self.current_slide + 1}/{len(self.story_slides)}", True, colors['GOLD'])
            surface.blit(slide_info, (self.screen_width - 60, self.screen_height - 40))

    def show_story(self, level_num):
        font = pygame.font.Font(None, 24)

        if level_num == 1:
            story_slides = self.story_slides_lvl1
            level_image = None
        elif level_num == 2:
            story_slides = self.story_slides_lvl2
            level_image = self.lvl2_image
        elif level_num == 3:
            story_slides = self.story_slides_lvl3
            level_image = self.lvl3_image
        else:  # Финальные титры
            story_slides = self.final_slides
            level_image = None

        text_animator = self.AnimatedText(font, story_slides, self.SCREEN_WIDTH, self.SCREEN_HEIGHT,
                                          level_image, is_final=(level_num == 0),
                                          final_images=self.final_images if level_num == 0 else None)
        text_animator.set_slide(0)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    if text_animator.finished_typing:
                        if text_animator.current_slide < len(story_slides) - 1:
                            text_animator.set_slide(text_animator.current_slide + 1)
                            self.sounds['slide'].play()
                        else:
                            self.sounds['win'].play()
                            pygame.time.delay(300)
                            running = False
                    else:
                        text_animator.skip_typing()
                        self.sounds['slide'].play()

            text_animator.update()
            text_animator.draw(self.screen, self.COLORS)
            pygame.display.flip()
            self.clock.tick(self.FPS)

    def show_final_credits(self):
        """Показать финальные титры с создателями"""
        self.screen.fill((0, 0, 0))  # Черный фон

        font_large = pygame.font.Font(None, 72)
        font_medium = pygame.font.Font(None, 48)
        font_small = pygame.font.Font(None, 36)

        # Заголовок
        title = font_large.render("Спасибо за игру!", True, self.COLORS['GOLD'])
        self.screen.blit(title, (self.SCREEN_WIDTH // 2 - title.get_width() // 2, 150))

        # Создатели
        credits = [
            "Креативный директор: CGR",
            "Сценарист: CGR",
            "Тестеры: CGR",
            "Аниматор: CGR",
            "Программист: DeepSeek"
        ]

        y_offset = 250
        for credit in credits:
            text = font_medium.render(credit, True, self.COLORS['WHITE'])
            self.screen.blit(text, (self.SCREEN_WIDTH // 2 - text.get_width() // 2, y_offset))
            y_offset += 60

        # Инструкция для продолжения
        instruction = font_small.render("Нажмите любую клавишу для выхода...", True, self.COLORS['LIGHT_BLUE'])
        self.screen.blit(instruction, (self.SCREEN_WIDTH // 2 - instruction.get_width() // 2, 500))

        pygame.display.flip()

        # Ждем нажатия любой клавиши
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    waiting = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # Передаём события контроллера игрока
            self.player_controller.handle_event(event, self.level.player, self.level.game_won)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    if not self.level.player.alive or self.level.game_won:
                        self.reset_level()

                # Переход на следующий уровень при победе
                if event.key == pygame.K_SPACE and self.level.game_won:
                    if self.current_level == 1:
                        self.current_level = 2
                        self.level = Level2(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                            self.enemy2_image, self.boss_image, self.player_controller)
                        self.show_story(2)
                    elif self.current_level == 2:
                        self.current_level = 3
                        self.level = Level3(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                            self.enemy_image, self.mainboss_image, self.ira_image,
                                            self.player_controller)
                        self.show_story(3)
                    elif self.current_level == 3:
                        # Показываем финальные слайды после победы на 3 уровне
                        self.show_story(0)  # 0 для финальных слайдов
                        self.show_final_credits()
                        return False  # Завершаем игру

                # Пропуск уровня на F
                if event.key == pygame.K_f:
                    if self.current_level == 1:
                        self.current_level = 2
                        self.level = Level2(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                            self.enemy2_image, self.boss_image, self.player_controller)
                        if not self.level.game_won:
                            self.show_story(2)
                    elif self.current_level == 2:
                        self.current_level = 3
                        self.level = Level3(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                            self.enemy_image, self.mainboss_image, self.ira_image,
                                            self.player_controller)
                        if not self.level.game_won:
                            self.show_story(3)
                    elif self.current_level == 3:
                        # Показываем финальные слайды при пропуске
                        self.show_story(0)
                        self.show_final_credits()
                        return False

        return True

    def update(self):
        # Обновляем контроллер (обработка непрерывного ввода)
        self.player_controller.update(self.level.player)

        # Обновляем уровень
        if self.level.player.alive and not self.level.game_won:
            self.level.update()

            if self.level.check_win_condition():
                self.level.game_won = True
                self.sounds['win'].play()

    def draw(self):
        # Очищаем экран цветом уровня
        if self.current_level == 1:
            self.screen.fill(self.COLORS['SKY_BLUE'])

            # Облака для уровня 1
            for i in range(0, self.level.LEVEL_WIDTH, 400):
                cloud_x = i - self.level.camera.x * 0.5
                if 0 <= cloud_x <= self.SCREEN_WIDTH:
                    pygame.draw.ellipse(self.screen, self.COLORS['WHITE'], (cloud_x, 80, 100, 40))
                    pygame.draw.ellipse(self.screen, self.COLORS['WHITE'], (cloud_x + 20, 60, 80, 40))
                    pygame.draw.ellipse(self.screen, self.COLORS['WHITE'], (cloud_x + 40, 70, 90, 40))
        else:
            # Уровни 2 и 3 сами рисуют свой фон
            pass

        # Отрисовываем уровень только если игра не завершена
        if not self.level.game_won and self.level.player.alive:
            self.level.draw(self.screen, self.level.camera)

        # УПРОЩЁННЫЙ ИНТЕРФЕЙС
        font = pygame.font.Font(None, 36)
        level_text = font.render(f"Level: {self.current_level}", True, self.COLORS['BLACK'])
        self.screen.blit(level_text, (10, 10))

        # УБРАН ПРОГРЕСС И ПОЛОСКА ЗДОРОВЬЯ ГГ

        # ТОЛЬКО ЗДОРОВЬЕ БОССА ЕСЛИ ОН АКТИВЕН
        if self.current_level == 2:
            if hasattr(self.level, 'boss_active') and self.level.boss_active:
                pygame.draw.rect(self.screen, self.COLORS['RED'], (400, 10, 200, 20))
                pygame.draw.rect(self.screen, self.COLORS['GREEN'], (400, 10, 200 * (self.level.boss.health / 10), 20))
                boss_text = font.render(f"Boss HP: {self.level.boss.health}/10", True, self.COLORS['BLACK'])
                self.screen.blit(boss_text, (610, 10))

        # ЗДОРОВЬЕ ФИНАЛЬНОГО БОССА
        if self.current_level == 3:
            if hasattr(self.level, 'boss_active') and self.level.boss_active:
                pygame.draw.rect(self.screen, self.COLORS['RED'], (400, 10, 200, 20))
                pygame.draw.rect(self.screen, self.COLORS['GREEN'], (400, 10, 200 * (self.level.boss.health / 10), 20))
                boss_text = font.render(f"Final Boss HP: {self.level.boss.health}/10", True, self.COLORS['BLACK'])
                self.screen.blit(boss_text, (610, 10))

        # УПРОЩЁННЫЕ УПРАВЛЕНИЯ
        controls_text = font.render("WASD: Move/Jump | R: Restart", True, self.COLORS['BLACK'])
        self.screen.blit(controls_text, (10, self.SCREEN_HEIGHT - 40))

        # Экран смерти
        if not self.level.player.alive:
            overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            death_font = pygame.font.Font(None, 48)
            restart_text = death_font.render("Press R to restart level", True, self.COLORS['WHITE'])
            self.screen.blit(restart_text, (self.SCREEN_WIDTH // 2 - 180, self.SCREEN_HEIGHT // 2 - 150))

            self.screen.blit(self.death_image, (self.SCREEN_WIDTH // 2 - 200, self.SCREEN_HEIGHT // 2 - 100))

        # Экран победы
        if self.level.game_won:
            overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            win_font = pygame.font.Font(None, 72)

            if self.current_level == 1:
                win_text = win_font.render("LEVEL 1 COMPLETE!", True, self.COLORS['GOLD'])
                next_text = font.render("Press SPACE for Level 2", True, self.COLORS['WHITE'])
                self.screen.blit(win_text, (self.SCREEN_WIDTH // 2 - 250, self.SCREEN_HEIGHT // 2 - 200))
                self.screen.blit(self.win_image, (self.SCREEN_WIDTH // 2 - 200, self.SCREEN_HEIGHT // 2 - 100))
                self.screen.blit(next_text, (self.SCREEN_WIDTH // 2 - 150, self.SCREEN_HEIGHT // 2 + 150))
            elif self.current_level == 2:
                win_text = win_font.render("LEVEL 2 COMPLETE!", True, self.COLORS['GOLD'])
                next_text = font.render("Press SPACE for Level 3", True, self.COLORS['WHITE'])
                self.screen.blit(win_text, (self.SCREEN_WIDTH // 2 - 250, self.SCREEN_HEIGHT // 2 - 200))
                self.screen.blit(self.win_image, (self.SCREEN_WIDTH // 2 - 200, self.SCREEN_HEIGHT // 2 - 100))
                self.screen.blit(next_text, (self.SCREEN_WIDTH // 2 - 150, self.SCREEN_HEIGHT // 2 + 150))
            else:  # current_level == 3
                win_text = win_font.render("FINAL VICTORY!", True, self.COLORS['GOLD'])
                next_text = font.render("Press SPACE for Final Story", True, self.COLORS['WHITE'])
                self.screen.blit(win_text, (self.SCREEN_WIDTH // 2 - 200, self.SCREEN_HEIGHT // 2 - 200))
                self.screen.blit(self.win_image, (self.SCREEN_WIDTH // 2 - 200, self.SCREEN_HEIGHT // 2 - 100))
                self.screen.blit(next_text, (self.SCREEN_WIDTH // 2 - 180, self.SCREEN_HEIGHT // 2 + 150))

        pygame.display.flip()

    def reset_level(self):
        if self.current_level == 1:
            self.level = Level1(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image, self.enemy_image,
                                self.player_controller)
        elif self.current_level == 2:
            self.level = Level2(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                self.enemy2_image, self.boss_image, self.player_controller)
        else:  # current_level == 3
            self.level = Level3(self.SCREEN_WIDTH, self.SCREEN_HEIGHT, self.player_image,
                                self.enemy_image, self.mainboss_image, self.ira_image, self.player_controller)

    def run(self):
        # Показываем интро
        self.show_intro()

        # Показываем историю для уровня 1
        self.show_story(1)

        # Основной игровой цикл
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.FPS)

        pygame.quit()
        sys.exit()