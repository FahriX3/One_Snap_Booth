#include <SPI.h>
#include <MFRC522.h>

#define SS_PIN 10
#define RST_PIN 9

MFRC522 rfid(SS_PIN, RST_PIN);

// --- ID REMOTE KAMU ---
byte remoteID[] = {0xA3, 0x61, 0xC3, 0x1B}; 

// Variabel Timer
unsigned long waktuTerakhirTerdeteksi = 0;
const long toleransiWaktu = 1500; // 1.5 Detik (Biar lebih sabar)
bool statusRemoteAda = false;

void setup() {
  Serial.begin(9600);
  SPI.begin();
  rfid.PCD_Init();
  Serial.println("Sistem Siap! Menunggu Remote...");
}

void loop() {
  bool terdeteksiSaatIni = false;

  // --- BAGIAN SENSOR (HARDWARE) ---
  // 1. Coba Bangunkan Kartu (WUPA - Wake Up Command)
  // Ini lebih ampuh daripada PICC_IsNewCardPresent() biasa
  byte bufferATQA[2];
  byte bufferSize = sizeof(bufferATQA);
  MFRC522::StatusCode result = rfid.PICC_WakeupA(bufferATQA, &bufferSize);

  // 2. Jika ada respon, coba baca ID-nya
  if (result == MFRC522::STATUS_OK && rfid.PICC_ReadCardSerial()) {
    // Cek apakah ID-nya cocok?
    bool cocok = true;
    for (byte i = 0; i < 4; i++) {
      if (rfid.uid.uidByte[i] != remoteID[i]) {
        cocok = false;
        break;
      }
    }

    if (cocok) {
      terdeteksiSaatIni = true;
      waktuTerakhirTerdeteksi = millis(); // Reset timer
    }
    
    // Matikan komunikasi kartu sebentar (PENTING)
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
  }

  // --- BAGIAN LOGIKA STATUS (SOFTWARE) ---
  // Kita pakai logic "Masih Dianggap Ada" selama belum lewat batas waktu
  bool statusLogika = (millis() - waktuTerakhirTerdeteksi < toleransiWaktu);

  // Hanya kirim data ke Serial kalau status BERUBAH
  if (statusLogika != statusRemoteAda) {
    if (statusLogika) {
      Serial.println("REMOTE_OK");
    } else {
      Serial.println("REMOTE_DIAMBIL");
    }
    statusRemoteAda = statusLogika;
  }
  
  // Delay kecil untuk stabilitas CPU Arduino
  delay(50);
}