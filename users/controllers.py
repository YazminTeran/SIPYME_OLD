from data import models, serializers

class UsersCtrl:

    def getPermissions(user_id, moduleCode, permissionsList):
        user = models.User.objects.get(id = user_id)
        permission = models.RolPermissions.objects.filter(rol_id = user.rol.id, module__code = moduleCode).first()
        permissionSerializer = serializers.RolPermissionsSerializer(permission)
        permissionData = permissionSerializer.data

        for permissionKey in permissionsList:
            if not permissionData[permissionKey]:
                return False

        return True 
