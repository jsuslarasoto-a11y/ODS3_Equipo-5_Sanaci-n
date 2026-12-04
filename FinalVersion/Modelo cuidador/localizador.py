import flet as ft
import flet as ft
import flet_map as ftm
import requests

def vista_teorica():
    title = "Ubicación por IP"
    # Control de texto donde mostraremos el resultado
    texto_ubicacion = ft.Text(
        "Presiona el botón para obtener tu ubicación", size=16,color=ft.Colors.BLACK,
    )

    def obtener_ubicacion(e):
        texto_ubicacion.value = "Consultando..."
        
        try:
            # Se añade /json/ para recibir los datos en formato JSON válido
            # Se incluye un User-Agent porque ipapi.co suele bloquear el User-Agent por defecto de Python
            headers = {"User-Agent": "Mozilla/5.0"}
            respuesta = requests.get(
                "https://ipapi.co", headers=headers, timeout=5
            ).json()

            ciudad = respuesta.get("city", "Desconocida")
            pais = respuesta.get("country_name", "Desconocido")
            lat = respuesta.get("latitude", "N/A")
            lon = respuesta.get("longitude", "N/A")

            texto_ubicacion.value = (
                f"Ciudad: {ciudad}, País: {pais}\nCoordenadas: {lat}, {lon}"
            )
        except Exception as ex:
            texto_ubicacion.value = f"Error al obtener datos: {ex}"

    boton = ft.Button(
        "Obtener ubicación", on_click=obtener_ubicacion, icon=ft.Icons.LOCATION_ON
    )

    return ft.Column(controls=[texto_ubicacion, boton])

def build_view(page: ft.Page) -> ft.View:
    page.title = "Google Maps en Flet 1.1.2"
    page.padding = 0

    mapa = ftm.Map(
        expand=True,
        initial_center=ftm.MapLatitudeLongitude(21.1220, -101.6820), # Ej. León, Gto.
        initial_zoom=13,
        layers=[
            ftm.TileLayer(
                # lyrs=m (mapa estándar), s (satélite), y (híbrido), t (terreno)
                url_template="https://google.com{x}&y={y}&z={z}",
                user_agent_package_name="com.tuapp.ejemplo",
            ),
            ftm.MarkerLayer(
                markers=[
                    ftm.Marker(
                        content=ft.Icon(ft.Icons.LOCATION_ON, color=ft.Colors.RED, size=40),
                        coordinates=ftm.MapLatitudeLongitude(21.1220, -101.6820),
                    )
                ]
            ),
            ftm.SimpleAttribution(text="Google Maps"),
        ],
    )

    page.add(ft.SafeArea(expand=True, content=mapa))
    page.update()
    def regresar_al_menu(e):
        page.navigate("/")

    vista = ft.View(
#        route="/localizador",
        bgcolor=ft.Colors.WHITE,
        controls=[
            ft.Text("Localizador en Maps", size=24,color=ft.Colors.BLACK, weight=ft.FontWeight.BOLD),
            ft.Button(
                "Regresar al menú",
                on_click=regresar_al_menu,
            ),
            mapa,
            vista_teorica(),
        ],
    )
    return vista