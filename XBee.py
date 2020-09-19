import serial
import time

# api frame length
API_FRAME_LEN_MIN                    = 5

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
            if dataByte == b'~' and len(self.byteBuff) > 0:
                frame = self.UnescApiFrame(self.byteBuff)
                self.byteBuff = bytearray()
                if self.CheckApiFrameRxPack(frame):
                    apiFrames.append(frame)
            self.byteBuff.extend(dataByte)
        if len(self.byteBuff) > 0:
            frame = self.UnescApiFrame(self.byteBuff)
            if self.CheckApiFrameRxPack(frame):
                apiFrames.append(frame)
                self.byteBuff = bytearray()
        return apiFrames

    def CheckApiFrameRxPack(self, apiFrame):
        if len(apiFrame) < API_FRAME_LEN_MIN:
            print('length min error:' + self.StrApiFrame(apiFrame))
            return False
        elif len(apiFrame[3:-1]) != (apiFrame[1] << 8) + apiFrame[2]:
            print('length bytes error:' + self.StrApiFrame(apiFrame))
            return False
        elif (sum(apiFrame[3:]) & 0xFF) != 0xFF:
            print('checksum error:' + self.StrApiFrame(apiFrame))
            return False
        return True

    def StrApiFrame(self, apiFrame):
        return ' '.join('{:02X}'.format(dataByte) for dataByte in apiFrame)
        
    def EscApiFrame(self, apiFrame):
        escApiFrame = bytearray()
        escApiFrame.append(apiFrame[0])
        for dataByte in apiFrame[1:]:
            if dataByte in self.resChar:
                escApiFrame.append(ESC_CHAR)
                escApiFrame.append(dataByte ^ 0x20)
            else:
                escApiFrame.append(dataByte)
        return escApiFrame

    def UnescApiFrame(self, apiFrame):
        unescApiFrame = bytearray()
        unescApiFrame.append(apiFrame[0])
        esc = False
        for dataByte in apiFrame[1:]:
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
        print('response:' + response)
        return (response == 'OK\r')
    
    def SendAtCmd(self, cmdChars, paramVal = ''):
        print('sending at command:' + cmdChars)
        atCmd = 'AT' + cmdChars
        if paramVal != '':
            print('parameter:' + paramVal)
            atCmd += paramVal
        atCmd += '\r'
        self.serial.write(atCmd.encode('utf-8'))
        time.sleep(1)
        response = ''
        while self.serial.inWaiting() > 0:
            response += self.serial.read().decode('utf-8')
        print('response:' + response)
        return response

    def ExitCmdMode(self):
        print('exiting command mode...')
        return self.SendAtCmd('CN')
    
    def GetRemAtCmdRespStatus(self, statusHex):
        statusStr = ''
        if statusHex == 0x00:
            statusStr = 'OK'
        elif statusHex == 0x01:
            statusStr = 'ERROR'
        elif statusHex == 0x02:
            statusStr = 'Invalid Command'
        elif statusHex == 0x03:
            statusStr = 'Invalid Parameter'
        elif statusHex == 0x04:
            statusStr = 'Transmittion Failure'
        elif statusHex == 0x0B:
            statusStr = 'No Secure Session'
        elif statusHex == 0x0C:
            statusStr = 'Ecryption Error'
        elif statusHex == 0x0D:
            statusStr = 'Command was sent insecurely'
        else:
            statusStr = 'Unknown'
        return statusStr
    
    def GetApiFrameRemAtCmdReq(self, frameId = 0, addr64 = bytearray([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]), addr16 = bytearray([0xFF, 0xFE]), remCmdOpts = REM_AT_CMD_OPT_DISABLE_ACK, atCmd = bytearray(), paramVal = bytearray()):
        apiFrame = bytearray()
        apiFrame.append(API_FRAME_TYPE_REM_AT_CMD_REQ)
        apiFrame.append(frameId)
        apiFrame.extend(addr64)
        apiFrame.extend(addr16)
        apiFrame.append(remCmdOpts)
        apiFrame.extend(atCmd)
        if len(paramVal) > 0:
            apiFrame.extend(paramVal)
        frameLen = (len(apiFrame)).to_bytes(2, 'big')
        frameCs = self.GetApiFrameCs(apiFrame)
        apiFrame.insert(0, frameLen[1])
        apiFrame.insert(0, frameLen[0])
        apiFrame.insert(0, START_DELIM)
        apiFrame.append(frameCs)
        return apiFrame
        
    def GetApiFrameTxReq(self, frameId = 0, addr64 = bytearray([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]), addr16 = bytearray([0xFF, 0xFE]), bcastRad = 0, txOpts = TX_REQ_OPT_DISABLE_ACK, payloadData = bytearray()):
        apiFrame = bytearray()
        apiFrame.append(API_FRAME_TYPE_TX_REQ)
        apiFrame.append(frameId)
        apiFrame.extend(addr64)
        apiFrame.extend(addr16)
        apiFrame.append(bcastRad)
        apiFrame.append(txOpts)
        apiFrame.extend(payloadData)
        frameLen = (len(apiFrame)).to_bytes(2, 'big')
        frameCs = self.GetApiFrameCs(apiFrame)
        apiFrame.insert(0, frameLen[1])
        apiFrame.insert(0, frameLen[0])
        apiFrame.insert(0, START_DELIM)
        apiFrame.append(frameCs)
        return apiFrame
    
    def GetApiFrameCs(self, frameData):
        return 0xFF - (sum(frameData) & 0xFF)
    
    def WriteSerRxBuff(self, apiFrames):
        for apiFrame in apiFrames:
            self.serial.write(self.EscApiFrame(apiFrame))