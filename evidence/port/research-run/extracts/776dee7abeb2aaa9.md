source: file:///home/ghively/Vault/06-Research/_runs/qnap-ts-1685-ubuntu-port-2026-12-03/experiments/lcdmond-strings.txt
title: QTS lcdmond strings (A78 serial LCD)

strings -n 5 initrd/sbin/lcdmond | grep -i "A78|COMPRT|ttyS" (QTS 5.2.11.3683 initrd)

A78_Center_String("%s", linebuf)
A78_Close()
A78_Display_Char_On_LCD(%d, "%s")
A78_Fill_String(%d, "%s", linebuf)
A78_Is_Sync()...%d
A78_Manual_Adjustment(%d)
A78_Open(com%d, a78_op)
A78_parse_incoming_message()
A78_Receive_Message()
A78_Send_Command(%d)
A78_Set_Clock_Time()
A78_Set_LED(%d)
A78_Start_RTC_Display()
A78_Stop_RTC_Display()
A78_Turn_Off_Back_Light()
A78_Turn_On_Back_Light
A78_Turn_On_Back_Light()
A78_Wait_ACK
COMPRT4LCD
/dev/ttyS0
/dev/ttyS1
/dev/ttyS2
/dev/ttyS3
Read from A78... %d bytes read:
Sync with A78
