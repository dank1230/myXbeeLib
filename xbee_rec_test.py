import XBee
import time
import tkinter as tk
from tkinter import *

FRAME_REC_WAIT                       = 1

TB_LINE_COUNT                        = 25
TB_CHAR_COUNT                        = 100

frmMain = tk.Tk()
xb = XBee.XBee('/dev/ttyS0')
lineIdx = 0
apiFrames = []
recCtr = 0

frmMain.title('xbee rx test')
frmMain.geometry('850x450')
tbApiFramesRec = Text(frmMain, height = TB_LINE_COUNT, width = TB_CHAR_COUNT)
tbApiFramesRec.grid(row = 0, column = 0)
lblRecCtr = Label(frmMain)
lblRecCtr.grid(row = 1, column = 0)
frmMain.update()

while True:
    apiFrames = xb.ReadSerTxBuff()
    recCtr += len(apiFrames)
    for frame in apiFrames:
        if lineIdx == 0:
            tbApiFramesRec.delete('1.0', END)
        tbApiFramesRec.insert(tk.END, xb.StrApiFrame(frame) + '\n')
        lineIdx = (lineIdx + 1) % TB_LINE_COUNT
    lblRecCtr.config(text = str(recCtr))
    frmMain.update()
    time.sleep(FRAME_REC_WAIT)