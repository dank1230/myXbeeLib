import XBee
import time
import tkinter as tk
from tkinter import *

apiFrames = []
xb = XBee.XBee('/dev/ttyS0')
frmMain = tk.Tk()

def FormatBytes(apiFrame):
    return " ".join("{:02X}".format(b) for b in apiFrame)

while True:
    apiFrames = xb.ReadSerTxBuff()
    for frame in apiFrames:
        print(FormatBytes(frame))
    time.sleep(5)