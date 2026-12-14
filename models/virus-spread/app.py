from mesa.visualization import Slider, SolaraViz, SpaceRenderer, make_plot_component
from mesa.visualization.components import AgentPortrayalStyle
from model import State, VirusModel

COLOR_MAP = {
    State.SUSCEPTIBLE: "#2ca02c",
    State.INFECTED: "#d62728",
    State.RECOVERED: "#1f77b4",
}


def agent_portrayal(agent):
    x, y = agent.cell.coordinate
    return AgentPortrayalStyle(
        x=x,
        y=y,
        color=COLOR_MAP[agent.state],
        size=90,
        tooltip={"ID": agent.unique_id, "State": agent.state.name},
    )


model_params = {
    "rng": {"type": "InputText", "value": 42, "label": "Random Seed"},
    "width": 15,
    "height": 15,
    "n_agents": Slider("Population", 100, 20, 200, 10),
    "initial_infected": Slider("Initial Infected", 3, 1, 10, 1),
    "infection_rate": Slider("Transmission Rate", 0.3, 0.05, 1.0, 0.05),
    "recovery_days": Slider("Recovery Duration (Days)", 10, 3, 25, 1),
}

initial_model = VirusModel(rng=42)

renderer = (
    SpaceRenderer(initial_model, backend="altair")
    .setup_structure(grid_color="#94a3b8", grid_opacity=0.25)
    .setup_agents(agent_portrayal)
)
renderer.render()
renderer.post_process = lambda chart: chart.properties(width=420, height=420, title="City Grid (SIR Spread)")

EpidemicPlot = make_plot_component(
    {"Susceptible": "#2ca02c", "Infected": "#d62728", "Recovered": "#1f77b4"}
)

page = SolaraViz(
    initial_model,
    renderer,
    components=[EpidemicPlot],
    model_params=model_params,
    name="Epidemic Outbreak (SIR Model)",
    play_interval=200,
)