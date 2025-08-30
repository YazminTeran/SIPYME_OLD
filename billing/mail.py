import imaplib
import email
import zipfile
import xml.etree.ElementTree as ET
import io
import base64
from sipymes.settings import IMAP_SERVER, IMAP_PORT, EMAIL_USER, EMAIL_PASS, TIME_ZONE
from data import models , serializers
from utils.controllers import UtilsCtrl
from django.db import connection

class MailCtrl:

    def getMailData():

        # Conexión y autenticación
        imap = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        imap.login(EMAIL_USER, EMAIL_PASS)

        # Selección de la carpeta de entrada (inbox)
        imap.select('INBOX')

        # Búsqueda de mensajes no leídos
        status, messages = imap.search(None, 'UNSEEN')
        #status, messages = imap.search(None, 'UNSEEN FROM "hola@sipyme.co"') # Para traer unicamente los correos no leidos para un correo remitente esspecifico

        mailData = []

        # Procesamiento de los mensajes no leídos
        for msg_num in messages[0].split():
            status, msg_data = imap.fetch(msg_num, '(RFC822)')

            for response_part in msg_data:

                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])

                    # Convertir response_part[1] en un objeto BytesIO
                    msg_bytesio = io.BytesIO(response_part[1])

                    # Crear un objeto Message a partir de los bytes
                    msg = email.message_from_bytes(response_part[1])

                    # Buscar el archivo ZIP dentro del mensaje
                    zip_filename = None
                    for part in msg.walk():
                        if part.get_content_type() == 'application/zip' or part.get_content_type() == 'application/octet-stream':
                            zip_filename = part.get_filename()
                            break

                    # Si se encontró el archivo ZIP, extraer el archivo XML que contiene
                    if zip_filename:
                        # Convertir el contenido del correo electrónico en un objeto BytesIO
                        zip_bytesio = io.BytesIO(part.get_payload(decode=True))

                        # Descomprimir el archivo ZIP
                        with zipfile.ZipFile(zip_bytesio, 'r') as zip_file:
                            # Buscar el archivo XML dentro del ZIP
                            xml_filename = None
                            for name in zip_file.namelist():
                                if name.endswith('.xml'):
                                    xml_filename = name
                                    break
                                                                                                            
                            # Leer el contenido del archivo XML si se encontró
                            if xml_filename:

                                try:

                                    xml_bytes = zip_file.read(xml_filename)

                                    # Parsear el contenido del archivo XML
                                    root = ET.fromstring(xml_bytes)

                                    # codificar el archivo en base 64
                                    xml_b64 = base64.b64encode(xml_bytes)

                                    data = {
                                        'company': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}RegistrationName')[0].text,
                                        'companyId': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CompanyID')[0].text,
                                        'client': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}RegistrationName')[1].text,
                                        'clientId': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}CompanyID')[1].text,
                                        'code': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ID')[3].text,
                                        'uuid': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}UUID')[0].text,
                                        'date': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ValidationDate')[0].text,
                                        'time': root.findall('.//{urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2}ValidationTime')[0].text,
                                        'filename': xml_filename,
                                        'fileEncode': xml_b64.decode('utf-8') if xml_b64 != '' else ''
                                    }

                                    mailData.append(data)

                                except Exception as e:
                                    pass

                            else:
                                print("No se encontró un archivo XML en el archivo ZIP adjunto.")
                    else:
                        print("No se encontró un archivo ZIP adjunto en el correo electrónico.")

        # Cierre de la conexión
        imap.close()
        imap.logout()

        now = UtilsCtrl.getTimeData()

        for item in mailData:

            print(f'»» DATETIME »» {item["date"]} {item["time"]}')
            print(f'»» DATETIME UTILSCTRL »» {UtilsCtrl.getTimeData()}')
            print(f"»» ITEM CODE »» {item['code']}")

            # valida si el documento ya esta registrado
            receivedInvoices = models.ReceivedInvoices.objects.filter(company_id = item['companyId'], client_id = item['clientId'], code = item['code'], uuid = item['uuid'])

            enterprise = models.Enterprises.objects.filter(number_doc = item['clientId']).first()

            if len(receivedInvoices) == 0: 
                models.ReceivedInvoices.objects.create(
                    company = item['company'],
                    company_id = item['companyId'],
                    client = item['client'],
                    client_id = item['clientId'],
                    code = item['code'],
                    uuid = item['uuid'],
                    date = item['date'] + ' ' + item['time'],
                    file_name = item['filename'],
                    file_encode = item['fileEncode'],
                    status_ei = 'issued',
                    document_type = 'bill', 
                    enterprise_id = enterprise.id if enterprise != None else None,
                    created_at = now,
                    updated_at = now,
                )

            else:
                print('El documento ya se encuentra registrado')

        return mailData
