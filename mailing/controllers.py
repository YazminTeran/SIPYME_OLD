import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from sipymes.settings import SMTP2_API_URL, SMTP2_API_KEY, SMTP2_API_SENDER_NOTIFICATIONS 
import requests

class MailingCtrl:

    #def sendMail(subject, body, recipients, attachment_path=None):
    #    print('»»»»»» SENDING MAIL »»»»»»')
    #    sender = EMAIL_USER 
    #    password = EMAIL_PASS 
    #    message = MIMEMultipart()
    #    message['Subject'] = subject
    #    message['From'] = sender
    #    message['To'] = ', '.join(recipients)
    #    message.attach(MIMEText(body,'html'))
    #    if attachment_path:
    #        with open(attachment_path, 'rb') as file:
    #            attach = MIMEApplication(file.read(), _subtype='pdf')
    #            attach.add_header('Content-Disposition', 'attachment', filename=file.name)
    #            message.attach(attach)
    #    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    #    server.starttls()
    #    server.login(sender, password)
    #    server.sendmail(sender, recipients, message.as_string())
    #    server.quit()
    
    @classmethod
    def sendMail(cls, subject, body, recipients, text_body, attachment_path=None):
        msg_api_url = SMTP2_API_URL
        msg_api_key = SMTP2_API_KEY
        msg_api_sender = SMTP2_API_SENDER_NOTIFICATIONS

        response = requests.post(
		    msg_api_url, 
		    json={
                "api_key": msg_api_key,
                "to": recipients,
                "sender": msg_api_sender,
                "subject": subject,
                "text_body": text_body,
                "html_body": body,
                "custom_headers": [],
                "attachments": []
            },
        )

        print(response.text)
        
        if response.status_code == 200:
            return True

        return False

        

    @classmethod
    def sendValidationCode(cls, to, code):
        body = '''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Código de Validación - Sipyme</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background-color: #f5f5f5;
                }
                
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #ffffff;
                }
                
                h1 {
                    color: #333333;
                }
                
                p {
                    color: #555555;
                }
                
                .code {
                    margin-top: 20px;
                    padding: 15px;
                    background-color: #eeeeee;
                    font-size: 24px;
                    font-weight: bold;
                    text-align: center;
                }
                
                .footer {
                    margin-top: 30px;
                    font-size: 14px;
                    color: #999999;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Código de Validación - Sipyme</h1>
                <p>Estimado/a,</p>
                <p>Hemos recibido una solicitud para validar su cuenta en la aplicación contable Sipyme. A continuación, encontrará su código de validación:</p>
                <div class="code"> ''' + str(code) + '''
                </div>
                <p>Ingrese este código en la aplicación para completar el proceso de registro.</p>
                <p>Si usted no realizó esta solicitud, por favor omita la información enviada.</p>
                <p>Atentamente,</p>
                <p>El equipo de Sipyme</p>
                <div class="footer">
                    <p>Este correo ha sido generado automáticamente. Por favor, no responda a este mensaje.</p>
                </div>
            </div>
        </body>
        </html>
        '''
        recipients = [to]
        subject = 'Código de verificación'
        
        cls.sendMail(subject, body, recipients, "Hemos recibido una solicitud para validar su cuenta...")
