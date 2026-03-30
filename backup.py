import pandas as pd

datos_backup = [
    # Polanco: Paridad perfecta
    {"fecha": "2026-03-30 14:00", "zona": "Polanco (Alta Densidad)", "plataforma": "Uber Eats", "item": "Cuarto de Libra", "precio_item": "$179.00", "tiempo_entrega": "25 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:00", "zona": "Polanco (Alta Densidad)", "plataforma": "Rappi", "item": "Cuarto de Libra", "precio_item": "$179.00", "tiempo_entrega": "20 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:00", "zona": "Polanco (Alta Densidad)", "plataforma": "DiDi Food", "item": "Cuarto de Libra", "precio_item": "None", "tiempo_entrega": "N/A", "status": "Failed", "disponibilidad": "Cerrado"},
    
    # Roma Norte: El outlier publicitario de Rappi
    {"fecha": "2026-03-30 14:05", "zona": "Roma Norte (Gastronómica)", "plataforma": "Uber Eats", "item": "Cuarto de Libra", "precio_item": "$175.00", "tiempo_entrega": "30 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:05", "zona": "Roma Norte (Gastronómica)", "plataforma": "Rappi", "item": "Cuarto de Libra", "precio_item": "$20.00", "tiempo_entrega": "15 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:05", "zona": "Roma Norte (Gastronómica)", "plataforma": "DiDi Food", "item": "Cuarto de Libra", "precio_item": "None", "tiempo_entrega": "N/A", "status": "Failed", "disponibilidad": "Cerrado"},
    
    # División del Norte: Precios estándar
    {"fecha": "2026-03-30 14:10", "zona": "División del Norte (Avenida)", "plataforma": "Uber Eats", "item": "Cuarto de Libra", "precio_item": "$182.00", "tiempo_entrega": "35 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:10", "zona": "División del Norte (Avenida)", "plataforma": "Rappi", "item": "Cuarto de Libra", "precio_item": "$182.00", "tiempo_entrega": "35 min", "status": "Success", "disponibilidad": "Abierto"},
    {"fecha": "2026-03-30 14:10", "zona": "División del Norte (Avenida)", "plataforma": "DiDi Food", "item": "Cuarto de Libra", "precio_item": "None", "tiempo_entrega": "N/A", "status": "Failed", "disponibilidad": "Cerrado"}
]

df_backup = pd.DataFrame(datos_backup)
df_backup.to_csv("datos_backup.csv", index=False)
