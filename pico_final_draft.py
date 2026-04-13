import math, time
import props
import json
import pixil
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY
from weather import requestWeather

# --- weather API call ---
w = requestWeather(42.36031, -71.09414)

# --- button constants --- 
lastLetter = ''
buttonDown = False

# --- state constants --- 
MAIN_SCREEN = 0
WATER_SCREEN = 1
STATS_SCREEN = 2
HARVEST_SCREEN = 3
STORE_SCREEN = 4
current_screen = MAIN_SCREEN

is_watered_hour = False
is_harvested_hour = False
ripeness_status = ""
harvest_count = 0
last_harvest_hour = ""
current_hour = ""

# --- drawing constants ---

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

# strawberry
STRAWBERRY_MAP = props.strawberry

# watering related
tipping_end_time = 0
bucket_colors = [(179, 87, 75), # light brown
                 (64, 13, 23), # dark brown
                  (111, 194, 217)] # light blue

def setup():
    global precip_cm, current_temp, ripeness_status, harvest_count, is_watered_hour, is_harvested_hour
    
    # initialize weather data
    try:
        # w = requestWeather(42.36031, -71.09414)
        current_temp = w.getTemperature()
        precip_cm = sum(w.getPrecipitationAmount('hours'))[0] # get total amount of precipitation over the next hour, if it exists
    except:
        current_temp = w.getTemperature() # if no rain data, just get the temp and set precip to 0
        precip_cm = 1.0
        
    # initialize ripeness status based on current temperature ONLY
    if current_temp < 32: ripeness_status = "frozen"
    elif current_temp < 60: ripeness_status = "unripe"
    elif current_temp < 80: ripeness_status = "ripe"
    else: ripeness_status = "overripe"
    
    # load data from json
    stored = load_app_data()
    harvest_count = stored['total_harvest']
    
    # reset hourly variables as needed
    when = w.getTime()
    current_hour = when.hour24()
    if current_hour != stored['saved_hour']:
        is_harvested_hour = False
        is_watered_hour = False
        # save the new hour so that next reset is set to next hour
        save_app_data(harvest_count, stored['last_harvest_hour'], current_hour)
    else:
        # same hour. checked if watered/harvested already
        is_harvested_hour = (current_hour == stored['last_harvest_hour'])

def draw():
    # clear screen (white background)
    fill(rgb(214, 230, 170))
    rect(0, 0, 135, 240)
    
    if current_screen == MAIN_SCREEN:
        draw_main_ui()
    elif current_screen == WATER_SCREEN:
        draw_water_ui()
    elif current_screen == STATS_SCREEN:
        draw_stats_ui()
    elif current_screen == HARVEST_SCREEN:
        draw_harvest_ui()
    elif current_screen == STORE_SCREEN:
        draw_store_ui()
    
# --- UI functions ---

def draw_main_ui():
    
    # --- temperature ---
    fill(rgb(34, 46, 32))
    textAlign(CENTER, CENTER)
    textFont('bitmap8', 32)
    # get the temperature to show on screen
    text(f' {current_temp:.1f}°', width/2, height/4)
    
    # --- draw strawberry ---
    y_hover = int(10 * sin(time.ticks_ms() / 400))
    draw_strawberry_map(30, 100 + y_hover, 4, current_temp)
    
    # --- button prompts and icons --- 
    
    # show alert if there's rain coming up this hour
    if precip_cm > 0: # if there's rain and it hasn't been used
        # draw droplet
        fill(rgb(65, 118, 133))
        triangle(ybut_x - 10, ybut_y, ybut_x + 10, ybut_y, ybut_x, ybut_y - 20)
        circle(ybut_x, ybut_y, 20)
        # if it hasn't been used to water yet, show "!"
        if not is_watered_hour:
            fill('white')
            textFont('bitmap8', 16)
            text('!', ybut_x, ybut_y)
            
    # draw heart icon for stats screen
    heart_color = [(179, 68, 68)]
    HEART_MAP = props.heart_icon
    draw_from_map(xbut_x - 7, xbut_y - 7, 2, HEART_MAP, heart_color)
    
    # draw strawberry for summary screen
    straw_icon_colors = [(123, 163, 121), (46, 92, 70), (179, 68, 68), (148, 46, 66), (252, 219, 179), (110, 25, 42)]
    draw_from_map(bbut_x, bbut_y, 1, STRAWBERRY_MAP, straw_icon_colors)
            
    
def draw_water_ui():
    
    # write precipitation level
    fill(rgb(35, 79, 72))
    textAlign(CENTER, CENTER)
    textFont('bitmap8', 16)
    text(f'Rainwater:', width/2, height/8)
    textFont('bitmap8', 24)
    text(f' {precip_cm:.1f} cm', width/2, height/4)
    
    # bucket
    now = time.ticks_ms()
    bucket_x = 25
    bucket_y = 100
    bucket_scale = 4
    textFont('bitmap8', 16)
    if now < tipping_end_time:
        POURING_MAP = props.pouring_can
        draw_from_map(bucket_x, bucket_y, bucket_scale, POURING_MAP, bucket_colors)
        text('Watering...', width/2, height/5*4)
    elif is_watered_hour and precip_cm > 0:
        EMPTY_MAP = props.empty_can
        draw_from_map(bucket_x, bucket_y, bucket_scale, EMPTY_MAP, bucket_colors)
        text('Watered!', width/2, height/5*4)
        # home button
        draw_home_button()
    elif precip_cm == 0:
        EMPTY_MAP = props.empty_can
        draw_from_map(bucket_x, bucket_y, bucket_scale, EMPTY_MAP, bucket_colors)
        text('No rain...', width/2, height/5*4)
        draw_home_button()
    else:
        draw_bucket(bucket_x, bucket_y, bucket_scale, precip_cm)
        text('Water now?', width/2, height/5*4)
        text('Y', ybut_x, ybut_y)
        text('N', xbut_x, xbut_y)
        
def draw_stats_ui():
    global is_harvested_hour, harvest_count
    textAlign(CENTER, CENTER)
    fill(rgb(34, 36, 32))
    textFont('bitmap8', 24)
    text(f'Status:', width/2, 40)
    textFont('bitmap8', 32)
    text(ripeness_status.upper(), width/2, 80)
    
    # harvest option displayed depending on status
    textFont('bitmap8', 16)
    if ripeness_status == 'ripe':
        if not is_harvested_hour:
            text('Pick me?', width/2, 160)
            text('Y', ybut_x, ybut_y)
            text('N', xbut_x, xbut_y)
        else:
            text("Been picked!", width/2, 160)
            draw_home_button()
    else:
        text('Not ready...', width/2, 160)
        draw_home_button()
        
def draw_harvest_ui():
    fill(rgb(34, 36, 32))
    textFont('bitmap8', 32)
    text(f'{harvest_count}', width/2, height/5)
    
    # draw little bucket art (TODO: make different art for different numbers of strawberries)
    BASKET_MAP = props.strawberry_box
    basket_colors = {
        0 : (64, 13, 2),
        1 : (179, 68, 68),
        2 : (153, 35, 35),
        3 : (69, 122, 96),
        4 : (53, 74, 64),
        5 : (209, 104, 90),
        6 : (179, 115, 75),
        7 : (227, 171, 107),
    }
    
    draw_from_map(30, 100, 3, BASKET_MAP, basket_colors)
    
    textFont('bitmap8', 16)
    if harvest_count == 0:
        text('Slow harvest...', width/2, height/5*4)
    elif harvest_count < 10:
        text('Sweet!', width/2, height/5*4)
    elif harvest_count < 50:
        text('An abundance.', width/2, height/5*4)
    else:
        text('<3', width/2, height/5*4)
        
    draw_home_button()
    
def draw_store_ui():
    fill(rgb(34, 36, 32))
    textFont('bitmap8', 32)
    text('store:', width/2, height/5)
    
    # pie
    PIE_MAP = pixil.StrawberryPie().map
    pie_colors = pixil.StrawberryPie().colors
    draw_from_map(width/4, height/3, 3, PIE_MAP, pie_colors)
    
    draw_home_button()
    
# --- main UI art ---

def draw_strawberry_map(x_off, y_off, scale, temp):
    colors = get_ripeness_values(ripeness_status)
    draw_from_map(x_off, y_off, scale, STRAWBERRY_MAP, colors)
            
def get_ripeness_values(ripeness):
    """returns color values as (leaf, leaf_shadow, body, body_shadow, seed) based on ripeness_status"""
    if ripeness == 'frozen': # frozen
        return [(35, 79, 72), (22, 59, 64), (111, 194, 217), (65, 118, 133), (252, 219, 179), (110, 25, 42)]
    elif ripeness == 'unripe': # unripe
        return [(123, 163, 121), (46, 92, 70), (252, 219, 179), (250, 183, 150), (148, 171, 118), (110, 25, 42)]
    elif ripeness == 'ripe': # ripe
        return [(123, 163, 121), (46, 92, 70), (179, 68, 68), (148, 46, 66), (252, 219, 179), (110, 25, 42)]
    else: # overripe
        return [(227, 171, 107), (194, 153, 94), (153, 35, 35), (64, 13, 23), (227, 171, 107), (110, 25, 42)]
    
# --- precipitation ---

def draw_bucket(x_off, y_off, scale, precip):

    # choose bucket fullness based on precipitation value
    if precip == 0:
        BUCKET_MAP = props.empty_can
    elif precip < 0.5:
        BUCKET_MAP = props.low_can
    elif precip < 1:
        BUCKET_MAP = props.medium_can
    else:
        BUCKET_MAP = props.high_can
        
    draw_from_map(x_off, y_off, scale, BUCKET_MAP, bucket_colors)
    
def harvest_strawberry():
    global harvest_count, is_harvested_hour
    
    # get current hour
    when = w.getTime()
    current_hour = when.hour24()
    
    harvest_count += 1
    is_harvested_hour = True
    
    # save both the total harvest count and specific hour as the last pick time
    save_app_data(harvest_count, current_hour, current_hour)
    
# --- button logic helpers ---

def buttonRelease(letter):
    global buttonDown, lastLetter
    print(f'released {letter}')
    lastLetter = letter
    buttonDown = False

def buttonPress(button):
    global current_screen, tipping_end_time, is_watered_hour, is_harvested_hour, harvest_count
    
    if current_screen == MAIN_SCREEN:
        if button == 'Y': current_screen = WATER_SCREEN
        if button == 'X': current_screen = STATS_SCREEN
        if button == 'B': current_screen = HARVEST_SCREEN
    
    elif current_screen == WATER_SCREEN:
        if button == 'Y': # yes
            print('yes')
            if not is_watered_hour:
                print('Watering...')
                is_watered_hour = True
                tipping_end_time = time.ticks_ms() + 1000
            else:
                print('Already watered!')
                
        if button == 'X': current_screen = MAIN_SCREEN 
    
    elif current_screen == STATS_SCREEN:
        if button == 'Y' and ripeness_status == 'ripe' and not is_harvested_hour:
            harvest_strawberry()
        if button == 'X': current_screen = MAIN_SCREEN
        
    elif current_screen == HARVEST_SCREEN:
        if button == 'X': current_screen = MAIN_SCREEN
        elif button == 'Y': current_screen = STORE_SCREEN
        
    elif current_screen == STORE_SCREEN:
        if button == 'X': current_screen = HARVEST_SCREEN
            
# --- general helpers ---

def draw_from_map(x_off, y_off, scale, prop_map, color_map):
    
    for row_idx, row in enumerate(prop_map):
        for col_idx, pixel in enumerate(row):
            if pixel == 0: continue # transparent background
            
            # get color from map code
            r, g, b = color_map[pixel-1]
            fill(rgb(r, g, b))
            
            # draw the pixel
            rect(x_off + (col_idx * scale), 
                 y_off + (row_idx * scale), 
                 scale, scale)
            
# --- universal icons ---

def draw_home_button():
    rect(xbut_x - 2, xbut_y, 5, 10)
    rect(xbut_x + 8, xbut_y, 5, 10)
    rect(xbut_x - 2, xbut_y, 15, 5)
    triangle(xbut_x - 5, xbut_y, xbut_x + 15, xbut_y, xbut_x + 5, xbut_y - 10,)
    
# --- data loading from JSON ---
def save_app_data(count, harvest_hour, current_hour):
    data = {
        "total_harvest": count,
        "last_harvest_hour" : harvest_hour,
        "saved_hour" : current_hour
    }
    with open('./strawberry_data.json', 'r') as f:
        json.dump(data, f)
        print('data saved!')

def load_app_data():
    try:
        with open('./strawberry_data.json', 'r') as f:
            print('found json')
            return json.load(f)
    except: # default values if the file doesn't exist or can't load
        return {
            "total_harvest" : 0,
            "last_harvest_hour" : 0,
            "saved_hour" : 0
        }
        

