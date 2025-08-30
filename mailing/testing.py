import unittest
import os
from mailing.controllers import MailingCtrl
import random

class MailingTest(unittest.TestCase):

    def test_send_email():

        code = random.randint(1000, 9999)

        # envío de correo electrónico
        MailingCtrl.sendValidationCode('ea.gonzalezro@gmail.com', code)
