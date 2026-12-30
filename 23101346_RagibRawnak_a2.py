import random
import time
from OpenGL.GL import *
from OpenGL.GLUT import *

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"

game_state = STATE_PLAYING
score = 0
cheat_mode = False
last_time = time.time()
keys_pressed = {'left': False, 'right': False}

catcher_x = 0
catcher_y = -WINDOW_HEIGHT/2 + 30
catcher_width = 110
catcher_height = 20
catcher_speed = 400 
catcher_color = [1.0, 1.0, 1.0]

diamond_size = 15
diamond_x = 0
diamond_y = WINDOW_HEIGHT/2 - 50
diamond_fall_speed = 100
diamond_acceleration = 10
diamond_color = [1.0, 0.0, 1.0]

button_size = 40
button_y = WINDOW_HEIGHT/2 - 30
restart_button_x = -WINDOW_WIDTH/2 + 60
pause_button_x = 0
exit_button_x = WINDOW_WIDTH/2 - 60

def findZone(x1, y1, x2, y2):
   
    dx = x2 - x1
    dy = y2 - y1

    currentZone = "Zone 0"

    if dy > 0: #upper side
        
        if dx > 0: # upper right
            if dx > dy:
                currentZone = "Zone 0"
            else:
                currentZone = "Zone 1"
        elif dx < 0: # upper left
            if abs(dx) > dy:
                currentZone = "Zone 3"
            else:
                currentZone = "Zone 2"
    
    if dy < 0: #lower side
        
        if dx > 0: # lower right
            if dx > abs(dy):
                currentZone = "Zone 7"
            else:
                currentZone = "Zone 6"
        elif dx < 0: # lower left
            if abs(dx) > abs(dy):
                currentZone = "Zone 4"
            else:
                currentZone = "Zone 5"
    
    return currentZone

def changeValue(operation, x, y):
    if operation == "flip&negate":
        return (-y, -x)
    elif operation == "Xchange":
        return (-x, y)
    elif operation == "Ychange":
        return (x, -y)
    elif operation == "flip":
        return (y, x)
    return (x, y)

def convertToZoneZero(x, y, currentZone):
    zones = {
        "Zone 7": ("Zone 6", "flip&negate"),
        "Zone 6": ("Zone 5", "Xchange"),
        "Zone 5": ("Zone 4", "flip"),
        "Zone 4": ("Zone 3", "Ychange"),
        "Zone 3": ("Zone 2", "flip&negate"),
        "Zone 2": ("Zone 1", "Xchange"),
        "Zone 1": ("Zone 0", "flip")
    }

    while currentZone != "Zone 0":
        next_zone, operation = zones[currentZone]
        x, y = changeValue(operation, x, y)
        currentZone = next_zone
    return x, y

def convertToOriginalZone(x, y, originalZone):
    currentZone = "Zone 0"

    zones = {
        "Zone 0": ("Zone 1", "flip"),
        "Zone 1": ("Zone 2", "Xchange"),
        "Zone 2": ("Zone 3", "flip&negate"),
        "Zone 3": ("Zone 4", "Ychange"),
        "Zone 4": ("Zone 5", "flip"),
        "Zone 5": ("Zone 6", "Xchange"),
        "Zone 6": ("Zone 7", "flip&negate")
    }

    while currentZone != originalZone:
        next_zone, operation = zones[currentZone]
        x, y = changeValue(operation, x, y)
        currentZone = next_zone
    return x, y

def drawLine(x1, y1, x2, y2):
    
    currentZone = findZone(x1, y1, x2, y2)
    x1_conv, y1_conv = convertToZoneZero(x1, y1, currentZone)
    x2_conv, y2_conv = convertToZoneZero(x2, y2, currentZone)

    if x2_conv < x1_conv:
        x1_conv, x2_conv = x2_conv, x1_conv
        y1_conv, y2_conv = y2_conv, y1_conv

    dy = y2_conv - y1_conv
    dx = x2_conv - x1_conv


    if abs(dy) < 0.001: #horizontal line
        points_list = []
        x = x1_conv
        while x <= x2_conv:
            x_orig, y_orig = convertToOriginalZone(x, y1_conv, currentZone)
            points_list.append((x_orig, y_orig))
            x += 1
        return points_list

    if abs(dx) < 0.001: #vertical line
        points_list = []
        y = min(y1_conv, y2_conv)
        end_y = max(y1_conv, y2_conv)
        while y <= end_y:
            x_orig, y_orig = convertToOriginalZone(x1_conv, y, currentZone)
            points_list.append((x_orig, y_orig))
            y += 1
        return points_list

    d_int = 2 * dy - dx
    d_NE = 2 * (dy - dx)
    d_E = 2 * dy
    
    curr_d = d_int
    curr_x = x1_conv
    curr_y = y1_conv
    end_x = x2_conv

    points_list = []
    x_orig, y_orig = convertToOriginalZone(curr_x, curr_y, currentZone)
    points_list.append((x_orig, y_orig))

    while curr_x < end_x:
        if curr_d < 0: # East
            curr_d = curr_d + d_E
            curr_x = curr_x + 1
        else: # North East
            curr_d = curr_d + d_NE
            curr_x = curr_x + 1
            curr_y = curr_y + 1
        
        x_orig, y_orig = convertToOriginalZone(curr_x, curr_y, currentZone)
        points_list.append((x_orig, y_orig))
    
    return points_list

def drawPoints(points, r, g, b):
    glColor3f(r, g, b)
    glBegin(GL_POINTS)
    for x, y in points:
        glVertex2f(x, y)
    glEnd()

def drawDiamond(center_x, center_y, size):

    points1 = drawLine(center_x, center_y + size, center_x + size, center_y) #top to right
    points2 = drawLine(center_x + size, center_y, center_x, center_y - size) #right to bottom
    points3 = drawLine(center_x, center_y - size, center_x - size, center_y) #bottom to left
    points4 = drawLine(center_x - size, center_y, center_x, center_y + size) #left to top
    
    all_points = points1 + points2 + points3 + points4
    return all_points

def drawCatcher(center_x, center_y, width, height):

    points1 = drawLine(center_x - width/2, center_y, center_x - width/2, center_y + height) #left to top
    points2 = drawLine(center_x - width/2, center_y + height, center_x + width/2, center_y + height) #top to right
    points3 = drawLine(center_x + width/2, center_y + height, center_x + width/2, center_y) #right to bottom
    points4 = drawLine(center_x + width/2, center_y, center_x - width/2, center_y) #bottom to left
    
    all_points = points1 + points2 + points3 + points4
    return all_points

def drawLeftArrow(center_x, center_y, size):
    
    points1 = drawLine(center_x - size/2, center_y, center_x + size/2, center_y) #horizontal line
    points2 = drawLine(center_x - size/2, center_y, center_x, center_y + size/2) #top diagonal
    points3 = drawLine(center_x - size/2, center_y, center_x, center_y - size/2) #bottom diagonal
    return points1 + points2 + points3

def drawPlayIcon(center_x, center_y, size):

    points1 = drawLine(center_x - size/3, center_y, center_x + size/3, center_y + size/2) #left point to top
    points2 = drawLine(center_x + size/3, center_y + size/2, center_x + size/3, center_y - size/2) #top to bottom
    points3 = drawLine(center_x + size/3, center_y - size/2, center_x - size/3, center_y) #bottom to left
    
    return points1 + points2 + points3

def drawPauseIcon(center_x, center_y, size):

    points1 = drawLine(center_x - size/4, center_y - size/2, center_x - size/4, center_y + size/2) #left bar
    points2 = drawLine(center_x + size/4, center_y - size/2, center_x + size/4, center_y + size/2) #right bar
    
    return points1 + points2

def drawCross(center_x, center_y, size):

    points1 = drawLine(center_x - size/2, center_y - size/2, center_x + size/2, center_y + size/2) 
    points2 = drawLine(center_x + size/2, center_y - size/2, center_x - size/2, center_y + size/2) 
    
    return points1 + points2

def AABB_collision(x1, y1, w1, h1, x2, y2, w2, h2):


    box1_left = x1 - w1/2 #Catcher Hit-box
    box1_right = x1 + w1/2
    box1_top = y1 + h1/2
    box1_bottom = y1 - h1/2
    
    box2_left = x2 - w2/2 #Diamond Hit-box
    box2_right = x2 + w2/2
    box2_top = y2 + h2/2
    box2_bottom = y2 - h2/2
    
    return (box1_left < box2_right and
            box1_right > box2_left and
            box1_top > box2_bottom and
            box1_bottom < box2_top)

def spawnNewDiamond():
    
    global diamond_x, diamond_y, diamond_color, diamond_fall_speed
    diamond_x = random.randint(-WINDOW_WIDTH//2 + 50, WINDOW_WIDTH//2 - 50)
    diamond_y = WINDOW_HEIGHT/2 - 50

    diamond_color = [
        random.uniform(0.5, 1.0),
        random.uniform(0.5, 1.0),
        random.uniform(0.5, 1.0)
    ]

def restartGame():
    global game_state, score, diamond_fall_speed, diamond_y, catcher_color, catcher_x
    game_state = STATE_PLAYING
    score = 0
    diamond_fall_speed = 100
    catcher_x = 0
    catcher_color = [1.0, 1.0, 1.0]
    spawnNewDiamond()
    print("Starting Over")

def checkButtonClick(mouse_x, mouse_y):

    world_x = mouse_x - WINDOW_WIDTH/2
    world_y = WINDOW_HEIGHT/2 - mouse_y
    
    if (abs(world_x - restart_button_x) < button_size/2 and #check restart
        abs(world_y - button_y) < button_size/2):
        restartGame()
        return True
    
    if (abs(world_x - pause_button_x) < button_size/2 and #check pause/play
        abs(world_y - button_y) < button_size/2):
        global game_state
        if game_state == STATE_PLAYING:
            game_state = STATE_PAUSED
        elif game_state == STATE_PAUSED:
            game_state = STATE_PLAYING
        return True
    
    if (abs(world_x - exit_button_x) < button_size/2 and #check exit
        abs(world_y - button_y) < button_size/2):
        print(f"Goodbye. Final Score: {score}")
        glutLeaveMainLoop()
        return True
    
    return False

def keyboard(key, x, y):
    global cheat_mode
    if key == b'c' or key == b'C':
        cheat_mode = not cheat_mode
        if cheat_mode:
            print("Cheat Mode: ON")
        else:
            print("Cheat Mode: OFF")

def specialKeys(key, x, y):
    global keys_pressed
    if game_state == STATE_PLAYING and not cheat_mode:
        if key == GLUT_KEY_LEFT:
            keys_pressed['left'] = True
        elif key == GLUT_KEY_RIGHT:
            keys_pressed['right'] = True

def specialKeysUp(key, x, y):
    global keys_pressed
    if key == GLUT_KEY_LEFT:
        keys_pressed['left'] = False
    elif key == GLUT_KEY_RIGHT:
        keys_pressed['right'] = False

def mouse(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        checkButtonClick(x, y)

def update(delta_time):
    global diamond_y, diamond_fall_speed, score, game_state, catcher_color, diamond_x, catcher_x
    
    if game_state == STATE_GAME_OVER:
        return
    
    if game_state == STATE_PLAYING:

        if not cheat_mode:
            if keys_pressed['left']:
                catcher_x -= catcher_speed * delta_time # new position = old position - speed * delta_time
                if catcher_x < -WINDOW_WIDTH/2 + catcher_width/2: #capping the boundaries
                    catcher_x = -WINDOW_WIDTH/2 + catcher_width/2
            if keys_pressed['right']:
                catcher_x += catcher_speed * delta_time
                if catcher_x > WINDOW_WIDTH/2 - catcher_width/2:
                    catcher_x = WINDOW_WIDTH/2 - catcher_width/2

        diamond_y -= diamond_fall_speed * delta_time
        diamond_fall_speed += diamond_acceleration * delta_time
        
        if cheat_mode:
            target_x = diamond_x
            if catcher_x < target_x:
                catcher_x += min(catcher_speed * delta_time, target_x - catcher_x) #slowly move towards the diamond
            elif catcher_x > target_x:
                catcher_x -= min(catcher_speed * delta_time, catcher_x - target_x)
        
        if AABB_collision(catcher_x, catcher_y, catcher_width, catcher_height,
                         diamond_x, diamond_y, diamond_size * 2, diamond_size * 2):
            score += 1
            print(f"Score: {score}")
            spawnNewDiamond()
        
        if diamond_y < -WINDOW_HEIGHT/2:
            game_state = STATE_GAME_OVER
            catcher_color = [1.0, 0.0, 0.0]
            print(f"Game Over. Final Score: {score}")

def display():
    global last_time
    
    current_time = time.time()
    delta_time = current_time - last_time
    last_time = current_time
    
    update(delta_time)
    
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    if game_state != STATE_GAME_OVER:
        diamond_points = drawDiamond(diamond_x, diamond_y, diamond_size)
        drawPoints(diamond_points, diamond_color[0], diamond_color[1], diamond_color[2])
    
    catcher_points = drawCatcher(catcher_x, catcher_y, catcher_width, catcher_height)
    drawPoints(catcher_points, catcher_color[0], catcher_color[1], catcher_color[2])
    

    restart_points = drawLeftArrow(restart_button_x, button_y, button_size)
    drawPoints(restart_points, 0.0, 0.8, 0.8)
    
    if game_state == STATE_PLAYING:
        pause_points = drawPauseIcon(pause_button_x, button_y, button_size)
    else:
        pause_points = drawPlayIcon(pause_button_x, button_y, button_size)
    drawPoints(pause_points, 1.0, 0.75, 0.0)
    
    exit_points = drawCross(exit_button_x, button_y, button_size)
    drawPoints(exit_points, 1.0, 0.0, 0.0)
    
    glutSwapBuffers()
    glutPostRedisplay()

def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)    
    glLoadIdentity()               
    glOrtho(-WINDOW_WIDTH/2, WINDOW_WIDTH/2, -WINDOW_HEIGHT/2, WINDOW_HEIGHT/2, -1.0, 1.0)  
    glMatrixMode(GL_MODELVIEW)

def main():
    global last_time
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"CatchDaDiamond")
    
    glClearColor(0.0, 0.0, 0.0, 1.0)
    
    setup_projection()
    
    last_time = time.time()
    spawnNewDiamond()
    
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(specialKeys)
    glutSpecialUpFunc(specialKeysUp)
    glutMouseFunc(mouse)
    
    glutPostRedisplay()
    
    glutMainLoop()

if __name__ == "__main__":
    main()