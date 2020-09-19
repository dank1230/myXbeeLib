import time
import XBee
import tkinter as tk
from tkinter import *

#*********************************************************************************************************
#constants
#*********************************************************************************************************
LBL_WIDTH                            = 25

ROW_IDX_XB_NTWK_HEAD                 = 0
ROW_IDX_XB_NTWK_CHAN                 = 1
ROW_IDX_XB_NTWK_PAN                  = 2
ROW_IDX_XB_NTWK_MAC                  = 3
ROW_IDX_XB_ADDR_HEAD                 = 4
ROW_IDX_XB_ADDR_SER                  = 5
ROW_IDX_XB_ADDR_SOURCE               = 6
ROW_IDX_XB_ADDR_DEST_HI              = 7
ROW_IDX_XB_ADDR_DEST_LO              = 8
ROW_IDX_XB_DIAG_HEAD                 = 9
ROW_IDX_XB_DIAG_FW                   = 10
ROW_IDX_XB_DIAG_BL                   = 11
ROW_IDX_XB_DIAG_HW                   = 12
ROW_IDX_BTN_PROP_GET                 = 13
ROW_IDX_BTN_PROP_SET                 = 14
ROW_COUNT                            = 15

COL_IDX_XB_0                         = 0
COL_IDX_XB_1                         = 1
COL_IDX_XB_2                         = 2
COL_COUNT                            = 3

SER_PORT_XBEE_0                      = 'COM5'

ADDR16_XB_UNKNOWN                    = bytearray([0xFF, 0xFE])
ADDR16_XB_0                          = bytearray([0x00, 0x00])
ADDR64_XB_1                          = bytearray([0x00,0x13,0xA2,0x00,0x41,0xC7,0xA2,0xA5])
ADDR64_XB_2                          = bytearray([0x00,0x13,0xA2,0x00,0x41,0xBF,0x55,0xBB])

#*********************************************************************************************************
#program
#*********************************************************************************************************
xbee = XBee.XBee(SER_PORT_XBEE_0)

frmMain = tk.Tk()
frmMain.title("device manager")
frmMain.geometry('830x450')

# top-left label is blank for this program
lblBlank = Label(frmMain, width = LBL_WIDTH, anchor = 'w')
lblBlank.grid(row = 0, column = 0)

# build descriptor labels for rows
rowDesc = [Label()] * ROW_COUNT 
for rowIdx in range(ROW_COUNT):    
    rowDesc[rowIdx] = Label(frmMain, width = LBL_WIDTH, anchor = 'w')
    rowDesc[rowIdx].grid(row = rowIdx + 1, column = 0)
        
# build descriptor labels for columns
colDesc = [Label()] * COL_COUNT 
for colIdx in range(COL_COUNT):    
    colDesc[colIdx] = Label(frmMain, width = LBL_WIDTH)
    colDesc[colIdx].grid(row = 0, column = colIdx + 1)

# build textboxes for get/set data fields
paramValField = [[Text()] * COL_COUNT] * ROW_COUNT 
for rowIdx in range(ROW_COUNT - 2):
    rowOfCols = [Text()] * COL_COUNT
    for colIdx in range(COL_COUNT):
        tb = Text(frmMain, height = 1, width = 20)
        tb.grid(row = rowIdx + 1, column = colIdx + 1, sticky = tk.W + tk.E)
        rowOfCols[colIdx] = tb
    paramValField[rowIdx] = rowOfCols

# row labels for properties
rowDesc[ROW_IDX_XB_NTWK_HEAD].config(text =               "networking")
rowDesc[ROW_IDX_XB_NTWK_CHAN].config(text =                     "       channel")
rowDesc[ROW_IDX_XB_NTWK_PAN].config(text =                      "       pan")
rowDesc[ROW_IDX_XB_NTWK_MAC].config(text =                      "       mac mode")
rowDesc[ROW_IDX_XB_ADDR_HEAD].config(text =               "addressing")
rowDesc[ROW_IDX_XB_ADDR_SER].config(text =                      "       serial")
rowDesc[ROW_IDX_XB_ADDR_SOURCE].config(text =                   "       16-bit source address")
rowDesc[ROW_IDX_XB_ADDR_DEST_HI].config(text =                  "       16-bit dest address high")
rowDesc[ROW_IDX_XB_ADDR_DEST_LO].config(text =                  "       16-bit dest address low")
rowDesc[ROW_IDX_XB_DIAG_HEAD].config(text =               "diagnostics")
rowDesc[ROW_IDX_XB_DIAG_FW].config(text =                       "       firmware")
rowDesc[ROW_IDX_XB_DIAG_BL].config(text =                       "       bootloader")
rowDesc[ROW_IDX_XB_DIAG_HW].config(text =                       "       hardware")

# column labels for xbees
colDesc[COL_IDX_XB_0].config(text =                        "xbee 0")
colDesc[COL_IDX_XB_1].config(text =                        "xbee 1")
colDesc[COL_IDX_XB_2].config(text =                        "xbee 2")

# greyout unused textboxes
for colIdx in range(COL_COUNT):
    paramValField[ROW_IDX_XB_NTWK_HEAD][colIdx].config(background = "lightgrey")
    paramValField[ROW_IDX_XB_ADDR_HEAD][colIdx].config(background = "lightgrey")
    paramValField[ROW_IDX_XB_DIAG_HEAD][colIdx].config(background = "lightgrey")
    
frmMain.update()

def GetPropsXbee0(event):
    if xbee.EnterCmdMode():
        for rowIdx in range(ROW_COUNT):
            paramValField[rowIdx][COL_IDX_XB_0].delete(1.0, tk.END)
        paramValField[ROW_IDX_XB_NTWK_CHAN][COL_IDX_XB_0].insert(tk.END, '{:02X}'.format(int(xbee.SendAtCmd('CH'), 16))) 
        paramValField[ROW_IDX_XB_NTWK_PAN][COL_IDX_XB_0].insert(tk.END, '{:04X}'.format(int(xbee.SendAtCmd('ID'), 16)))  
        paramValField[ROW_IDX_XB_NTWK_MAC][COL_IDX_XB_0].insert(tk.END, '{:02X}'.format(int(xbee.SendAtCmd('MM'), 16)))  
        paramValField[ROW_IDX_XB_ADDR_SER][COL_IDX_XB_0].insert(tk.END, '{:08X}'.format(int(xbee.SendAtCmd('SH'), 16)) + '{:08X}'.format(int(xbee.SendAtCmd('SL'), 16))) 
        paramValField[ROW_IDX_XB_ADDR_SOURCE][COL_IDX_XB_0].insert(tk.END, '{:04X}'.format(int(xbee.SendAtCmd('MY'), 16)))
        paramValField[ROW_IDX_XB_ADDR_DEST_HI][COL_IDX_XB_0].insert(tk.END, '{:08X}'.format(int(xbee.SendAtCmd('DH'), 16)))
        paramValField[ROW_IDX_XB_ADDR_DEST_LO][COL_IDX_XB_0].insert(tk.END, '{:08X}'.format(int(xbee.SendAtCmd('DL'), 16)))
        paramValField[ROW_IDX_XB_DIAG_FW][COL_IDX_XB_0].insert(tk.END, '{:04X}'.format(int(xbee.SendAtCmd('VR'), 16)))     
        paramValField[ROW_IDX_XB_DIAG_BL][COL_IDX_XB_0].insert(tk.END, '{:04X}'.format(int(xbee.SendAtCmd('VH'), 16)))     
        paramValField[ROW_IDX_XB_DIAG_HW][COL_IDX_XB_0].insert(tk.END, '{:04X}'.format(int(xbee.SendAtCmd('HV'), 16)))     
        xbee.ExitCmdMode()

def SetPropsXbee0(event):
    if xbee.EnterCmdMode():
        xbee.SendAtCmd('CH', paramValField[ROW_IDX_XB_NTWK_CHAN][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('ID', paramValField[ROW_IDX_XB_NTWK_PAN][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('MM', paramValField[ROW_IDX_XB_NTWK_MAC][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('MY', paramValField[ROW_IDX_XB_ADDR_SOURCE][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('DH', paramValField[ROW_IDX_XB_ADDR_DEST_HI][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('DL', paramValField[ROW_IDX_XB_ADDR_DEST_LO][COL_IDX_XB_0].get("1.0", "end-1c"))
        xbee.SendAtCmd('WR')
        xbee.ExitCmdMode()

def ConfigPropXbeeN(addr64, atCmd, paramVal = ''):
    apiFrames = []
    cmdStatus = ''
    queryVal = ''
    ConfigPropXbeeN.frameId = (ConfigPropXbeeN.frameId + 1) % 255
    apiFrames.append(xbee.GetApiFrameRemAtCmdReq(
        ConfigPropXbeeN.frameId,
        addr64,
        ADDR16_XB_UNKNOWN,
        XBee.REM_AT_CMD_OPT_DISABLE_ACK,
        bytearray(atCmd, 'ascii'),
        bytearray.fromhex(paramVal)))
    xbee.WriteSerRxBuff(apiFrames)
    print('sending remote at command:' +  atCmd)
    if paramVal != '':
        print('parameter:' + paramVal)
    time.sleep(1)
    apiFrames = xbee.ReadSerTxBuff()
    if len(apiFrames) > 0:
        respFrame = apiFrames[0]
        if respFrame[3] == XBee.API_FRAME_TYPE_REM_AT_CMD_RESP and \
           respFrame[4] == ConfigPropXbeeN.frameId and \
           respFrame[5:13] == addr64 and \
           chr(respFrame[15]) + chr(respFrame[16]) == atCmd:
            cmdStatus = xbee.GetRemAtCmdRespStatus(respFrame[17])
            if cmdStatus == 'OK' and len(respFrame[18:-1]) > 0:
                for val in respFrame[18:-1]:
                    queryVal += "{:02X}".format(val)
                print('query value:' + queryVal)
    print("command status:" + cmdStatus)
    return queryVal
# static variable in this function for frameId
ConfigPropXbeeN.frameId = 0

def GetPropXbeeN(addr64, atCmd):
    return ConfigPropXbeeN(addr64, atCmd)
    
def SetPropXbeeN(addr64, atCmd, paramVal):
    return ConfigPropXbeeN(addr64, atCmd, paramVal)

def GetPropsXbeeN(xbeeNum, addr64):
    for rowIdx in range(ROW_COUNT):
        paramValField[rowIdx][xbeeNum].delete(1.0, tk.END)
    paramValField[ROW_IDX_XB_NTWK_CHAN][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'CH')) 
    paramValField[ROW_IDX_XB_NTWK_PAN][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'ID'))  
    paramValField[ROW_IDX_XB_NTWK_MAC][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'MM'))  
    paramValField[ROW_IDX_XB_ADDR_SER][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'SH') + GetPropXbeeN(addr64, 'SL')) 
    paramValField[ROW_IDX_XB_ADDR_SOURCE][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'MY'))
    paramValField[ROW_IDX_XB_ADDR_DEST_HI][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'DH'))
    paramValField[ROW_IDX_XB_ADDR_DEST_LO][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'DL'))   
    paramValField[ROW_IDX_XB_DIAG_FW][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'VR'))     
    paramValField[ROW_IDX_XB_DIAG_BL][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'VH'))     
    paramValField[ROW_IDX_XB_DIAG_HW][xbeeNum].insert(tk.END, GetPropXbeeN(addr64, 'HV'))

def SetPropsXbeeN(xbeeNum, addr64):
    SetPropXbeeN(addr64, 'CH', paramValField[ROW_IDX_XB_NTWK_CHAN][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'ID', paramValField[ROW_IDX_XB_NTWK_PAN][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'MM', paramValField[ROW_IDX_XB_NTWK_MAC][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'MY', paramValField[ROW_IDX_XB_ADDR_SOURCE][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'DH', paramValField[ROW_IDX_XB_ADDR_DEST_HI][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'DL', paramValField[ROW_IDX_XB_ADDR_DEST_LO][xbeeNum].get("1.0", "end-1c"))
    SetPropXbeeN(addr64, 'WR', '')
    
def GetPropsXbee1(event):
    GetPropsXbeeN(1, ADDR64_XB_1)
    
def SetPropsXbee1(event):
    SetPropsXbeeN(1, ADDR64_XB_1)
    
def GetPropsXbee2(event):
    GetPropsXbeeN(2, ADDR64_XB_2)
    
def SetPropsXbee2(event):
    SetPropsXbeeN(2, ADDR64_XB_2)
    
btnXbeeProps = [[Button()] * 2] * COL_COUNT
for colIdx in range(COL_COUNT):
    btnPropGet = Button(frmMain)
    btnPropSet = Button(frmMain)
    btnPropGet.grid(column = colIdx + 1, row = ROW_IDX_BTN_PROP_GET + 1, sticky = tk.W + tk.E)
    btnPropSet.grid(column = colIdx + 1, row = ROW_IDX_BTN_PROP_SET + 1, sticky = tk.W + tk.E)
    btnPropGet.config(text = 'get properties')
    btnPropSet.config(text = 'set properties')
    btns = [btnPropGet, btnPropSet]
    btnXbeeProps[colIdx] = btns
    
btnXbeeProps[COL_IDX_XB_0][0].bind('<Button>', GetPropsXbee0)
btnXbeeProps[COL_IDX_XB_0][1].bind('<Button>', SetPropsXbee0)
btnXbeeProps[COL_IDX_XB_1][0].bind('<Button>', GetPropsXbee1)
btnXbeeProps[COL_IDX_XB_1][1].bind('<Button>', SetPropsXbee1)
btnXbeeProps[COL_IDX_XB_2][0].bind('<Button>', GetPropsXbee2)
btnXbeeProps[COL_IDX_XB_2][1].bind('<Button>', SetPropsXbee2)
