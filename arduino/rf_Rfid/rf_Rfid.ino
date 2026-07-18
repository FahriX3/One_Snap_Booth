#include <SPI.h>
#include <MFRC522.h>
#include <RCSwitch.h>

// --- KONFIGURASI PIN ---
#define SS_PIN 10
#define RST_PIN 9
#define RELAY_PIN 3
// RF Receiver otomatis pakai PIN 2 (Interrupt 0) karena 'mySwitch.enableReceive(0)'

// --- OBJEK SENSOR ---
MFRC522 rfid(SS_PIN, RST_PIN);
RCSwitch mySwitch = RCSwitch();

// --- ID REMOTE KAMU ---
byte remoteID[] = {0xA3, 0x61, 0xC3, 0x1B}; 

// --- VARIABEL LOGIKA ---
unsigned long waktuTerakhirTerdeteksi = 0;
const long toleransiWaktu = 1500; // 1.5 Detik toleransi
bool statusRemoteAda = false;     // True = Remote di holder, False = Remote diambil

void setup() {
  Serial.begin(9600);
  digitalWrite(RELAY_PIN, HIGH); 
  pinMode(RELAY_PIN, OUTPUT);
  
  // 1. Init RFID
  SPI.begin();
  rfid.PCD_Init();
  
  // 2. Init RF Receiver
  mySwitch.enableReceive(0); // Receiver di Pin D2

  Serial.println("==========================================");
  Serial.println("  SISTEM PHOTOBOOTH SECURITY & TRIGGER");
  Serial.println("==========================================");
  Serial.println("Status Awal: Menunggu pembacaan sensor...");
}

void loop() {
  // --- BAGIAN 1: CEK RFID ---
  bool terdeteksiSaatIni = false;
  
  // Wakeup & Read Logic (Sama kayak sebelumnya)
  byte bufferATQA[2]; byte bufferSize = sizeof(bufferATQA);
  if (rfid.PICC_WakeupA(bufferATQA, &bufferSize) == MFRC522::STATUS_OK && rfid.PICC_ReadCardSerial()) {
    bool cocok = true;
    for (byte i = 0; i < 4; i++) {
      if (rfid.uid.uidByte[i] != remoteID[i]) { cocok = false; break; }
    }
    if (cocok) {
      terdeteksiSaatIni = true;
      waktuTerakhirTerdeteksi = millis();
    }
    rfid.PICC_HaltA(); rfid.PCD_StopCrypto1();
  }

  // Logic Timeout & Status Change
  bool statusLogikaBaru = (millis() - waktuTerakhirTerdeteksi < toleransiWaktu);

  if (statusLogikaBaru != statusRemoteAda) {
    if (statusLogikaBaru) {
      // Remote Ditaruh
      Serial.println("SYS:OFF"); // <--- KODE SIMPEL
      mySwitch.resetAvailable(); 
      delay(2000); // Delay dikit buat relay
      digitalWrite(RELAY_PIN, HIGH);
    } else {
      // Remote Diambil
      digitalWrite(RELAY_PIN, LOW);
      Serial.println("SYS:ON");  // <--- KODE SIMPEL
    }
    statusRemoteAda = statusLogikaBaru;
  }

  // --- BAGIAN 2: RF RECEIVER ---
  if (statusRemoteAda == false) {
    if (mySwitch.available()) {
      long value = mySwitch.getReceivedValue();
      if (value != 0) {
        // Kirim kode trigger dan value tombolnya
        Serial.print("TRIG:SHOOT|"); 
        Serial.println(value);
      }
      mySwitch.resetAvailable();
    }
  } else {
    mySwitch.resetAvailable(); 
  }
  delay(50);
}