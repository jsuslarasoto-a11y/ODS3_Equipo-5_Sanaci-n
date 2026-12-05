# APP PACIENTE

App hecha con [Flet](https://flet.dev) para una persona mayor: muestra quién es,
su día, su familia, sus pastillas y un botón de ayuda con contactos de emergencia.
Todos los datos se pueden editar y se guardan en un archivo JSON.

## Estructura

```
app_paciente/
├── main.py                  # Punto de entrada (arranca la app)
├── requirements.txt         # Dependencias
├── README.md
├── .gitignore
└── app/
    ├── config.py            # Constantes: archivo de datos, datos iniciales, días y meses
    ├── storage.py           # cargar_datos() y guardar_datos()
    ├── components.py        # Botones y cuadros reutilizables
    ├── navegacion.py        # Clase Navegador: cambia de pantalla y comparte los datos
    └── screens/
        ├── __init__.py      # Diccionario PANTALLAS (nombre -> función)
        ├── inicio.py        # Menú principal
        ├── quien_soy.py     # ¿Quién soy?
        ├── mi_dia.py        # Mi día
        ├── familia.py       # Mi familia
        ├── pastillas.py     # Mis pastillas
        ├── ayuda.py         # Necesito ayuda
        └── editores.py      # Editor de perfil y editor genérico de listas
```

## Cómo correrla

```bash
pip install -r requirements.txt
flet run main.py
```

## Cómo agregar una pantalla nueva

1. Crea `app/screens/mi_pantalla.py` con una función `pantalla(nav)`.
2. Impórtala y agrégala al diccionario `PANTALLAS` en `app/screens/__init__.py`.
3. Navega a ella con `nav.ir("mi_pantalla")` o con `nav.ir_a("mi_pantalla")` en un botón.
