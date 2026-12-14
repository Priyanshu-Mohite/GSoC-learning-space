from mesa.visualization import Slider, SolaraViz, SpaceRenderer, make_plot_component
from mesa.visualization.components import AgentPortrayalStyle, PropertyLayerStyle
from model import PuneTrafficModel


def agent_portrayal(agent):
    if agent.speed == 0:
        return AgentPortrayalStyle(
            color="#ef4444",
            marker="o",
            size=65,
            tooltip={
                "Vehicle": agent.unique_id,
                "Speed": agent.speed,
                "Status": "Jammed",
            },
        )
    if agent.speed == 1:
        return AgentPortrayalStyle(
            color="#eab308",
            marker=">",
            size=65,
            tooltip={
                "Vehicle": agent.unique_id,
                "Speed": agent.speed,
                "Status": "Slow",
            },
        )
    return AgentPortrayalStyle(
        color="#22c55e",
        marker=">",
        size=65,
        tooltip={
            "Vehicle": agent.unique_id,
            "Speed": agent.speed,
            "Status": "Free Flow",
        },
    )


def propertylayer_portrayal(layer):
    layer_name = getattr(layer, "name", layer)
    if layer_name == "blocked":
        return PropertyLayerStyle(
            color="#f97316", alpha=0.85, colorbar=False, vmin=0, vmax=1
        )
    return None


def post_process_space(chart):
    return (
        chart.properties(
            width=820,
            height=190,
            title="Pune Traffic Bottleneck (Green: Fast | Yellow: Slow | Red: Jammed | Orange: Barricade)",
        )
        .configure_legend(disable=True)
    )


model_params = {
    "n_vehicles": Slider("Vehicles on Road", 45, 10, 110, 5),
    "p_slow": Slider("Driver Dawdling (p_slow)", 0.15, 0.0, 0.5, 0.05),
    "bottleneck_start": 36,
    "bottleneck_end": Slider("Barricade End (x)", 44, 37, 54, 1),
    "width": 60,
    "height": 3,
    "max_speed": 4,
    "rng": 42,
}

initial_model = PuneTrafficModel(n_vehicles=45, rng=42)

renderer = (
    SpaceRenderer(initial_model, backend="altair")
    .setup_structure(grid_color="#94a3b8", grid_opacity=0.35)
    .setup_agents(agent_portrayal)
    .setup_propertylayer(propertylayer_portrayal)
)
renderer.post_process = post_process_space
renderer.render()

traffic_chart = make_plot_component({"Moving": "#22c55e", "Jammed": "#ef4444"})
speed_chart = make_plot_component({"Avg Speed": "#3b82f6"})

page = SolaraViz(
    initial_model,
    renderer,
    components=[traffic_chart, speed_chart],
    model_params=model_params,
    name="Pune Traffic Bottleneck (NaSch ABM)",
    play_interval=200,
)