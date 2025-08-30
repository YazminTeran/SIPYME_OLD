

class Strings:

    typeDocumentIds = {
        "Factura de Venta Nacional": 1,
        "Factura de Exportación": 2,
        "Factura de Contingencia": 3,
        "Nota Crédito": 4,
        "Nota Débito": 5,
        "ZIP": 6,
        "AttachedDocument": 7,
        "ApplicationResponse": 8,
        "Nomina Individual": 9,
        "Nomina Individual de Ajuste": 10,
        "Documento Soporte Electrónico": 11,
        "Factura electrónica de Venta - tipo 04": 12,
        "Nota de Ajuste al Documento Soporte Electrónico": 13,
    }

    typeDocumentIdentificationIds = {
        1:3, #Cedula de Ciudadania
        2:3, #Certificado
        3:5, #Cedula de Extranjeria
        4:6, #Nit
        5:3, #Numero Estado
        6:1, #Registro
        7:2, #Tarjeta de Identidad
    }

    typeRetentionAgent = {
        1:14,#'Agente Retenedor Renta'
        2:9,#'Autoretenedor renta'
        3:117,#'Autoretenedor ICA'
        4:7,#'Gran Contribuyente'
        5:117,#'Ninguno'
    }

    paymentFormsIds = {
        "Contado": 1 ,
        "Crédito 15 días": 2,
        "Crédito 30 días": 2,
        "Crédito 60 días": 2,
    }

    paymentMethodsIds = {
        1: 10, #'Efectivo'
        2: 47, #'Transferencia'
        3: 20, #'Cheque'
    }

    creditNoteDiscrepancies = {
        1: 2, #"Anulación de factura"
        2: 3, #"Descuentos especiales"
        3: 1, #"Devoluciones"
    }

    billEvents = {
        1: 'Acuse de recibo de Factura Electrónica de Venta',
        2: 'Reclamo de la Factura Electónica de Venta',
        3: 'Recibo del bien y/o prestación del servicio',
        4: 'Aceptación Expresa',
        5: 'Aceptación Tácita',
        6: 'Documento validado por la DIAN',
        7: 'Documento rechazado por la DIAN'
    }

    billEventsSipyme = {
        1: 'issued_confirm_receipt',
        2: 'issued_claim',
        3: 'issued_receipt_products',
        4: 'issued_express_acceptance',
        5: 'issued_tacit_acceptance',
        6: 'issued_dian_validated',
        7: 'issued_dian_rejected'
    }

    errDianList =  {
        'LGC13': 'Error LGC13, la factura no cuenta con el evento acuse de recibo para realizar esta acción.',
        'LGC12': 'Error LGC12, la factura no cuenta con el evento recepción de bienes para realizar esta acción.',
        'LGC09': 'Error LGC09, la factura no cuenta con el evento acuse de recibo para realizar esta acción.',
        'LGC14': 'Error LGC14, No se ha cumplido el tiempo pertinente para realizar este proceso de aceptación.',
    }

    statusEventsDian = {
        'Evento_030': 'issued_confirm_receipt',
        'Evento_031': 'issued_claim',
        'Evento_032': 'issued_receipt_products',
        'Evento_033': 'issued_express_acceptance',
        'Evento_034': 'issued_tacit_acceptance',
    }

    rejectionTypes = {
        1: 'Documento con inconsistencias',
        2: 'Mercancía no entregada totalmente',
        3: 'Mercancía no entregada parcialmente',
        4: 'Servicio no prestado',
    }
