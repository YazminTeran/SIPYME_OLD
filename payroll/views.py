import payroll
from django.shortcuts import render, redirect
from data import models, serializers
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse, JsonResponse
from datetime import date,datetime
from sipymes.settings import  TYPE_DOCUMENT, RETENTION_AGENT
import json
from sipymes.settings import STATUS
from django.db.models import Sum
from django.utils import timezone
from services.controllers import ServicesCtrl

from utils.controllers import UtilsCtrl

# Create your views here.
def indexPayroll(request):
    
    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        payrolls= models.payroll.objects.filter(enterprise_id = enterprise_id)
    
        return render(request,'payroll/index.html',{'payroll_ctrl': 'active','payroll_payroll_ctrl': 'active','payroll': payrolls})
        
