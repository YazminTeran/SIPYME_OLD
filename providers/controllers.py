from data import models as data_models
from utils.controllers import UtilsCtrl

class ProviderCtrl:

    # get providers list for an enterprise id an any posiible filter
    @classmethod
    def getProviders(cls, enterprise_id, get_data):
        providers = data_models.ThirdParties.objects.filter(enterprise_id = enterprise_id, type__icontains = 'Provider').order_by('-id')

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
            providers = providers.filter(business_name__icontains = business_name)
            added_filters += '&business_name='+business_name
            filters['business_name'] = business_name

        if 'email' in get_data:
            email = get_data['email'] 
            providers = providers.filter(email__icontains = email)
            added_filters += '&email='+email
            filters['email'] = email 

        if 'order_by' in get_data and get_data['order_by'] in order_list:
            order_by = get_data['order_by']
            providers = providers.order_by(order_by)
            added_filters += '&order_by='+order_by
            filters['order_by'] = order_by

        # END FILTERS <<<<<<<<<
        
        # >>>>>>>>> PAGINATION 

        total_providers = providers.count()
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

            count_rows = providers.count()
            total_pages = int(count_rows / per_page)

            if total_pages < count_rows / per_page:
                total_pages += 1

            providers = providers[min_rank:max_rank]
        
        # END PAGINATION <<<<<<<<<<

        providers_data= []

        for provider in providers:

            providers_data.append({
                'id': provider.id,
                'name': UtilsCtrl.getThirdName(provider),
                'number_doc': provider.number_doc,
                'address': provider.address,
                'city': provider.city.name if provider.city else '',
                'business_name': UtilsCtrl.getThirdName(provider),
                'email': provider.email,
                'phone': provider.phone_1,
                'list_price': provider.list_price.id if provider.list_price else '',
                'status': 'Activo' if provider.is_available == True else 'Inactivo' ,
            })

        data = {
            'providers': providers_data, 
            'count': total_providers,
            'current_page': page, 
            'total_pages': total_pages, 
            'added_filters': added_filters, 
            'filters':filters,
            'order_list': order_list 
        }

        return data  
