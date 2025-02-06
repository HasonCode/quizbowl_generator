import pyautogui as pyg
import google.generativeai as genai
import time
# 740,162, click, type next page, 817, 258, then 1460, 1060
pyg.moveTo(1100,65)
pyg.click()
pyg.moveTo(1100,918)
pyg.drag(0,500,duration= 0.2,button = "left")
# #first page
def screenshotter(length:int, save_directory:str, file_name:str):
    pyg.screenshot(f"{save_directory}/{file_name}1.png",(813,482,665,612))
    for i in range(length-1):
        pyg.click(620,168)
        time.sleep(0.1)
        pyg.screenshot(f"{save_directory}/{file_name}{i+2}.png",(817,258,670,802))
        
screenshotter(28,"military_history","milhist")


mouse_not_clicked = True
pyg.mouseInfo()