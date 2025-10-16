"""A collection of all commands that a Kanna can use to interact with the game."""

import math
import random
import time

from src.common import config, settings, utils
from src.common.vkeys import press, key_down, key_up
from src.routine.components import Command


# List of key mappings
class Key:
    # Movement
    JUMP = 'space'
    TELEPORT = 'd'

    # Skills
    CHAIN_LIGHTNING = 'a'
    FROZEN_ORB = 's'
    THUNDER_SPHERE = 'q'
    BOLT_BARRAGE = 'end'
    JUPITER_THUNDER = 'f'
    LIGHTNING_ORB = 'page down'
    BLIZZARD = '`'
    SPIRIT_OF_SNOW = 'f1'
    ABSOLUTE_ZERO_AURA = 'f2'
    ICE_AGE = 'r'
    FROZEN_LIGHTNING = 'f4'

    # Buffs
    INFINITY = 'f5'
    UNRELIABLE_MEMORY = 'f6'

    # Commons
    ROPE_LIFT = 'space'
    ERDA_SHOWER = 'o'
    SOL_JANUS = 'i'


#########################
#       Commands        #
#########################
teleport_distance = settings.move_tolerance
horizon_teleport_distance = 0.5 * teleport_distance
jump_and_teleport_distance = 2 * settings.move_tolerance


def up(dy):
    if abs(dy) > jump_and_teleport_distance:
        jump = 'True' if abs(dy) > 1.6 * settings.move_tolerance else 'False'
        print(f"dy={dy}, 1.6*move_tolerance={1.6 * settings.move_tolerance}, jump={jump}")
        RopeLift(jump=jump).main()
    elif abs(dy) > teleport_distance:
        teleport('up', jump=True, jump_times=2)
    else:
        teleport('up')


class RopeLift(Command):
    """Performs a RopeLift."""

    def __init__(self, jump='False'):
        super().__init__(locals())
        self.jump = settings.validate_boolean(jump)

    def main(self):
        print(f"{self.jump}")
        if self.jump:
            time.sleep(0.1)
            press(Key.JUMP)
        press(Key.ROPE_LIFT, 2)
        time.sleep(1.2)
        if self.jump:
            time.sleep(0.3)


def step(direction, target):
    """
    Performs one movement step in the given DIRECTION towards TARGET.
    Should not press any arrow keys, as those are handled by Auto Maple.
    """

    if config.stage_fright and direction != 'up' and utils.bernoulli(0.75):
        utils.sleep_in_floating(utils.rand_float(0.1, 0.3))
    d_y = target[1] - config.player_pos[1]
    if direction == 'down':
        press(Key.JUMP, 3)
    elif direction == 'up':
        up(d_y)
        return
    teleport(direction)


class Adjust(Command):
    """Fine-tunes player position using small movements."""

    def get_tolerance(self):
        return settings.adjust_tolerance if self.custom_tolerance is None else float(self.custom_tolerance)

    def __init__(self, x, y, max_steps=5, custom_tolerance=None):
        super().__init__(locals())
        self.target = (float(x), float(y))
        self.max_steps = settings.validate_non_negative_int(max_steps)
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
                    walkOrTeleport(d_x, threshold, self.target[0])
                    counter -= 1
            else:
                d_y = self.target[1] - config.player_pos[1]
                if abs(d_y) > self.get_tolerance() / math.sqrt(2):
                    if d_y < 0:
                        up(d_y)
                    else:
                        key_down('down')
                        utils.sleep_in_floating(0.05)
                        press(Key.JUMP, 3, down_time=0.1)
                        key_up('down')
                        utils.sleep_in_floating(0.05)
                    counter -= 1
            error = utils.distance(config.player_pos, self.target)
            toggle = not toggle


def walkOrTeleport(d_x, threshold, target):
    walk_counter = 0
    if d_x < 0:
        key_down('left')
        if d_x <= horizon_teleport_distance:
            while config.enabled and d_x < -1 * threshold and walk_counter < 60:
                utils.sleep_in_floating(0.05)
                walk_counter += 1
                d_x = target - config.player_pos[0]
            key_up('left')
        else:
            teleport('left')
    else:
        key_down('right')
        if d_x <= horizon_teleport_distance:
            while config.enabled and d_x > threshold and walk_counter < 60:
                utils.sleep_in_floating(0.05)
                walk_counter += 1
                d_x = target - config.player_pos[0]
            key_up('right')
        else:
            teleport('right')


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


class Teleport(Command):
    """
    Teleports in a given direction, jumping if specified. Adds the player's position
    to the current Layout if necessary.
    """

    def __init__(self, direction, jump='False', jump_times=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction)
        self.jump = settings.validate_boolean(jump)
        self.jump_times = settings.validate_positive_int(jump_times)

    def main(self):
        teleport(self.direction, self.jump, self.jump_times)


def teleport(direction, jump=None, jump_times=1):
    num_press = 2
    num_press = round(utils.random_float_in_floating(num_press, 1.0 / num_press))
    utils.sleep_in_floating(0.05)
    if jump is None and direction == 'up':
        jump = True
    elif jump is None:
        jump = False
    if direction in ['up', 'down']:
        num_press = 2
    if direction != 'up':
        key_down(direction)
        utils.sleep_in_floating(0.05)
    if jump:
        if direction == 'down':
            press(Key.JUMP, 3, down_time=0.1)
        if direction == 'up':
            press(Key.JUMP, 1, down_time=0.01, up_time=0.01)
    if direction == 'up':
        key_down(direction)
        if jump and jump_times > 1:
            utils.sleep_in_floating(0.02)
            press(Key.JUMP, jump_times, down_time=0.01, up_time=0.01)
            utils.sleep_in_floating(jump_times * 0.015)
        utils.sleep_in_floating(0.05)
    press(Key.TELEPORT, num_press)
    key_up(direction)
    utils.sleep_in_floating(0.05)
    if settings.record_layout:
        config.layout.add(*config.player_pos)


class FlashJump(Command):
    """Performs a flash jump in the given direction."""

    FLASH_JUMP_DELTA = 0.15

    def __init__(self, direction, jump_times=2):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction)
        self.jump_times = settings.validate_positive_int(jump_times)

    @staticmethod
    def flash_jump(direction, jump_times, wait_time=None):
        if jump_times <= 0:
            return
        if direction != 'up':
            if direction:
                key_down(direction)
            press(Key.JUMP, 1, down_time=0.02, up_time=0.1)
        else:
            press(Key.JUMP, 1, down_time=0.02, up_time=0.0)
            if direction:
                key_down(direction)
        press(Key.JUMP, jump_times - 1, down_time=0.02, up_time=0.02)
        if direction:
            key_up(direction)
        if wait_time is not None:
            utils.sleep_in_floating(wait_time)
        else:
            utils.sleep_in_floating(jump_times * FlashJump.FLASH_JUMP_DELTA)

    @staticmethod
    def up_jump_and_flash_jump(direction, jump_times, wait_time=0.4):
        FlashJump.flash_jump('up', 3, 0.01)
        key_down(direction)
        utils.sleep_in_floating(0.1)
        if jump_times > 0:
            press(Key.JUMP, jump_times - 1, up_time=0.02, down_time=0.02)
        key_up(direction)
        utils.sleep_in_floating(wait_time)

    def main(self):
        self.flash_jump(self.direction, self.jump_times)


def execute_general_skill_template(key, direction=None, dir_tp_before=None, dir_tp_after=None, jump_times=0,
                                   up_jump=False,
                                   walk_time=0,
                                   num_press=3,
                                   num_press_random_in_floating=True,
                                   repetitions=1):

    if num_press_random_in_floating:
        num_press = random.randint(1, 4)
    for _ in range(repetitions):
        if dir_tp_before:
            teleport(dir_tp_before)
        if direction and direction != 'up':
            key_down(direction)
        if walk_time != 0:
            utils.sleep_in_floating(walk_time)
        if up_jump:
            FlashJump.up_jump_and_flash_jump(direction, jump_times, 0.05)
        elif jump_times >= 1:
            FlashJump.flash_jump(direction, jump_times, 0.05)
        press(key, num_press, down_time=0.01, up_time=0.01)
        if dir_tp_after:
            teleport(dir_tp_after)
        if direction:
            key_up(direction)


class ChainLightning(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.CHAIN_LIGHTNING,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class FrozenOrb(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.FROZEN_ORB,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class ThunderSphere(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.THUNDER_SPHERE,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class BoltBarrage(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.BOLT_BARRAGE,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class JupiterThunder(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.JUPITER_THUNDER,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class LightningOrb(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.LIGHTNING_ORB,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class Blizzard(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.BLIZZARD,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class SpiritOfSnow(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.SPIRIT_OF_SNOW,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class AbsoluteZeroAura(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.ABSOLUTE_ZERO_AURA,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class IceAge(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.ICE_AGE,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class FrozenLightning(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.FROZEN_LIGHTNING,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class SolJanus(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.SOL_JANUS,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)


class ErdaShower(Command):
    """Attacks using 'Peacemaker' in a given direction."""

    def __init__(self, direction=None, up_jump='False',
                 jump_times=0, walk_time=0, num_press=3, num_press_random_in_floating='True',
                 dir_tp_before=None, dir_tp_after=None, repetitions=1):
        super().__init__(locals())
        self.direction = settings.validate_arrows(direction, nullable=True)
        self.up_jump = settings.validate_boolean(up_jump)
        self.jump_times = settings.validate_non_negative_int(jump_times)
        self.walk_time = settings.validate_float(walk_time)
        self.num_press = settings.validate_positive_int(num_press)
        self.num_press_random_in_floating = settings.validate_boolean(num_press_random_in_floating)
        self.dir_tp_before = settings.validate_arrows(dir_tp_before, nullable=True)
        self.dir_tp_after = settings.validate_arrows(dir_tp_after, nullable=True)
        self.repetitions = settings.validate_positive_int(repetitions)

    def main(self):
        execute_general_skill_template(Key.ERDA_SHOWER,
                                       direction=self.direction,
                                       up_jump=self.up_jump,
                                       jump_times=self.jump_times, walk_time=self.walk_time,
                                       num_press=self.num_press,
                                       num_press_random_in_floating=self.num_press_random_in_floating,
                                       dir_tp_before=self.dir_tp_before,
                                       dir_tp_after=self.dir_tp_after,
                                       repetitions=self.repetitions)