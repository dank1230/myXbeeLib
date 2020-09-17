import XBee
import time
import tkinter as tk
from tkinter import *

FRAME_SEND_COUNT                     = 1
FRAME_SEND_WAIT                      = 0.25

TB_LINE_COUNT                        = 25
TB_CHAR_COUNT                        = 100

frmMain = tk.Tk()
xb = XBee.XBee('COM5')
lineIdx = 0
apiFrames = []
sendCtr = 0

frmMain.title('xbee tx test')
frmMain.geometry('1050x550')
tbApiFramesSent = Text(frmMain, height = TB_LINE_COUNT, width = TB_CHAR_COUNT)
tbApiFramesSent.grid(row = 0, column = 0)
lblSendCtr = Label(frmMain)
lblSendCtr.grid(row = 1, column = 0)
frmMain.update()

while True:
    apiFrames = []
    for _ in range(FRAME_SEND_COUNT):
        apiFrames.append(xb.GetApiFrameTxReq(0, bytearray([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]), bytearray([0x00, 0x02]), 0, XBee.TX_REQ_OPT_DISABLE_ACK, bytearray([XBee.START_DELIM, XBee.ESC_CHAR, XBee.CMD_XON, XBee.CMD_XOFF, 1, 2, 3, 4])))
    xb.WriteSerRxBuff(apiFrames)
    sendCtr += len(apiFrames)
    for frame in apiFrames:
        if lineIdx == 0:
            tbApiFramesSent.delete('1.0', END)
        tbApiFramesSent.insert(tk.END, xb.StrApiFrame(frame) + '\n')
        lineIdx = (lineIdx + 1) % TB_LINE_COUNT
    lblSendCtr.config(text = str(sendCtr))
    frmMain.update()
    time.sleep(FRAME_SEND_WAIT)