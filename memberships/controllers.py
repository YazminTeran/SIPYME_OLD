from data import models

class MembershipsCtrl:

    def updateMembershipPermissions(membership):
        modulesList = membership.modules.all()
        print(modulesList)
