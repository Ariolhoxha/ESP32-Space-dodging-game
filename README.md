# ESP32 Space dodging game (Programmed with MicroPython)

An Esp32 project using an OLED Display (0.91" 128x32 I2C SSD1306).






 ![20260210_231440](https://github.com/user-attachments/assets/11e7c742-f8a1-42a2-8f63-4f8e7f367c6a)



# 1. Parts used in the project.

   1. So all of the parts used are taken from a "KEYESTUDIO ESP32 Basic Learning Kit" except the screen.
   2. Esp32 : The Esp32 that is used is an ESP32-WROOM-32 (Below are the usages of each pin)
 ![esp32 pins](https://github.com/user-attachments/assets/b8c57c1c-fc9c-46a6-b001-a9bf10e2e00f)
   3. The screen used in the project is a small OLED screen, "Blue OLED LCD Display DIY Module 0.91 Inch 128x32 IIC I2C SSD1306 Driver IC DC 3.3V 5V."
   4. A Breadboard from the esp32 kit
   5. Buttons: Taken from the esp32 kit, too, with the yellow tops.
   
   (All of the pasts are bought in aliexpress)

# 2. Software and Librarys needed.
   1. I personally like to use Thonny at the moment as my main coding software.
   2. The only library used in this project is ssd1306.py wich is used for the screen. (The library code will be put in the code file.)

# 3. Schematic of the project
   1. OLED Display (0.91" 128x32 I2C SSD1306) to ESP32:

+ VCC →  5V
+ GND → GND
+ SCK → GPIO 22 (default I2C clock)
+ SDA → GPIO 21 (default I2C data)

   2. Buttons to ESP32:

+ Button 1 (Move Up) → GPIO 13 and GND
+ Button 2 (Move Down) → GPIO 12 and GND

   3. Placmend
+ The parts can be placed as you want, and based on what is more comfortable for you.
+ For me, the best way it worked was putting the esp32 on the bottom of the breadboard so the port won't be stopped by the other parts.
+ The screen was put on the top of the breadboard for a better-looking style
+ As for the buttons, they were put in the most comfortable spot so they wouldn't be hard to press
For wire organization, it's completely up to you. I recommend using breadboard jumper wires without the female or male tops on.
![pF0bN](https://github.com/user-attachments/assets/d10735e8-e48b-4bf6-b107-b4f7b2747e0b)

# 4. Game features / How to play.
+ The game is really simple, you start as a small rocked and you dodge the stars coming at you by moving up or down using the buttons. You can collect up to 5 hearts as the game goes on( when losing a hart you have a second of invisibility)
+ The slowdown ge,m as I call it, is just like a smiley face box, it is used to slow down the stars and increas you high score faster.
+ As you reach 500 points, you face the boss, which is a nother space ship, it has three rouds with are pretty hard in my opinion,n but can definitely get harder.
+ After beating the last boss, you finish the simple game by reaching the sun and committing suicide.

# 5. The future of the game
+ Well, for me, it was just a hobby thing, but I had fun. I'm planning on continuing the game, getting a bigger screen is the main goal right now, and with the new screen, expanding the story (Maybe even add some lore to a simple doging game)
+ I am open to criticism by anyone. I am not a pro and just trying to share my cool little gimmick game with other people.


Created by Joli.h
