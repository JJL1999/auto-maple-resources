"""A collection of all commands that Shadower can use to interact with the game. 	"""

import math
import random
import time

from src.common import config, settings, utils, high_level_utils
from src.common.vkeys import press, key_down, key_up
from src.routine.components import Command


# List of key mappings
class Key:
    # Movement
    JUMP = 'space'
    ROPE_LIFT = 'alt'

    # Buffs
    ROLL_OF_DICE = 'f1'
    # MAPLE_WARRIOR = '2'
    # EPIC_ADVENTURE = '3'
    # SPEED_INFUSION = '8'
    # HOLY_SYMBOL = '4'
    # SHARP_EYE = '5'
    # COMBAT_ORDERS = '6'
    # ADVANCED_BLESSING = '7'
    # SUMMON_FAMILIARS = 'page down'
    # FAMILIAR_ESSENCE = '6'

    # Skills
    THUNDERBOLT = 's'
    ANNIHILATE = 'r'
    DEEP_RISING = 'q'
    ASCENSION = 'e'
    THUNDER = 'r'
    TIDAL_CRASH = 'd'
    FLASH = 'f'
    THUNDER_WALL_SEA_WAVE = 'f4'
    TYPHOON = 'w'
    PHALANX_CHARGE = 'delete'
    LIGHTNING_SPEAR_MULTISTRIKE = 'end'
    SHARK_TORPEDO = 'page down'

    # Commons
    ERDA_SHOWER = 't'
    SOL_JANUS = 'i'
    TRUE_ARACHNID_REFLECTION = 'h'
    SOLAR_CREST = 'j'

    # Common Buffs
    HERO_ECHO = 'f8'
    G_BUFF_CRI = 'f9'
    G_BUFF_DAM = 'f10'


#########################
#       Commands        #
#########################
flash_jump_distance = 1.1 * settings.move_tolerance
jump_and_attack = None


def up(dy):
    if abs(dy) > flash_jump_distance:
        jump = 'True' if abs(dy) > 1.4 * settings.move_tolerance else 'False'
        # print(f"dy={dy}, 1.6*move_tolerance={1.6 * settings.move_tolerance}, jump={jump}")
        RopeLift(jump=jump).main()
    else:
        FlashJump('up', 2).main()
    # print('stopped')


def step(direction, target):
    """
    Performs one movement step in the given DIRECTION towards TARGET.
    Should not press any arrow keys, as those are handled by Auto Maple.
    """

    num_presses = 2
    if direction == 'up' or direction == 'down':
        num_presses = 0
    if config.stage_fright and direction != 'up' and utils.bernoulli(0.75):
        time.sleep(utils.rand_float(0.1, 0.3))
    d_y = target[1] - config.player_pos[1]
    if direction == 'down':
        jump_and_attack.main()
        config.bot.wait_until_character_stop()
    elif direction == 'up':
        up(d_y)
    if jump_and_attack is None or direction == 'up':
        press(Key.JUMP, num_presses)
    elif direction != 'down':
        # jump_and_attack.direction = direction
        jump_and_attack.main()
    time.sleep(0.2)


class Adjust(Command):
    """Fine-tunes player position using small movements."""

    def get_tolerance(self):
        return settings.adjust_tolerance if self.custom_tolerance is None else float(self.custom_tolerance)

    def __init__(self, x, y, max_steps=5, custom_tolerance=None):
        super().__init__(locals())
        self.target = (float(x), float(y))
        self.max_steps = settings.validate_positive_int(max_steps)
        self.custom_tolerance = settings.validate_float(custom_tolerance, nullable=True)

    def main(self):
        counter = self.max_steps
        toggle = True
        error = utils.distance(config.player_pos, self.target)
        while config.enabled and counter > 0 and error > self.get_tolerance():
            if toggle:
                d_x = self.target[0] - config.player_pos[0]
                threshold = self.get_tolerance() / math.sqrt(2)
                if abs(d_x) > threshold:
                    walk_counter = 0
                    if d_x < 0:
                        key_down('left')
                        while config.enabled and d_x < -1 * threshold and walk_counter < 60:
                            time.sleep(0.05)
                            walk_counter += 1
                            d_x = self.target[0] - config.player_pos[0]
                        key_up('left')
                    else:
                        key_down('right')
                        while config.enabled and d_x > threshold and walk_counter < 60:
                            time.sleep(0.05)
                            walk_counter += 1
                            d_x = self.target[0] - config.player_pos[0]
                        key_up('right')
                    counter -= 1
            else:
                d_y = self.target[1] - config.player_pos[1]
                if abs(d_y) > self.get_tolerance() / math.sqrt(2):
                    if d_y < 0:
                        up(d_y)
                    else:
                        key_down('down')
                        time.sleep(0.05)
                        press(Key.JUMP, 3, down_time=0.1)
                        key_up('down')
                        time.sleep(0.05)
                    counter -= 1
                    config.bot.wait_until_character_stop()
            error = utils.distance(config.player_pos, self.target)
            toggle = not toggle
            time.sleep(0.3)


class Buff(Command):
    """Uses each of Shadowers's buffs once."""

    def __init__(self):
        super().__init__(locals())
        self.cd120_buff_time = 0
        self.cd180_buff_time = 0
        self.cd200_buff_time = 0
        self.cd240_buff_time = 0
        self.cd900_buff_time = 0
        self.decent_buff_time = 0

    def main(self):
        # buffs = [Key.SPEED_INFUSION, Key.HOLY_SYMBOL, Key.SHARP_EYE, Key.COMBAT_ORDERS, Key.ADVANCED_BLESSING]
        # now = time.time()
        #
        # if self.cd120_buff_time == 0 or now - self.cd120_buff_time > 120:
        #     press(Key.EPIC_ADVENTURE, 2)
        #     self.cd120_buff_time = now
        # if self.cd180_buff_time == 0 or now - self.cd180_buff_time > 180:
        #     self.cd180_buff_time = now
        # if self.cd200_buff_time == 0 or now - self.cd200_buff_time > 200:
        #     press(Key.SHADOW_PARTNER, 2)
        #     self.cd200_buff_time = now
        # if self.cd240_buff_time == 0 or now - self.cd240_buff_time > 240:
        #     self.cd240_buff_time = now
        # if self.cd900_buff_time == 0 or now - self.cd900_buff_time > 900:
        #     press(Key.MAPLE_WARRIOR, 2)
        #     self.cd900_buff_time = now
        # if self.decent_buff_time == 0 or now - self.decent_buff_time > settings.buff_cooldown:
        #     for key in buffs:
        #         press(key, 3, up_time=0.3)
        #     self.decent_buff_time = now
        pass


class FlashJump(Command):
    """Performs a flash jump in the given direction."""

    FLASH_JUMP_DELTA = 0.13

    def __init__(self, direction, jump_times=2):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction)
        self.jump_times = settings.validate_positive_int(jump_times)

    @staticmethod
    def flash_jump(direction, jump_times, wait_time=None):
        if wait_time is None:
            wait_time = 0.2 if jump_times <= 1 else 0.3
        if jump_times <= 0:
            return
        if direction != 'up':
            if direction:
                key_down(direction)
            press(Key.JUMP, 1, down_time=0.02, up_time=0.1)
        else:
            press(Key.JUMP, 1, down_time=0.02, up_time=0.2)
            if direction:
                key_down(direction)
        if jump_times >= 2:
            jump_times = random.randint(jump_times + 1, jump_times + 2)
        press(Key.JUMP, jump_times - 1, down_time=0.02, up_time=0.02)
        if direction:
            key_up(direction)
        utils.sleep_in_floating(wait_time)

    def main(self):
        self.flash_jump(self.direction, self.jump_times)


class RopeLift(Command):
    """Performs a flash jump in the given direction."""

    def __init__(self, jump='False', wait_time=None):
        super().__init__(locals())
        self.jump = settings.validate_boolean(jump)
        self.wait_time = settings.validate_float(wait_time, nullable=True)

    def main(self):
        print(f"{self.jump}")
        if self.jump:
            time.sleep(0.1)
            press(Key.JUMP)
        press(Key.ROPE_LIFT, 2)
        if self.wait_time is not None:
            time.sleep(self.wait_time)
        else:
            time.sleep(0.3)
            config.bot.wait_until_character_stop()


class KeyControl(Command):
    """Performs a flash jump in the given direction."""

    def __init__(self, key, is_up):
        super().__init__(locals())
        self.key = key
        self.is_up = settings.validate_boolean(is_up)

    def main(self):
        if self.is_up:
            key_up(self.key)
        else:
            key_down(self.key)
        time.sleep(0.1)


def press_link_skills(link_skill_names, num_press=3, num_press_random_in_floating=True):
    interval = 0.07
    for lsn in link_skill_names:
        key = LinkSkill.get_skill_key(lsn)
        down_time = 0.01
        if lsn == 'TidalCrash':
            num_press = 1
            down_time = 0.1
        elif num_press_random_in_floating:
            num_press = random.randint(2, 4)
        if num_press is None:
            num_press = 0
        press(key, num_press, down_time=down_time, up_time=0.01)
        config.bot.random_async_press_meaningless_key(0.1)
        utils.sleep_in_floating(interval)


def execute_general_link_skill_template(link_skill_names, direction=None, direction_in_jumping=None, jump_times=0,
                                        up_jump_first=False, wait_until_character_stop=True,
                                        walk_time=0.0,
                                        num_press=3,
                                        num_press_random_in_floating=True,
                                        repetitions=1):
    execute_skill_template(lambda num_pressed: press_link_skills(link_skill_names,
                                                                 num_press=num_pressed,
                                                                 num_press_random_in_floating=num_press_random_in_floating),
                           direction, direction_in_jumping, jump_times, up_jump_first, wait_until_character_stop,
                           walk_time, num_press,
                           num_press_random_in_floating,
                           repetitions)


def execute_general_skill_template(key, direction=None, direction_in_jumping=None, jump_times=0, up_jump_first=False,
                                   walk_time=0.0,
                                   num_press=3,
                                   num_press_random_in_floating=True,
                                   repetitions=1):
    execute_skill_template(lambda num_pressed:
                           press(key, num_pressed, down_time=0.01, up_time=0.01),
                           direction, direction_in_jumping, jump_times, up_jump_first, True, walk_time, num_press,
                           num_press_random_in_floating,
                           repetitions)


def execute_skill_template(exec_func, direction=None, direction_in_jumping=None, jump_times=0, up_jump_first=False,
                           wait_until_character_stop=True,
                           walk_time=0.0,
                           num_press=3,
                           num_press_random_in_floating=True,
                           repetitions=1):
    if num_press_random_in_floating:
        num_press = random.randint(1, 4)
    if num_press is None:
        num_press = 0
    wait_time = 0
    for _ in range(repetitions):
        flash_jumped = False
        if direction and direction != 'up':
            key_down(direction)
            utils.sleep_in_floating(0.05)
        if walk_time != 0:
            utils.sleep_in_floating(walk_time)
        if up_jump_first:
            FlashJump.flash_jump('up', 4, 0.3)
        elif jump_times >= 1:
            FlashJump.flash_jump(direction, jump_times, 0.05)
            if direction_in_jumping:
                key_down(direction_in_jumping)
                utils.sleep_in_floating(0.05)
            wait_time = 0.3
            flash_jumped = True
            if direction == 'up':
                utils.sleep_in_floating(0.3)
        if direction_in_jumping:
            key_up(direction_in_jumping)

        exec_func(num_press)

        config.bot.random_async_press_meaningless_key(0.1)
        if direction:
            key_up(direction)
        if flash_jumped:
            if direction is not None and direction.lower() in ['up', 'down']:
                if wait_until_character_stop:
                    config.bot.wait_until_character_stop()
            else:
                utils.sleep_in_floating(wait_time)
        if up_jump_first:
            if wait_until_character_stop:
                config.bot.wait_until_character_stop()


class LinkSkill(Command):
    """Link skill"""
    LINK_SKILLS = {}

    @staticmethod
    def add_to_dic(skill_name, get_skill_key_func):
        if skill_name is not None:
            LinkSkill.LINK_SKILLS[skill_name.lower()] = get_skill_key_func
        else:
            print('Skill name is None, failed to add to dictionary')

    @staticmethod
    def get_skill_key(skill_name):
        if skill_name is not None:
            return LinkSkill.LINK_SKILLS[skill_name.lower()]()
        else:
            print('Skill name is None, failed to get skill key')

    def check_valid_link_skill(self):
        for sn in self.skill_names:
            if sn.lower() not in self.LINK_SKILLS:
                print(f'{sn} is not in Link Skill dictionary')
                raise ValueError(f'{sn} is not in Link Skill dictionary')

    def __init__(self, skill_names, direction=None, direction_in_jumping=None,
                 jump_times=0, up_jump_first='False', wait_until_character_stop='True', walk_time=0.0, num_press=3,
                 num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.skill_names = high_level_utils.split_str(skill_names, delimiter=':')
        self.check_valid_link_skill()

        self.direction = settings.validate_arrows(direction, nullable=True)
        self.direction_in_jumping = settings.validate_arrows(direction_in_jumping, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.wait_until_character_stop = settings.validate_boolean(wait_until_character_stop)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_link_skill_template(self.skill_names, self.direction, self.direction_in_jumping,
                                            up_jump_first=self.up_jump_first,
                                            wait_until_character_stop=self.wait_until_character_stop,
                                            jump_times=self.jump_times, walk_time=self.walk_time,
                                            num_press=self.num_press,
                                            num_press_random_in_floating=self.num_press_random_in_floating,
                                            repetitions=self.repetitions)


class Thunderbolt(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.THUNDERBOLT

    LinkSkill.add_to_dic('Thunderbolt', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.THUNDERBOLT, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class Annihilate(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.ANNIHILATE

    LinkSkill.add_to_dic('Annihilate', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.ANNIHILATE, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class DeepRising(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.DEEP_RISING

    LinkSkill.add_to_dic('DeepRising', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.DEEP_RISING, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class Ascension(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.ASCENSION

    LinkSkill.add_to_dic('Ascension', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.ASCENSION, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class Thunder(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.THUNDER

    LinkSkill.add_to_dic('Thunder', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.THUNDER, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class TidalCrash(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.TIDAL_CRASH

    LinkSkill.add_to_dic('TidalCrash', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.TIDAL_CRASH, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class Flash(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.FLASH

    LinkSkill.add_to_dic('Flash', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.FLASH, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class ThunderWallSeaWave(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.THUNDER_WALL_SEA_WAVE

    LinkSkill.add_to_dic('ThunderWallSeaWave', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.THUNDER_WALL_SEA_WAVE, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class Typhoon(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.TYPHOON

    LinkSkill.add_to_dic('Typhoon', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.TYPHOON, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class LightningSpearMultistrike(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.LIGHTNING_SPEAR_MULTISTRIKE

    LinkSkill.add_to_dic('LightningSpearMultistrike', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.LIGHTNING_SPEAR_MULTISTRIKE, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


class SharkTorpedo(Command):
    """Attacks using 'Thunderbolt' in a given direction."""

    def skill_key():
        return Key.SHARK_TORPEDO

    LinkSkill.add_to_dic('SharkTorpedo', skill_key)

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True', repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.SHARK_TORPEDO, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       repetitions=self.repetitions)


jump_and_attack = LinkSkill('THUNDERBOLT:TidalCRASH', jump_times=3, walk_time=0.05)


class PhalanxCharge(Command):
    """
    Uses 'PhalanxCharge' in a given direction
    """

    def __init__(self, direction=None, up_jump_first='False',
                 jump_times=0, walk_time=0, num_press=1, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump_first = settings.validate_boolean(up_jump_first)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.PHALANX_CHARGE, self.direction,
                                       up_jump_first=self.up_jump_first,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press, repetitions=self.repetitions)


class SolJanus(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=3):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.SOL_JANUS, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=False)


class ErdaShower(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=3):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.ERDA_SHOWER, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       walk_time=0.05)


class TrueArachnidReflection(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=3):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.TRUE_ARACHNID_REFLECTION, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press)


class SolarCrest(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=3):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.SOLAR_CREST, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press)


class HeroEcho(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=1, num_press_random_in_floating='False'):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press, nullable=True)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.HERO_ECHO, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating)


class RollOfDice(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=1, num_press_random_in_floating='False'):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press, nullable=True)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.ROLL_OF_DICE, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating)


class GuildBuffCriticalDamage(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=1, num_press_random_in_floating='False'):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press, nullable=True)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.G_BUFF_CRI, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating)


class GuildBuffDamage(Command):
    """
    Uses 'SolJanus' in a given direction, or towards the center of the map if
    no direction is specified.
    """

    def __init__(self, direction=None, jump_times=0, num_press=1, num_press_random_in_floating='False'):
        super().__init__(locals())
        self.direction = settings.validate_horizontal_arrows(direction, nullable=True)
        self.num_press = settings.validate_positive_int(num_press, nullable=True)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.jump_times = settings.validate_non_negative_int(jump_times)

    def main(self):
        execute_general_skill_template(Key.G_BUFF_DAM, self.direction,
                                       jump_times=self.jump_times,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating)
