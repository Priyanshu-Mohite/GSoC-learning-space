from mesa.visualization import Slider, SolaraViz, SpaceRenderer, make_plot_component
from mesa.visualization.components import AgentPortrayalStyle
from model import SchellingModel


def agent_portrayal(agent):
    x, y = agent.cell.coordinate
    return AgentPortrayalStyle(
        x=x,
        y=y,
        color="#1f77b4" if agent.type == 1 else "#d62728",
        size=100,
        tooltip={"Agent ID": agent.unique_id, "Group": "Blue" if agent.type == 1 else "Red"},
    )


model_params = {
    "rng": {"type": "InputText", "value": 42, "label": "Random Seed"},
    "width": 20,
    "height": 20,
    "density": Slider("Density", 0.8, 0.1, 0.95, 0.05),
    "homophily": Slider("Homophily (Tolerance)", 0.3, 0.0, 1.0, 0.05),
}

initial_model = SchellingModel(width=20, height=20, density=0.8, homophily=0.3, rng=42)

renderer = (
    SpaceRenderer(initial_model, backend="altair")
    .setup_structure(grid_color="#94a3b8", grid_opacity=0.25)
    .setup_agents(agent_portrayal)
)
renderer.render()
renderer.post_process = lambda chart: chart.properties(width=420, height=420, title="Neighborhood Grid")

HappyPlot = make_plot_component({"percent_happy": "tab:green"})

page = SolaraViz(
    initial_model,
    renderer,
    components=[HappyPlot],
    model_params=model_params,
    name="Schelling's Segregation Model",
    play_interval=200,
)