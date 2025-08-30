from data import models

class ServicesCtrl:

    def updateAveragePrice(serviceId, count, costPrice, bill):
        service = models.Services.objects.get(id = serviceId)
        serviceBills = models.ServiceBills.objects.filter(bill_id__gte = bill, service_id = serviceId)

        if serviceBills.count() == 1:
            serviceBill = serviceBills.first()
            onStock = serviceBill.last_stock

            if serviceBill.bill.type == 'BillInvoice':

                if onStock > 0:
                    onStock = serviceBill.last_stock
                    lastAveragePrice = service.average_price
                    historyCost = onStock * lastAveragePrice
                    cost = float(costPrice) * float(count)
                    averagePrice = (historyCost + cost) / (onStock + int(count))
                    service.average_price = averagePrice
                    service.save()

                    serviceBill.average_price = averagePrice
                    serviceBill.save()

                    return True

                service.average_price = float(costPrice)
                service.save()

                serviceBill.average_price = float(costPrice)
                serviceBill.save()
                return True

            else:

                serviceBill.average_price = service.average_price
                serviceBill.save()

                return True
        
        averagePrice = 0
        onStock = 0
        for serviceBill in serviceBills:

            if serviceBill.bill.type == 'BillInvoice':

                if serviceBill.bill_id == int(bill):
                    onStock = serviceBill.last_stock

                    if onStock > 0:
                        lastAveragePrice = serviceBill.last_average_price
                        historyCost = onStock * lastAveragePrice
                        cost = float(costPrice) * float(count)
                        averagePrice = (historyCost + cost) / (onStock + int(count))
                        onStock += int(count)
                    else :
                        averagePrice = serviceBill.cost_price
                        onStock += int(count)

                    serviceBill.average_price = averagePrice
                    serviceBill.save()

                else :
                    if onStock > 0:
                        lastAveragePrice = averagePrice
                        historyCost = onStock * lastAveragePrice
                        cost = serviceBill.cost_price * serviceBill.count
                        averagePrice = (historyCost + cost) / (onStock + serviceBill.count)
                        serviceBill.last_stock = onStock
                        serviceBill.last_average_price = lastAveragePrice
                        serviceBill.average_price = averagePrice
                        serviceBill.save()
                        onStock += serviceBill.count 
                    else:
                        serviceBill.last_stock = onStock
                        serviceBill.last_average_price = averagePrice 
                        serviceBill.average_price = averagePrice
                        serviceBill.save()
                        averagePrice = serviceBill.cost_price
                        onStock += serviceBill.count 

            else :

                serviceBill.average_price = averagePrice
                serviceBill.save()


        service.average_price = averagePrice
        service.save()

        return True


    def reverseAveragePrice(serviceId, bill):
        service = models.Services.objects.get(id = serviceId)
        serviceBills = models.ServiceBills.objects.filter(bill_id__gte = bill, service_id = serviceId).exclude(last_average_price = None)

        # if the service bills is the last , reverse the average price before delete

        if serviceBills.count() == 1:
            serviceBill = serviceBills.first()
            service.average_price = float(serviceBill.last_average_price)
            service.save()
            return True

        # if the service bill isn't the last recalculate that bill and all next

        averagePrice = 0
        onStock = 0

        for serviceBill in serviceBills:
            if serviceBill.bill_id == int(bill):
                onStock = serviceBill.last_stock
                averagePrice = serviceBill.last_average_price

            else :
                if onStock > 0:
                    lastAveragePrice = averagePrice
                    historyCost = onStock * lastAveragePrice
                    cost = serviceBill.cost_price * serviceBill.count
                    averagePrice = (historyCost + cost) / (onStock + serviceBill.count)
                    serviceBill.last_stock = onStock
                    serviceBill.last_average_price = lastAveragePrice
                    serviceBill.average_price = averagePrice
                    serviceBill.save()
                    onStock += serviceBill.count 
                else:
                    serviceBill.last_stock = onStock
                    serviceBill.last_average_price = averagePrice 
                    serviceBill.average_price = averagePrice
                    serviceBill.save()
                    averagePrice = serviceBill.cost_price
                    onStock += serviceBill.count 

        service.average_price = averagePrice
        service.save()

        return True


        
