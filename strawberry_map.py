import time
import math
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY
from weather import requestWeather

# this will store all the weather data
w = requestWeather(42.36031, -71.09414)

display = PicoGraphics(display=DISPLAY_PICO_DISPLAY, rotate=270)
display.set_backlight(0.8)

STRAWBERRY_MAP = [
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2],
    [0, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 1, 4, 4, 4, 2, 2],
    [0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 4, 4, 4, 4, 0],
    [0, 3, 3, 5, 3, 3, 3, 3, 3, 3, 3, 1, 1, 3, 4, 4, 0],
    [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4],
    [3, 3, 3, 3, 3, 3, 5, 3, 3, 3, 3, 3, 5, 3, 3, 3, 4],
    [3, 5, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4],
    [3, 3, 3, 3, 3, 3, 3, 3, 3, 5, 3, 3, 3, 3, 3, 5, 4],
    [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4],
    [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4],
    [3, 3, 5, 3, 3, 3, 5, 3, 3, 3, 3, 5, 3, 4, 4, 4, 4],
    [0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 0],
    [0, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 0, 0],
    [0, 0, 0, 3, 3, 3, 3, 3, 5, 3, 3, 3, 4, 4, 0, 0, 0],
    [0, 0, 0, 0, 3, 3, 3, 3, 3, 3, 4, 4, 4, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 4, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0]]


def get_ripeness_color(display, temp):
    """returns (leaf, leaf_shadow, body, body_shadow, seed) colors"""
    if temp < 5: # frozen (light blue)
        return (display.create_pen(35, 79, 72), # leaf
                display.create_pen(22, 59, 64), # leaf shadow
                display.create_pen(111, 194, 217) , # body
                display.create_pen(65, 118, 133), # body shadow
                display.create_pen(252, 219, 179)) # seed
    
    elif temp < 18: # unripe 
        return (display.create_pen(123, 163, 121), # leaf
                display.create_pen(46, 92, 70), # leaf shadow
                display.create_pen(252, 219, 179), # body
                display.create_pen(250, 183, 150), # body shadow
                display.create_pen(148, 171, 118)) # seed
    
    elif temp < 30: # ripe (red)
        return (display.create_pen(123, 163, 121), # leaf
                display.create_pen(46, 92, 70), # leaf shadow
                display.create_pen(179, 68, 68), # body
                display.create_pen(148, 46, 66), # body shadow
                display.create_pen(252, 219, 179)) # seed
    
    else: # overripe (deep maroon)
        return (display.create_pen(227, 171, 107), # leaf
                display.create_pen(194, 153, 94), # leaf shadow
                display.create_pen(153, 35, 35), # body
                display.create_pen(64, 13, 23), # body shadow
                display.create_pen(227, 171, 107)) # seed   
        
    
def draw_map(display, color_map, x_off, y_off, scale, temp):
    
    leaf_pen, leaf_shadow_pen, body_pen, body_shadow_pen, seed_pen = get_ripeness_color(display, temp)
    
    for row_idx, row in enumerate(color_map):
        for col_idx, pixel in enumerate(row):
            if pixel == 0: continue # skip transparent background pixels
            
            # map pixel code to the correvt pen
            if pixel == 1: display.set_pen(leaf_pen)
            if pixel == 2: display.set_pen(leaf_shadow_pen)
            if pixel == 3: display.set_pen(body_pen)
            if pixel == 4: display.set_pen(body_shadow_pen)
            if pixel == 5: display.set_pen(seed_pen)
            
            
            # drawww
            display.rectangle(x_off + (col_idx * scale), 
                              y_off + (row_idx * scale), 
                              scale, scale)
            
current_temp = 40 # testing purposes

while True:
    
    display.set_pen(255)
    display.clear()
    width = 135
    height = 240
    
    # hover effect
    y_hover = int(10 * math.sin(time.ticks_ms() / 500))
    
    # draw strawberry
    draw_map(display, STRAWBERRY_MAP, 35, 100 + y_hover, 4, current_temp)
    
    display.update()
    time.sleep(0.01)