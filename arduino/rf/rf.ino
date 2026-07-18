#include <RCSwitch.h>

RCSwitch mySwitch = RCSwitch();

void setup() {
  Serial.begin(9600);
  
  // 0 artinya kita pakai Interrupt 0 yang ada di PIN D2
  mySwitch.enableReceive(0); 
  
  Serial.println("Receiver Ready di Pin D2. Silakan pencet remotenya!");
}

void loop() {
  if (mySwitch.available()) {
    // Kalau berhasil baca, kodenya muncul di sini
    long value = mySwitch.getReceivedValue();

    if (value == 0) {
      Serial.println("Sinyal dapet, tapi kodenya gak dikenal (Unknown encoding)");
    } else {
      Serial.print("KODE REMOTE: ");
      Serial.print(value);
      Serial.print(" | Bit: ");
      Serial.print(mySwitch.getReceivedBitlength());
      Serial.print(" | Protokol: ");
      Serial.println(mySwitch.getReceivedProtocol());
    }

    mySwitch.resetAvailable(); // Siap-siap terima sinyal berikutnya
  }
}