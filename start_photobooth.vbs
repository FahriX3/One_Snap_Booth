Set objFSO = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")

' Set folder aktif (working directory) ke lokasi script ini berada
WshShell.CurrentDirectory = objFSO.GetParentFolderName(WScript.ScriptFullName)

' Jalankan python script secara tersembunyi (angka 0 berarti hide window)
WshShell.Run "python main_system2.py", 0, False
