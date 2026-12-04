import matplotlib
matplotlib.use("WebAgg") 
import flet as ft
import flet_charts as fch
import matplotlib.pyplot as plt


def graficar_barra():
    fig, ax = plt.subplots()
    meds = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes","Sabado","Domingo"]
    counts = [2,6,3,2,6,1,5]
    bar_colors = ["tab:purple", "tab:purple","tab:purple","tab:purple","tab:purple","tab:purple","tab:purple"]

    ax.bar(meds, counts, color=bar_colors)

    ax.tick_params(axis="both", labelsize=5, colors="black")
    ax.set_ylabel("Medicamento consumido", fontsize=9, color="black")
    ax.set_title(
        "Cantidad de medicamento consumido durante la semana",
        fontsize=5,
        color="black",
    )
    return ft.SafeArea(
            expand=False,
            content=ft.Container(
                width=350,
                height=300,
                content=fch.MatplotlibChart(figure=fig, expand=True),
            ),
        )

def graficar_linea():
     chart = fch.LineChart(
        min_x=0,
        max_x=7,
        min_y=5,
        max_y=11,
        height=110,
        expand=False,
        left_axis=fch.ChartAxis(
            title=ft.Text(
                "Tareas realizadas",
                color=ft.Colors.BLACK,
                size=12,
            ),
            label_spacing=1,
            labels=[
                fch.ChartAxisLabel(
                    value=value,
                    label=ft.Text(
                        str(value),
                        color=ft.Colors.BLACK,
                        size=10,
                    ),
                )
                for value in range(5, 12)
            ],
        ),
        bottom_axis=fch.ChartAxis(
            title=ft.Text(
                "Día de la semana",
                color=ft.Colors.BLACK,
                size=12,
            ),
            label_spacing=1,
            label_size=42,
            labels=[
                fch.ChartAxisLabel(
                    value=value,
                    label=ft.Text(
                        day,
                        color=ft.Colors.BLACK,
                        size=9,
                    ),
                )
                for value, day in enumerate(
                    (
                        "Lunes",
                        "Martes",
                        "Miércoles",
                        "Jueves",
                        "Viernes",
                        "Sábado",
                        "Domingo",
                    ),
                    start=1,
                )
            ],
        ),
        data_series=[
            fch.LineChartData(
                color=ft.Colors.BLUE_GREY,
                curved=True,
                points=[
                    fch.LineChartDataPoint(1, 6),
                    fch.LineChartDataPoint(2, 9),
                    fch.LineChartDataPoint(3, 9),
                    fch.LineChartDataPoint(4, 7),
                    fch.LineChartDataPoint(5, 10),
                    fch.LineChartDataPoint(6, 5),
                    fch.LineChartDataPoint(7, 8),
                ],
            )
        ],
    ) 
     return ft.Container(
         content=ft.Column(
             [
                 ft.Text(
                     "Cantidad de tareas durante la semana",
                     size=18,
                     color=ft.Colors.BLACK,
                 ),
                 chart,
             ],
             spacing=0,
         ),
         height=130,
         expand=False,
     )

def build_view(page: ft.Page) -> ft.View:
    return ft.View(
        route="/graficas",
        bgcolor=ft.Colors.WHITE,
        controls=[
            ft.Text("Graficas", size=30,color=ft.Colors.BLACK, weight=ft.FontWeight.BOLD),
            graficar_linea(), 
            graficar_barra(),
            ft.Button(
                "Regresar al menú",
                on_click=lambda _: page.navigate("/"),
            ),
        ],
    )