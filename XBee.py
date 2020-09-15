import serial
import time
from collections import deque

# api frame types
API_FRAME_TYPE_RX_PACK               = 0x90
API_FRAME_TYPE_TX_REQ                = 0x10
API_FRAME_TYPE_REM_AT_CMD_REQ        = 0x17
API_FRAME_TYPE_REM_AT_CMD_RESP       = 0x97

# transmit options for transmit requests
TX_REQ_OPT_DISABLE_ACK               = 0x01
TX_REQ_OPT_BCAST_PAN                 = 0x02
TX_REQ_OPT_SEC_SESH_ENCRYPT          = 0x10

# options for remote at commands
REM_AT_CMD_OPT_DISABLE_ACK           = 0x01
REM_AT_CMD_OPT_APPLY_CHANGES         = 0x02
REM_AT_CMD_OPT_SEND_SECURELY         = 0x10

# reserved characters
START_DELIM                          = 0x7E
ESC_CHAR                             = 0x7D
CMD_XON                              = 0x11
CMD_XOFF                             = 0x13

# command mode
GUARD_TIME_SEC                       = 2
CMD_CHAR                             = '+'

# buffers
SER_RX_BUFF_SIZE                     = 768
SER_TX_BUFF_SIZE                     = 1056


class XBee():
    resChar = bytearray([START_DELIM, ESC_CHAR, CMD_XON, CMD_XOFF])
    byteBuff = bytearray()
    
    def __init__(self, serPort, serBaud = 9600):
        self.serial = serial.Serial(port = serPort, baudrate = serBaud)

    def ReadSerTxBuff(self):
        apiFrames = []
        byteCount = self.serial.inWaiting()
        for _ in range(byteCount):
            dataByte = self.serial.read()
            if dataByte == b'~':
                if self.CheckApiFrameRxPack(self.byteBuff):
                    apiFrames.append(self.byteBuff)
                self.byteBuff = bytearray()
            self.byteBuff.extend(dataByte)
        if self.CheckApiFrameRxPack(self.byteBuff):
            apiFrames.append(self.byteBuff)
            self.byteBuff = bytearray()
        return apiFrames

    def CheckApiFrameRxPack(self, apiFrame):
        apiFrame = self.UnescApiFrame(apiFrame)
        if len(apiFrame) < 16:
            print('length min error')
            return False
        elif len(apiFrame[3:-1]) != (apiFrame[1] << 8) + apiFrame[2]:
            print('length bytes error')
            return False
        elif (sum(apiFrame[3:]) & 0xFF) != 0xFF:
            print('checksum error')
            return False
        return True

    # the start delimeter (first byte) is not escaped
    def EscApiFrame(self, apiFrame):
        escApiFrame = bytearray()
        escApiFrame.append(apiFrame[0])
        for dataByte in apiFrame[1:]:
            if dataByte in this.resChar:
                escApiFrame.append(ESC_CHAR)
                escApiFrame.append(dataByte ^ 0x20)
            else:
                escApiFrame.append(dateByte)
        return escApiFrame

    def UnescApiFrame(self, apiFrame):
        unescApiFrame = bytearray()
        esc = False
        for dataByte in apiFrame:
            if esc:
                unescApiFrame.append(dataByte ^ 0x20)
                esc = False
            elif dataByte == ESC_CHAR:
                esc = True
            else:
                unescApiFrame.append(dataByte)
        return unescApiFrame

    def EnterCmdMode(self):
        print('entering command mode...')
        time.sleep(GUARD_TIME_SEC)
        self.serial.write((CMD_CHAR + CMD_CHAR + CMD_CHAR).encode('utf-8'))
        time.sleep(GUARD_TIME_SEC)
        response = ''
        while self.serial.inWaiting() > 0:
            response += self.serial.read().decode('utf-8')
        return response
    
    def SendAtCmd(self, cmdChars, paramVal = None):
        atCmd = 'AT' + cmdChars
        if paramVal != None:
            atCmd += paramVal.encode('hex')
        atCmd += '\r'
        print('sending at command:' + atCmd)
        self.serial.write(atCmd.encode('utf-8'))
        time.sleep(1)
        response = ''
        while self.serial.inWaiting() > 0:
            response += self.serial.read().decode('utf-8')
        return response

    def ExitCmdMode(self):
        print('exiting command mode...')
        return SendAtCmd('CN')
    
    def SendRemAtCmdReq(self, cmdChars, paramVal = bytearray(), frameId = 0, addr64 = 0xFFFFFFFFFFFFFFFF, addr16 = 0xFFFE, remCmdOpts = REM_AT_CMD_OPT_DISABLE_ACK):
        frameLen = len(paramVal) + 15
        lenHi = (frameLen & 0xFF00) >> 8
        lenLo = frameLen & 0x00FF
        apiFrame = bytearray([XB_START_DELIM, lenHi, lenLo, XB_FRAME_TYPE_REM_AT_CMD_REQ, frameId, addr64, addr16, remCmdOpts])
        apiFrame.extend(atcmd)
        if len(paramVal) > 0:
            frame.extend(paramVal)
        frame.append(0xFF - (sum(frame[3:]) & 0xFF))
        frame = self.Escape(frame)
        self.serial.write(frame)
    
    def SendTxReq(self, payloadData, frameId = 0, addr64 = 0xFFFFFFFFFFFFFFFF, addr16 = 0xFFFE, bcastRad = 0, txOpts = TX_REQ_OPT_DISABLE_ACK):
        frameLen = len(payloadData) + 14
        lenHi = (frameLen & 0xFF00) >> 8
        lenLo = frameLen & 0x00FF
        apiFrame = bytearray([START_DELIM, lenHi, lenLo, XB_FRAME_TYPE_TX_REQ, frameId, addr64, addr16, bcastRad, txOpts])
        apiFrame.extend(payloaddata)
        apiFrame.append(0xFF - (sum(apiFrame[3:]) & 0xFF))
        apiFrame = self.Escape(apiFrame)
        self.serial.write(apiFrame)