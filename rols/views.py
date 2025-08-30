from data import models, serializers
from django.shortcuts import render,redirect
from django.http import HttpResponse, JsonResponse
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'rolsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexRols(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        rols = models.Rols.objects.filter(enterprise_id = enterprise_id)

        return render(request, 'rols/index.html', {'rols_ctrl': 'active', 'rols': rols})

def editRol(request, rol_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('rolsModule')

        rol = models.Rols.objects.get(id = rol_id)

        return render(request,'rols/new.html', {'rol': rol})

    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('rolsModule')

        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        rol = models.Rols.objects.get(id = rol_id)
        rol.name = post_data["rol[name]"]
        rol.updated = now
        rol.save()

        return redirect('/rols')

def newRol(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('rolsModule')

        return render(request, 'rols/new.html')

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('rolsModule')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        rol = {
            'name': post_data["rol[name]"],
            'updated_at': now,
            'created_at': now,
            'enterprise_id': enterprise_id
        }

        rolSerializer = serializers.RolsSerializer(data = rol)

        if rolSerializer.is_valid():
            rolSerializer.save()

            modules = models.Modules.objects.all()
            for module in modules:
                models.RolPermissions.objects.create(
                    module_id = module.id,
                    rol_id = rolSerializer.data['id'],
                    on_access = True,
                    on_create = True,
                    on_edit = True,
                    on_show = True,
                    on_delete = True,
                    created_at = now,
                    updated_at = now,
                )

            return redirect('/rols')

        return JsonResponse({'data': rolSerializer.errors})

def deleteRol(request, rol_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('rolsModule')

        rol = models.Rols.objects.get(id = rol_id)
        rol.delete()

        return redirect('/rols')

def permissionsByRol(request, rol_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('rolsModule')

        rolPermissions =  models.RolPermissions.objects.filter(rol_id = rol_id)

        return render(request,'rols/rols-permissions.html',{'permissions': rolPermissions, 'rol': rol_id})

    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('rolsModule')

        postData = request.POST
        now = UtilsCtrl.getTimeData()

        i = 1
        while 'permission_'+str(i)+'[id]' in postData:
            key = 'permission_'+str(i)
            permission = models.RolPermissions.objects.get(id = postData[key + '[id]'])
            permission.on_access = postData[key + '[on_access]']
            permission.on_create = postData[key + '[on_create]']
            permission.on_edit = postData[key + '[on_edit]']
            permission.on_show = postData[key + '[on_show]']
            permission.on_delete = postData[key + '[on_delete]']
            permission.updated_at = now

            permission.save()

            i += 1

        return  JsonResponse({'status': 'success','redirect_to':'/rols','message': 'Permisos actualizados con exito'})
