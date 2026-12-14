from mesa import Model
from mesa.datacollection import DataCollector
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


class SchellingAgent(CellAgent):
    """Resident belonging to Group 0 (Red) or Group 1 (Blue)."""

    def __init__(self, model, cell, agent_type):
        super().__init__(model)
        self.cell = cell
        self.type = agent_type

    def step(self):
        neighbors = list(self.cell.neighborhood.agents)
        if not neighbors:
            return

        similar = sum(1 for n in neighbors if n.type == self.type)
        if (similar / len(neighbors)) < self.model.homophily:
            self.cell = self.model.grid.select_random_empty_cell()
        else:
            self.model.happy_agents += 1


class SchellingModel(Model):
    """Schelling Segregation Model using modern discrete_space."""

    def __init__(self, width=20, height=20, density=0.8, homophily=0.3, rng=None):
        super().__init__(rng=rng)

        self.density = density
        self.homophily = homophily
        self.happy_agents = 0

        self.grid = OrthogonalMooreGrid(
            (width, height), torus=True, capacity=1, random=self.random
        )

        self.datacollector = DataCollector(
            model_reporters={
                "happy_agents": lambda m: m.happy_agents,
                "percent_happy": lambda m: (
                    (m.happy_agents / len(m.agents)) * 100 if len(m.agents) > 0 else 0
                ),
            }
        )

        for cell in self.grid.all_cells:
            if self.random.random() < self.density:
                agent_type = 0 if self.random.random() < 0.5 else 1
                SchellingAgent(self, cell, agent_type)

        self.datacollector.collect(self)

    def step(self):
        self.happy_agents = 0
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)

        if self.happy_agents == len(self.agents):
            self.running = False