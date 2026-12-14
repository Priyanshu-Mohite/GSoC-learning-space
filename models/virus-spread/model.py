from enum import Enum
from mesa import Model
from mesa.datacollection import DataCollector
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


class State(Enum):
    SUSCEPTIBLE = 0
    INFECTED = 1
    RECOVERED = 2


class VirusAgent(CellAgent):
    """Citizen roaming a grid who can contract, spread, and recover from a virus."""

    def __init__(self, model, cell, initial_state=State.SUSCEPTIBLE):
        super().__init__(model)
        self.cell = cell
        self.state = initial_state
        self.infection_time = 0

    def move(self):
        self.cell = self.cell.neighborhood.select_random_cell()

    def infect_others(self):
        for other in self.cell.agents:
            if other is not self and other.state == State.SUSCEPTIBLE:
                if self.random.random() < self.model.infection_rate:
                    other.state = State.INFECTED

    def step(self):
        self.move()
        if self.state == State.INFECTED:
            self.infect_others()
            self.infection_time += 1
            if self.infection_time >= self.model.recovery_days:
                self.state = State.RECOVERED


class VirusModel(Model):
    """SIR Epidemic Model using modern discrete_space."""

    def __init__(
        self,
        n_agents=100,
        width=15,
        height=15,
        initial_infected=3,
        infection_rate=0.3,
        recovery_days=10,
        rng=None,
    ):
        super().__init__(rng=rng)

        self.infection_rate = infection_rate
        self.recovery_days = recovery_days
        self.grid = OrthogonalMooreGrid((width, height), torus=True, random=self.random)

        self.datacollector = DataCollector(
            model_reporters={
                "Susceptible": lambda m: sum(1 for a in m.agents if a.state == State.SUSCEPTIBLE),
                "Infected": lambda m: sum(1 for a in m.agents if a.state == State.INFECTED),
                "Recovered": lambda m: sum(1 for a in m.agents if a.state == State.RECOVERED),
            }
        )

        cells = self.random.choices(self.grid.all_cells.cells, k=n_agents)
        for i, cell in enumerate(cells):
            state = State.INFECTED if i < initial_infected else State.SUSCEPTIBLE
            VirusAgent(self, cell, initial_state=state)

        self.datacollector.collect(self)

    def step(self):
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)

        if sum(1 for a in self.agents if a.state == State.INFECTED) == 0:
            self.running = False