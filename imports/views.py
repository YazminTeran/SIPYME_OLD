from django.shortcuts import render,redirect
from django.http import JsonResponse
import json

from imports.controllers import ImportsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'importsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        return render(request, 'import/index.html',{'import_ctrl': 'active'})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        postData = request.POST
        files = request.FILES

        if postData['step'] == '1':

            if 'import[file]' in files:
                bookData = ImportsCtrl.readXls(files['import[file]'], postData['import[type_data]'])

                if len(bookData['titles']) == len(bookData['model']):
                    return JsonResponse({'status': 'success','data': bookData, 'message': 'Documento Cargado'})

                return JsonResponse({'status': 'error', 'message': 'El número de columnas en el archivo no corresponde al del modelo.'})

            return JsonResponse({'status':'error', 'message':'debes seleccionar un archivo valido'})

        if postData['step'] == '2':

            return  JsonResponse({'status': 'success', 'message': 'Lista ordenada correctamente', 'data': ImportsCtrl.dataProcessing(postData,enterpriseId)})

        if postData['step'] == '3':

            return  JsonResponse({'status': 'success', 'message': 'Carga completada', 'data': ImportsCtrl.dataInsert(postData,enterpriseId)})

        return JsonResponse({'status':'error', 'message':'Error en servidor intenete nuevamente'})

def downloadFormats(request):

    if request.method == 'GET':
        documentType = request.GET['document_type']
        res = ImportsCtrl.exportExcel(int(documentType), request.session['enterpriseId'])

        return res

