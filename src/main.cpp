/***************************************************
DFPlayer - A Mini MP3 Player For Arduino
 <https://www.dfrobot.com/product-1121.html>

 ***************************************************
 This example shows the basic function of library for DFPlayer.

 Created 2016-12-07
 By [Angelo qiao](Angelo.qiao@dfrobot.com)

 GNU Lesser General Public License.
 See <http://www.gnu.org/licenses/> for details.
 All above must be included in any redistribution
 ****************************************************/

/***********Notice and Trouble shooting***************
 1.Connection and Diagram can be found here
 <https://www.dfrobot.com/wiki/index.php/DFPlayer_Mini_SKU:DFR0299#Connection_Diagram>
 2.This code is tested on Arduino Uno, Leonardo, Mega boards.
 ****************************************************/

#include "Arduino.h"
#include "DFRobotDFPlayerMini.h"
#include <SoftwareSerial.h>
#include <avr/sleep.h>

SoftwareSerial softSerial(10, 11);
#define FPSerial softSerial

DFRobotDFPlayerMini myDFPlayer;
void printDetail(uint8_t type, int value);

// Pin configuration
int inPin = 2;    // Motion detector connected to digital pin 2
unsigned long lastMotionTime = 0; // Variable to store the time of the last motion signal
unsigned long waitTime = 30000; // Wait time in milliseconds (30 seconds)
bool musicPlaying = false;

// Function declarations
void wakeUp();
void enterSleepMode();

bool init_dfplayer(){
  FPSerial.begin(9600);
  Serial.begin(9600);

  Serial.println();
  Serial.println(F("DFRobot DFPlayer Mini Demo"));
  Serial.println(F("Initializing DFPlayer ... (May take 3~5 seconds)"));

  if (!myDFPlayer.begin(FPSerial, true, true)) {  // Use serial to communicate with mp3.
    Serial.println(F("Unable to begin:"));
    Serial.println(F("1.Please recheck the connection!"));
    Serial.println(F("2.Please insert the SD card!"));
    while(true){
      delay(1000); // Code to compatible with ESP8266 watchdog.
      if (init_dfplayer()){
        break;
      }
    }
  }
  return true;
}

void setup() {
  pinMode(inPin, INPUT);    // Sets the digital pin as input
  
  init_dfplayer();
  Serial.println(F("DFPlayer Mini online."));
  myDFPlayer.volume(15);  // Set volume value. From 0 to 30

  // Attach interrupt to pin 2
  //attachInterrupt(digitalPinToInterrupt(inPin), wakeUp, RISING);
}

void loop() {
  // Check if a motion signal was detected
  if (digitalRead(inPin) == HIGH) {
    Serial.println("Motion detected!");

    // Set the time of the last motion signal
    lastMotionTime = millis();

    // Start music if not already playing
    if (!musicPlaying) {
      Serial.println("Starting music...");
      myDFPlayer.start();  // Play the first mp3
      musicPlaying = true;
    } else {
      Serial.println("Music still playing...");
    }
  }

  // Check if the wait time has elapsed
  if (millis() - lastMotionTime >= waitTime && musicPlaying) {
    Serial.println("Stopping music after " + static_cast<String>(waitTime) + "ms");
    myDFPlayer.pause();
    musicPlaying = false;
  }

  // If no motion is detected and music is not playing, enter sleep mode
  //if (!musicPlaying && millis() - lastMotionTime >= waitTime) {
  //  Serial.println("Entering sleep mode...");
  //  enterSleepMode();
  //}

  if (myDFPlayer.available()) {
    printDetail(myDFPlayer.readType(), myDFPlayer.read()); // Print the detail message from DFPlayer to handle different errors and states.
  }
}

void enterSleepMode() {
  set_sleep_mode(SLEEP_MODE_PWR_DOWN); // Set sleep mode to power down
  sleep_enable(); // Enable sleep mode
  sleep_mode();   // Put the Arduino into sleep mode

  // The Arduino will continue from here after waking up
  sleep_disable(); // Disable sleep mode after waking up
  Serial.println("Woke up from sleep!");
}

void wakeUp() {
  // This function will be called when the interrupt occurs
  // It doesn't need to do anything, just wakes up the Arduino
}

void printDetail(uint8_t type, int value) {
  switch (type) {
    case TimeOut:
      Serial.println(F("Time Out!"));
      break;
    case WrongStack:
      Serial.println(F("Stack Wrong!"));
      break;
    case DFPlayerCardInserted:
      Serial.println(F("Card Inserted!"));
      break;
    case DFPlayerCardRemoved:
      Serial.println(F("Card Removed!"));
      break;
    case DFPlayerCardOnline:
      Serial.println(F("Card Online!"));
      break;
    case DFPlayerUSBInserted:
      Serial.println("USB Inserted!");
      break;
    case DFPlayerUSBRemoved:
      Serial.println("USB Removed!");
      break;
    case DFPlayerPlayFinished:
      Serial.print(F("Number:"));
      Serial.print(value);
      Serial.println(F(" Play Finished!"));
      break;
    case DFPlayerError:
      Serial.print(F("DFPlayerError:"));
      switch (value) {
        case Busy:
          Serial.println(F("Card not found"));
          break;
        case Sleeping:
          Serial.println(F("Sleeping"));
          break;
        case SerialWrongStack:
          Serial.println(F("Get Wrong Stack"));
          break;
        case CheckSumNotMatch:
          Serial.println(F("Check Sum Not Match"));
          break;
        case FileIndexOut:
          Serial.println(F("File Index Out of Bound"));
          break;
        case FileMismatch:
          Serial.println(F("Cannot Find File"));
          break;
        case Advertise:
          Serial.println(F("In Advertise"));
          break;
        default:
          break;
      }
      break;
    default:
      break;
  }
}