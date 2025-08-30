from data import models as data_models
from utils.controllers import UtilsCtrl

class ClientCtrl:

    # get clients list for an enterprise id an any posiible filter
    @classmethod
    def getClients(cls, enterprise_id, get_data):
        
        clients = data_models.ThirdParties.objects.filter(enterprise_id = enterprise_id, type__icontains = 'Client').order_by('-id')

        # >>>>>>>> FILTERS

        added_filters = ''

        filters = {
            'business_name': '',
            'email': '',
            'order_by': '-id',
            'per_page': 10,
        }

        order_list = [
            'id',
            'number_doc',
            'address',
            'city',
            'business_name',
            'email',
            'list_price',
            '-id',
            '-number_doc',
            '-address',
            '-city',
            '-business_name',
            '-email',
            '-list_price',
        ]

        order_by = '-id'

        if 'business_name' in get_data:
            business_name = get_data['business_name'] 
            clients = clients.filter(business_name__icontains = business_name)
            added_filters += '&business_name='+business_name
            filters['business_name'] = business_name

        if 'email' in get_data:
            email = get_data['email'] 
            clients = clients.filter(email__icontains = email)
            added_filters += '&email='+email
            filters['email'] = email 

        if 'order_by' in get_data and get_data['order_by'] in order_list:
            order_by = get_data['order_by']
            clients = clients.order_by(order_by)
            added_filters += '&order_by='+order_by
            filters['order_by'] = order_by

        # END FILTERS <<<<<<<<<
        
        # >>>>>>>>> PAGINATION 

        total_clients = clients.count()
        page = 1
        per_page = 0
        total_pages = 0

        if 'page' in get_data:
            page = int(get_data['page'])
        
        if 'per_page' in get_data:

            per_page = int(get_data['per_page'])
            added_filters += '&per_page='+str(per_page)
            filters['per_page'] = per_page
        
            max_rank = page * per_page
            min_rank = max_rank - per_page

            count_rows = clients.count()
            total_pages = int(count_rows / per_page)

            if total_pages < count_rows / per_page:
                total_pages += 1

            clients = clients[min_rank:max_rank]
        
        # END PAGINATION <<<<<<<<<<

        clients_data= []

        for client in clients:

            clients_data.append({
                'id': client.id,
                'name': UtilsCtrl.getThirdName(client),
                'number_doc': client.number_doc,
                'address': client.address,
                'city': client.city.name if client.city else '',
                'business_name': UtilsCtrl.getThirdName(client),
                'email': client.email,
                'phone': client.phone_1,
                'list_price': client.list_price.id if client.list_price else '',
                'status': 'Activo' if client.is_available == True else 'Inactivo' ,
            })

        data = {
            'clients': clients_data, 
            'count': total_clients,
            'current_page': page, 
            'total_pages': total_pages, 
            'added_filters': added_filters, 
            'filters':filters,
            'order_list': order_list 
        }

        return data 
