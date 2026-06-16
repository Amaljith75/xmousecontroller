import ctypes
import time
import pygame
import pyautogui


pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

DEADZONE = 0.14
BASE_SPEED = 950        
FAST_MULTIPLIER = 2.2
SLOW_MULTIPLIER = 0.45
SCROLL_SPEED = 7


class Point(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

user32 = ctypes.windll.user32

def get_mouse_pos():
    point = Point()
    user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y

def set_mouse_pos(x, y):
    user32.SetCursorPos(int(x), int(y))


def clean_axis(value):
    if abs(value) < DEADZONE:
        return 0.0
    sign = 1 if value > 0 else -1
    scaled = (abs(value) - DEADZONE) / (1 - DEADZONE)
    return sign * (scaled ** 1.45)


def button_pressed(controller, button):
    return controller.get_button(button) == 1


def main():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("No controller found. Connect your Xbox controller and run this again.")
        return

    controller = pygame.joystick.Joystick(0)
    controller.init()

    print(f"Using controller: {controller.get_name()}")
    print("Left stick = move mouse")
    print("A = left click, B = right click, X = double click")
    print("Left trigger = scroll down, right trigger = scroll up")
    print("Hold RB while moving = faster mouse")
    print("Hold LB while moving = slower precise mouse")
    print("Press Back/View to quit")

    last_a = last_b = last_x = False
    clock = pygame.time.Clock()
    carry_x = carry_y = 0.0

    while True:
        pygame.event.get()
        dt = max(clock.tick(120) / 1000, 0.001)

        
        x = clean_axis(controller.get_axis(0))
        y = clean_axis(controller.get_axis(1))

        speed = BASE_SPEED
        if button_pressed(controller, 5):
            speed *= FAST_MULTIPLIER
        if button_pressed(controller, 4):
            speed *= SLOW_MULTIPLIER

        if x or y:
            move_x = (x * speed * dt) + carry_x
            move_y = (y * speed * dt) + carry_y
            whole_x = int(move_x)
            whole_y = int(move_y)
            carry_x = move_x - whole_x
            carry_y = move_y - whole_y

            if whole_x or whole_y:
                mouse_x, mouse_y = get_mouse_pos()
                set_mouse_pos(mouse_x + whole_x, mouse_y + whole_y)
        else:
            carry_x = carry_y = 0.0

        
        a_now = button_pressed(controller, 0)
        b_now = button_pressed(controller, 1)
        x_now = button_pressed(controller, 2)

        if a_now and not last_a:
            pyautogui.click(button="left")
        if b_now and not last_b:
            pyautogui.click(button="right")
        if x_now and not last_x:
            pyautogui.doubleClick()

        last_a, last_b, last_x = a_now, b_now, x_now

        
        right_trigger = controller.get_axis(4)
        left_trigger = controller.get_axis(5)

        if right_trigger > 0.25:
            pyautogui.scroll(int(SCROLL_SPEED * right_trigger))
        if left_trigger > 0.25:
            pyautogui.scroll(int(-SCROLL_SPEED * left_trigger))
        if button_pressed(controller, 5):
            pyautogui.scroll(SCROLL_SPEED)
        if button_pressed(controller, 4):
            pyautogui.scroll(-SCROLL_SPEED)

    
        if button_pressed(controller, 6):
            print("Exiting.")
            break

        time.sleep(0.0005)

    pygame.quit()


if __name__ == "__main__":
    main()
