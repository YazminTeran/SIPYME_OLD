import requests
import json

class ServicesApidian:

    urlBase = 'https://45.79.28.120:4030/api/ubl2.1/'
    #urlBase = 'http://45.79.28.120:4020/api/ubl2.1/'
    tokenBase = 'd393280ca5596d824ff4ced2ed9ff8c99a6dd9ec2cd4843e8788745006178406'

    @classmethod
    def configCompany(cls, sendData):
        endPoint = 'config/1136881880'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Content-Type": "application/json"})

        return(res.json()) 

    @classmethod
    def configSoftware(cls, sendData, token = tokenBase):
        endPoint = 'config/software'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

        return(res.json())

    @classmethod
    def configCertificate(cls, sendData, token = tokenBase):
        endPoint = 'config/certificate'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

        return(res.json())

    @classmethod
    def configResolution(cls, sendData, token = tokenBase):
        endPoint = 'config/resolution'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

        return(res.json())

    @classmethod
    def getConsecutive(cls, sendData, token = tokenBase):
        endPoint = 'next-consecutive'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

        return(res.json())

    @classmethod
    def sendBillSale(cls, sendData, token = tokenBase):
        endPoint = 'invoice'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        print(sendData)

        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        jsonData = res.json()
        print(f'Response status: {res.status_code}')
        if 'ResponseDian' in jsonData:
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['IsValid'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['ErrorMessage'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'])
            print(jsonData['attacheddocument'])
            print(jsonData['urlinvoiceattached'])

            return {
                'status': 'success',
                'uuid': jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'],
                'attacheddocument': jsonData['attacheddocument'],
                'urlinvoiceattached': jsonData['urlinvoiceattached']
            }
        else:
            print(jsonData)
            return {
                'status': 'error',
            }
    
    @classmethod
    def sendCreditNote(cls, sendData, token = tokenBase):
        endPoint = 'credit-note'
        URL = f'{ServicesApidian.urlBase}{endPoint}'

        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        print(f'Response status: {res.status_code}')
        jsonData = res.json()
        if 'ResponseDian' in jsonData:
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['IsValid'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['ErrorMessage'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'])
            print(jsonData['attacheddocument'])
            print(jsonData['urlinvoiceattached'])

            return {
                'uuid': jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'],
                'attacheddocument': jsonData['attacheddocument'],
                'urlinvoiceattached': jsonData['urlinvoiceattached']
            }
        else:
            print(jsonData)
            return False

    @classmethod
    def sendDebitNote(cls, sendData, token = tokenBase):
        endPoint = 'debit-note'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        print(sendData)

        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        jsonData = res.json()
        print(f'Response status: {res.status_code}')
        if 'ResponseDian' in jsonData:
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['IsValid'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['ErrorMessage'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'])
            print(jsonData['attacheddocument'])
            print(jsonData['urlinvoiceattached'])

            return {
                'uuid': jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'],
                'attacheddocument': jsonData['attacheddocument'],
                'urlinvoiceattached': jsonData['urlinvoiceattached']
            }
        else:
            print(jsonData)
            return False

    @classmethod
    def sendEvent(cls, sendData, token = tokenBase):
        endPoint = 'send-event'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        print(sendData)

        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        jsonData = res.json()
        print(f'Response status: {res.status_code}')

        if 'ResponseDian' in jsonData:
            if jsonData['ResponseDian']['Envelope']['Body']['SendEventUpdateStatusResponse']['SendEventUpdateStatusResult']['IsValid'] == 'false':
                errList = jsonData['ResponseDian']['Envelope']['Body']['SendEventUpdateStatusResponse']['SendEventUpdateStatusResult']['ErrorMessage']['string']
                return {
                    'status': 'error',
                    'message': errList,
                } 

            return {
                'status': 'success',
            } 

        else:
            return {
                'status': 'error',
                'message': jsonData['message']
            }

    @classmethod
    def getBillEvents(cls, uuidEi, token = tokenBase):
        endPoint = f'query-events-cufe-dian/{uuidEi}/2'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        res = requests.post(url=URL, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

        return(res.json())

    @classmethod
    def sendInvoiceSuppDocument(cls, sendData, token = tokenBase):
        endPoint = 'support-document'
        URL = f'{ServicesApidian.urlBase}{endPoint}'
        print(sendData)

        res = requests.post(url=URL,data=json.dumps(sendData), headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        jsonData = res.json()
        print(f'Response status: {res.status_code}')
        if 'ResponseDian' in jsonData:
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['IsValid'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['ErrorMessage'])
            print(jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'])
            print(jsonData['attacheddocument'])
            print(jsonData['urlinvoiceattached'])

            return {
                'status': 'success',
                'uuid': jsonData['ResponseDian']['Envelope']['Body']['SendBillSyncResponse']['SendBillSyncResult']['XmlDocumentKey'],
                'attacheddocument': jsonData['attacheddocument'],
                'urlinvoiceattached': jsonData['urlinvoiceattached']
            }
        else:
            print(jsonData)
            return {
                'status': 'error',
            }
