import json
import random
import os
import csv
from faker import Faker

# Configurar Faker para generar datos en español
fake = Faker('es')

# Lista de tipos de viajero
tipos_viajero = ['Pareja', 'Familia', 'Grupo', 'Individual']

# Lista de países
paises = ['Perú', 'Estados Unidos', 'España', 'Francia', 'Argentina', 
          'Colombia', 'México', 'Chile', 'Brasil', 'Reino Unido']

# Lista de destinos
destinos = ['Perú', 'Chile', 'Argentina', 'Brasil', 'Colombia', 
            'Ecuador', 'Bolivia', 'México', 'Cuba', 'Costa Rica']

# Lista de métodos de pago
metodos_pago = ['Tarjeta de Crédito', 'Tarjeta de Débito', 'Transferencia Bancaria', 
                'PayPal', 'Efectivo', 'Cheque', 'Cryptomoneda']

# Lista de estados de pago
estados_pago = ['Pendiente', 'Completado', 'Cancelado', 'Reembolsado', 'En Proceso']

# Lista de monedas
monedas = ['USD', 'EUR', 'PEN', 'ARS', 'BRL', 'CLP', 'COP', 'MXN']

# Lista de canales de origen
canales_origen = ['Website', 'App Móvil', 'Call Center', 'Agencia Física', 
                  'WhatsApp', 'Email', 'Redes Sociales', 'Partner']

# Lista de proveedores
proveedores = ['PROV-001', 'PROV-002', 'PROV-003', 'PROV-004', 'PROV-005', 
               'PROV-006', 'PROV-007', 'PROV-008', 'PROV-009', 'PROV-010']

def generar_cliente(index):
    nombre = fake.first_name()
    apellido = fake.last_name()
    pais = random.choice(paises)
    
    # Generar lista de destinos visitados
    num_destinos = random.randint(1, 4)
    destinos_visitados = ', '.join(random.sample(destinos, num_destinos))
    
    return {
        "cliente_id": f"KT-{index:04d}",
        "nombre": nombre,
        "apellido": apellido,
        "tipo_documento": random.choice(["Pasaporte", "DNI"]),
        "numero_documento": fake.unique.bothify(text='########'),
        "email": f"{nombre.lower()}.{apellido.lower().replace(' ', '')}@{random.choice(['gmail.com', 'hotmail.com', 'outlook.com', 'empresa.com'])}",
        "telefono": fake.phone_number(),
        "pais_residencia": pais,
        "tipo_viajero": random.choice(tipos_viajero),
        "valor_total_compras": round(random.uniform(5000, 50000), 2),
        "numero_viajes": random.randint(1, 7),
        "destinos_visitados": destinos_visitados,
        "fecha_ultima_compra": fake.date_between(start_date='-1y', end_date='today').strftime("%Y-%m-%d")
    }

def generar_pago_facturacion(index, cliente):
    """
    Genera un pago de facturación asociado a un cliente.
    
    Args:
        index: Número de índice para el pago_id
        cliente: Diccionario con datos del cliente
    """
    fecha_emision = fake.date_between(start_date='-2y', end_date='today')
    
    # La fecha de pago debe ser igual o posterior a la fecha de emisión
    # Si el estado es 'Completado' o 'Reembolsado', debe tener fecha de pago
    estado = random.choice(estados_pago)
    if estado in ['Completado', 'Reembolsado']:
        fecha_pago = fake.date_between(start_date=fecha_emision, end_date='today')
        fecha_pago_str = fecha_pago.strftime("%Y-%m-%d")
    elif estado == 'Pendiente':
        # 50% de probabilidad de tener fecha de pago incluso si está pendiente
        fecha_pago_str = fake.date_between(start_date=fecha_emision, end_date='today').strftime("%Y-%m-%d") if random.random() < 0.5 else None
    else:
        fecha_pago_str = None
    
    return {
        "pago_id": f"PAG-{index:04d}",
        "cliente_id": cliente["cliente_id"],
        "nombre_cliente": f"{cliente['nombre']} {cliente['apellido']}",
        "reserva_id": f"RES-{random.randint(1000, 9999)}-{random.randint(100, 999)}",
        "proveedor_id": random.choice(proveedores),
        "monto_total": round(random.uniform(500, 15000), 2),
        "moneda": random.choice(monedas),
        "fecha_emision": fecha_emision.strftime("%Y-%m-%d"),
        "fecha_pago": fecha_pago_str or "",
        "metodo_pago": random.choice(metodos_pago),
        "estado_pago": estado,
        "canal_origen": random.choice(canales_origen)
    }

# Crear carpeta clientes si no existe
carpeta_clientes = 'clientes'
if not os.path.exists(carpeta_clientes):
    os.makedirs(carpeta_clientes)

# Generar 100 clientes
clientes = []
for i in range(100):
    cliente = generar_cliente(i+1)
    clientes.append(cliente)
    
    # Nombre del archivo basado en el cliente_id
    nombre_archivo = f"{cliente['cliente_id']}.json"
    ruta_archivo = os.path.join(carpeta_clientes, nombre_archivo)
    
    # Guardar cada cliente en su propio archivo JSON
    # Formato JSONL (una línea) compatible con AWS Athena
    with open(ruta_archivo, 'w', encoding='utf-8') as f:
        json.dump(cliente, f, ensure_ascii=False, separators=(',', ':'))

# Guardar todos los clientes en un archivo CSV
if clientes:
    # Definir las columnas del CSV
    columnas = list(clientes[0].keys())
    
    with open('clientes.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columnas)
        writer.writeheader()
        writer.writerows(clientes)

print(f"100 archivos de clientes generados exitosamente en la carpeta '{carpeta_clientes}'.")
print("Archivo 'clientes.csv' generado exitosamente con 100 registros.")

# Crear carpeta pagos_facturacion si no existe
carpeta_pagos = 'pagos_facturacion'
if not os.path.exists(carpeta_pagos):
    os.makedirs(carpeta_pagos)

# Generar 250 pagos de facturación
# Los pagos se asignan aleatoriamente a los clientes generados
pagos = []
for i in range(250):
    # Seleccionar un cliente aleatorio de los generados
    cliente_seleccionado = random.choice(clientes)
    pago = generar_pago_facturacion(i+1, cliente_seleccionado)
    pagos.append(pago)
    
    # Nombre del archivo basado en el pago_id
    nombre_archivo = f"{pago['pago_id']}.json"
    ruta_archivo = os.path.join(carpeta_pagos, nombre_archivo)
    
    # Guardar cada pago en su propio archivo JSON
    # Formato JSONL (una línea) compatible con AWS Athena
    with open(ruta_archivo, 'w', encoding='utf-8') as f:
        json.dump(pago, f, ensure_ascii=False, separators=(',', ':'))

print(f"250 archivos de pagos de facturación generados exitosamente en la carpeta '{carpeta_pagos}'.")