from django.http import JsonResponse
from mailing.testing import MailingTest

def index(request):

    if request.method == 'GET':
        return JsonResponse({'status': 'success'})

def test(request):

    if request.method == 'GET':
        MailingTest.test_send_email()

        return JsonResponse({ 'status': 'success', 'message': 'Test realizado con exito' })


