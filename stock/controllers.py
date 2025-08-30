from django.http import HttpResponse
import stock 
from data import models, serializers
from datetime import datetime
from utils.controllers import UtilsCtrl

class StockCtrl:

    def enterStock(serviceId, count, billId, warehouseId):

        now = UtilsCtrl.getTimeData()
        
        stock = models.Stocks.objects.filter(service_id = serviceId, warehouse_id = warehouseId).first()
        service = models.Services.objects.get(id = serviceId)

        if stock == None:
            stock = models.Stocks.objects.create(
                service_id = service.id,
                count = 0,
                warehouse_id = warehouseId,
                enterprise_id = service.enterprise_id,
                created_at = now,
                updated_at = now
            )

        value = stock.count
        stockMovement = {
            'stock': stock.id,
            'enter': count,
            'comes_out': 0,
            'balance': value + count,
            'bill': billId,
            'created_at': now,
            'updated_at':now,
        }

        stockMovementSerializer = serializers.StockMovementsSerializer(data = stockMovement)

        if stockMovementSerializer.is_valid():
            stockMovementSerializer.save()
            value = stock.count
            stock.count = value + count
            stock.updated_at = now
            stock.save()

            value = 0
            lastServiceStockMovement = models.ServiceStockMovements.objects.filter(service_id = serviceId).order_by('-id').first() 

            if lastServiceStockMovement:
                value = lastServiceStockMovement.balance
            
            print(f'{"#":5} Justo es aca')
            models.ServiceStockMovements.objects.create(
                service_id = serviceId,
                enter = count,
                comes_out = 0,
                balance = value + count,
                bill_id = billId,
                created_at = now,
                updated_at = now,
            ) 

        else :
            print(stockMovement.errors)
        
        service.status = 'available'
        service.updated_at = now
        service.save()
        
        return True 
    
    def comesOutStock(serviceId, count, billId, warehouseId):

        now = UtilsCtrl.getTimeData()
        stock = models.Stocks.objects.filter(service_id = serviceId, warehouse_id = warehouseId).first()

        if stock != None:
            value = stock.count
            stockMovement = {
                'stock': stock.id,
                'enter': 0,
                'comes_out': count,
                'balance': value - count,
                'bill': billId,
                'created_at': now,
                'updated_at':now,
            }

            stockMovementSerializer = serializers.StockMovementsSerializer(data = stockMovement)

            if stockMovementSerializer.is_valid():
                stockMovementSerializer.save()
                value = stock.count
                stock.count = value - count
                stock.updated_at = now
                stock.save()

                value = 0
                lastServiceStockMovement = models.ServiceStockMovements.objects.filter(service_id = serviceId).order_by('-id').first() 

                if lastServiceStockMovement:
                    value = lastServiceStockMovement.balance
            
                models.ServiceStockMovements.objects.create(
                    service_id = serviceId,
                    enter = 0,
                    comes_out = count,
                    balance = value - count,
                    bill_id = billId,
                    created_at = now,
                    updated_at = now,
                ) 

                if stock.count <= 0:
                    service = models.Services.objects.get(id = serviceId)
                    service.status = 'nostock'
                    service.updated_at = now
                    service.save()

            else :
                print(stockMovement.errors)

        return True

    def deleteStock(serviceId, billId, warehouseId):

        now = UtilsCtrl.getTimeData()
        
        stock = models.Stocks.objects.filter(service_id = serviceId, warehouse_id = warehouseId).first()

        if stock != None:
            value = stock.count
            stockMovement = models.stockMovements.objects.filter(bill_id = billId ,stock__service_id = serviceId, stock__warehouse_id = warehouseId).order_by('-id').first()
            balance = 0

            if stockMovement.enter > 0:
                value = stock.count
                diff = stockMovement.enter
                stock.count = value - diff 
                balance = stockMovement.balance - diff
            if stockMovement.comes_out > 0:
                value = stock.count
                diff = stockMovement.comes_out
                stock.count = value + diff 
                balance = stockMovement.balance + diff

            stock.updated_at = now
            stock.save()
            stockMovement.delete()

            ###### Delete global stock to serviceId and billId ######
            models.ServiceStockMovements.objects.filter(bill_id = billId ,service_id = serviceId).order_by('-id').first().delete()

            service = models.Services.objects.get(id = serviceId)

            if stock.count > 0:
                service.status = 'available'
            else:
                service.status = 'nostock'

            service.updated_at = now
            service.save()

            StockCtrl.updateBalanceStocks(startBillId = billId,serviceId = serviceId, value = balance, warehouseId = warehouseId)
            StockCtrl.updateBalanceKardex(startBillId = billId,serviceId = serviceId, value = balance)

        return True

    def updateBalanceStocks(startBillId, serviceId, value, warehouseId):

        print(f'######## Balance Stock #########')

        stockMovements = models.stockMovements.objects.filter(bill_id__gte = startBillId, stock__service_id = serviceId, stock__warehouse_id = warehouseId)
        now = UtilsCtrl.getTimeData()

        for movement in stockMovements:
            if movement.bill.id == int(startBillId):
                value = movement.balance
            else :
                if movement.enter != 0:
                    value += movement.enter
                    movement.balance = value
                    movement.updated_at = now
                    movement.save()
                if movement.comes_out != 0:
                    value -= movement.comes_out
                    movement.balance = value
                    movement.updated_at = now
                    movement.save()
        
        return True

    def updateBalanceKardex(startBillId, serviceId, value):

        print(f'######## Balance Kardex #########')

        serviceStockMovements = models.ServiceStockMovements.objects.filter(bill_id__gte = startBillId, service_id = serviceId)
        now = UtilsCtrl.getTimeData()

        for movement in serviceStockMovements:
            if movement.bill.id == int(startBillId):
                value = movement.balance
            else :
                if movement.enter != 0:
                    value += movement.enter
                    movement.balance = value
                    movement.updated_at = now
                    movement.save()
                if movement.comes_out != 0:
                    value -= movement.comes_out
                    movement.balance = value
                    movement.updated_at = now
                    movement.save()
        
        return True
        
    def updateStock(serviceId, count, billId, warehouseId):

        print(f'######## Update Stock #########')

        now = UtilsCtrl.getTimeData()
        
        stock = models.Stocks.objects.filter(service_id = serviceId, warehouse_id = warehouseId).first()

        if stock != None:
            valueStock = stock.count
            stockMovement = models.stockMovements.objects.filter(bill_id = billId, stock__service_id = serviceId).first()

            if stockMovement != None:
                if stockMovement.enter > 0:
                    diff = count - stockMovement.enter
                    stock.count = valueStock + diff 
                    stockMovement.enter = count
                    stockMovement.balance += diff
                if stockMovement.comes_out > 0:
                    diff = count - stockMovement.comes_out
                    stock.count = valueStock - diff 
                    stockMovement.comes_out = count
                    stockMovement.balance -= diff

                stock.updated_at = now
                stock.save()
                stockMovement.updated_at = now
                stockMovement.save()

                service = models.Services.objects.get(id = serviceId)

                if stock.count > 0:
                    service.status = 'available'
                else:
                    service.status = 'nostock'

                service.updated_at = now
                service.save()

            serviceStockMovement = models.ServiceStockMovements.objects.filter(bill_id = billId, service_id = serviceId).first()

            if serviceStockMovement != None:
                if serviceStockMovement.enter > 0:
                    diff = count - serviceStockMovement.enter
                    serviceStockMovement.enter = count
                    serviceStockMovement.balance += diff
                if serviceStockMovement.comes_out > 0:
                    diff = count - serviceStockMovement.comes_out
                    serviceStockMovement.comes_out = count
                    serviceStockMovement.balance -= diff

                serviceStockMovement.updated_at = now
                serviceStockMovement.save()
        
            StockCtrl.updateBalanceStocks(startBillId = billId,serviceId = serviceId, value = 0, warehouseId = warehouseId)
            StockCtrl.updateBalanceKardex(startBillId = billId,serviceId = serviceId, value = 0)

        return True
