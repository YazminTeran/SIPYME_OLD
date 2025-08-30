import json
import secrets
import string

from mailing.controllers import MailingCtrl

class ApiCtrl():

    """
    def: postDataRequiredParams

    Checks if the required keys are present in the post_data dictionary
    and if they have non-empty values.

    Args:
        self: The instance of the class.
        post_data (dict): A dictionary containing the data to be validated.
        required_post_keys (list): A list of keys that are required in post_data.

    Returns:
        dict: A dictionary containing the keys from required_post_keys that are missing
              in post_data or have empty values.
    """

    @classmethod
    def postDataRequiredParams(cls, post_data, required_post_keys):
        not_keys = {}

        for key in required_post_keys:
            if key not in post_data or post_data[key] == '':
                not_keys.update({
                    key: required_post_keys[key]
                })

        return not_keys

    """
    def: getJsonPostData

    Retrieves JSON data from the request object and returns it as a dictionary.

    Args:
        self: The instance of the class.
        request: The request object containing the JSON data.

    Returns:
        dict: A dictionary containing the JSON data from the request. If an error occurs
              during decoding or parsing, an empty dictionary is returned.
    """

    @classmethod
    def getJsonPostData(cls, request):
        post_data = {}

        try:
            json_data = request.body.decode('utf-8')
            post_data = json.loads(json_data)
        except Exception as e:
            pass

        return post_data

    @classmethod
    def generateKey(cls, length):
        alphabet = string.ascii_letters + string.digits
        key = ''.join(secrets.choice(alphabet) for _ in range(length))
        return key

    @classmethod
    def sendResetPassword(cls, to, code):
        url = f'http://localhost:3000/?code={code}'
        body = f'Accede al siguiente enlace para el restablecimiento de tu cuenta : {url}'
        recipients = [to]
        subject = 'Restablecimiento de contraseña'
        
        MailingCtrl.sendMail(subject, body, recipients, 'Ha solicitado el restablecimiento de contraseña para el usuario')
