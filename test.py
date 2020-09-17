import XBee
import time
import tkinter as tk
from tkinter import *

FRAME_SEND_COUNT                     = 1
FRAME_SEND_WAIT                      = 0.25

TB_LINE_COUNT                        = 25
TB_CHAR_COUNT                        = 100

apiFrames = []
xb = XBee.XBee('COM5')
frmMain = tk.Tk()

frmMain.title('xbee test')
frmMain.geometry('1900x550')

tbApiFramesSent = Text(frmMain, height = TB_LINE_COUNT, width = TB_CHAR_COUNT)
tbApiFramesSent.grid(row = 0, column = 0, sticky = tk.W + tk.E)
tbApiFramesRec = Text(frmMain, height = TB_LINE_COUNT, width = TB_CHAR_COUNT)
tbApiFramesRec.grid(row = 0, column = 1, sticky = tk.W + tk.E)
frmMain.update()

apiFrames = []
lineIdx = 0
while True:
    for _ in range(FRAME_SEND_COUNT):
        apiFrames.append(xb.GetApiFrameTxReq(0, bytearray([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]), bytearray([0x00, 0x02]), 0, XBee.TX_REQ_OPT_DISABLE_ACK, bytearray([1, 2, 3, 4])))
    xb.WriteSerRxBuff(apiFrames)
    for frame in apiFrames:
        if lineIdx == 0:
            tbApiFramesSent.delete('1.0', END)
        tbApiFramesSent.insert(tk.END, xb.StrApiFrame(frame) + '\n')
        lineIdx += 1
        lineIdx %= TB_LINE_COUNT
        frmMain.update()
    apiFrames = []
    time.sleep(FRAME_SEND_WAIT)