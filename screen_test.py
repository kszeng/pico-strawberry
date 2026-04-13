import math, time
import props
import json
import pixil
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY
from weather import requestWeather

# --- CONSTANTS ---
# text colors (RGB)
main_text = (179, 87, 75)

# button coordinates
abut_x = 0
abut_y = 0 

bbut_x = 10 
bbut_y = 10

xbut_x = 110
xbut_y = 220

ybut_x = 25
ybut_y = 220

# screen dimensions
width = 135
height = 240

# --- HELPERS ---

def draw_home_button():
    global xbut_x, xbut_y, ybut_x, ybut_y
    rect(xbut_x - 2, xbut_y, 5, 10)
    rect(xbut_x + 8, xbut_y, 5, 10)
    rect(xbut_x - 2, xbut_y, 15, 5)
    triangle(xbut_x - 5, xbut_y, xbut_x + 15, xbut_y, xbut_x + 5, xbut_y - 10,)
    
def draw_from_map(x_off, y_off, scale, prop_map, color_map):
    
    for row_idx, row in enumerate(prop_map):
        for col_idx, pixel in enumerate(row):
            if pixel == 0: continue # transparent background
            
            # get color from map code
            r, g, b = color_map[pixel]
            fill(rgb(r, g, b))
            
            # draw the pixel
            rect(x_off + (col_idx * scale), 
                 y_off + (row_idx * scale), 
                 scale, scale)
            
# --- MAIN LOOP ---

# clear screen (white background)
fill(rgb(214, 230, 170))
rect(0, 0, 135, 240)
    
fill(rgb(34, 36, 32))
textFont('bitmap8', 24)

# jam
JAM_MAP = pixil.StrawberryJam().map
jam_colors = pixil.StrawberryJam().colors
draw_from_map(width/10, height/10, 3, JAM_MAP, jam_colors)
text('x 2', width*0.55, height/4)

# pie
PIE_MAP = pixil.StrawberryPie().map
pie_colors = pixil.StrawberryPie().colors
draw_from_map(width/8, height/10*3.7, 3, PIE_MAP, pie_colors)

# cake
CAKE_MAP = pixil.StrawberryCake().map
cake_colors = pixil.StrawberryCake().colors
draw_from_map(width/8, height/10*6, 3, CAKE_MAP, cake_colors)

draw_home_button()
