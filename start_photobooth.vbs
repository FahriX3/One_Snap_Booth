Set objFSO = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")

' Set folder aktif (working directory) ke lokasi script ini berada
WshShell.CurrentDirectory = objFSO.GetParentFolderName(WScript.ScriptFullName)

' Jalankan Web Admin Server (Tersembunyi)
WshShell.Run "python admin_server.py", 0, False

' Jalankan Program Utama Kamera (Tersembunyi, lalu Fullscreen)
WshShell.Run "python main_system2.py", 0, False
