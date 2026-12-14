from mesa import DataCollector, Model
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


class VehicleAgent(CellAgent):
    """
    Multi-lane Nagel-Schreckenberg (NaSch) vehicle agent.
    Supports variable speed, early zipper-merge before barricades,
    safe lane changing, braking, and random dawdling.
    """

    def __init__(self, model, cell, max_speed=4):
        super().__init__(model)
        self.cell = cell
        self.max_speed = max_speed
        self.speed = self.random.randint(1, max_speed)
        self.next_speed = self.speed
        self.is_stalled = False

    def _gap_ahead(self, x, y, max_look):
        """Count consecutive empty, unblocked cells ahead in lane y."""
        width = self.model.grid.width
        for d in range(1, max_look + 1):
            c = self.model.grid[(x + d) % width, y]
            if c.blocked or not c.is_empty:
                return d - 1
        return max_look

    def _gap_behind(self, x, y, max_look):
        """Count consecutive empty, unblocked cells behind in lane y."""
        width = self.model.grid.width
        for d in range(1, max_look + 1):
            c = self.model.grid[(x - d) % width, y]
            if c.blocked or not c.is_empty:
                return d - 1
        return max_look

    def _barricade_dist(self, x, y, lookahead=8):
        """Distance to nearest barricade ahead in lane y, or None."""
        width = self.model.grid.width
        for d in range(1, lookahead + 1):
            if self.model.grid[(x + d) % width, y].blocked:
                return d
        return None

    def change_lane(self):
        """Phase 1: Lateral lane change (zipper-merge or overtaking)."""
        x, y = self.cell.coordinate
        height = self.model.grid.height
        adjacent_lanes = [ny for ny in (y - 1, y + 1) if 0 <= ny < height]
        self.random.shuffle(adjacent_lanes)

        barricade_here = self._barricade_dist(x, y, lookahead=8)
        desired_speed = min(self.speed + 1, self.max_speed)
        current_gap = self._gap_ahead(x, y, self.max_speed)

        for ny in adjacent_lanes:
            side_cell = self.model.grid[x, ny]
            if not side_cell.is_empty or side_cell.blocked:
                continue

            barricade_adj = self._barricade_dist(x, ny, lookahead=8)
            back_gap = self._gap_behind(x, ny, self.max_speed)

            # Case 1: Approaching barricade -> merge into open lane early
            if barricade_here is not None and barricade_adj is None:
                min_back = 0 if barricade_here <= 2 else 1
                if back_gap >= min_back:
                    self.cell = side_cell
                    return

            # Case 2: Free road -> overtake slower vehicle safely
            if barricade_here is None and barricade_adj is None:
                adj_gap = self._gap_ahead(x, ny, self.max_speed)
                if current_gap < desired_speed and adj_gap > current_gap and back_gap >= 2:
                    self.cell = side_cell
                    return

    def plan_move(self):
        """Phase 2a: Compute next NaSch speed simultaneously (no flickering)."""
        x, y = self.cell.coordinate
        # 1. Acceleration
        v = min(self.speed + 1, self.max_speed)
        # 2. Safe braking based on forward gap
        gap = self._gap_ahead(x, y, v)
        v = min(v, gap)
        # 3. Random dawdling (creates realistic shockwaves)
        if v > 0 and self.random.random() < self.model.p_slow:
            v -= 1

        self.next_speed = v

    def execute_move(self):
        """Phase 2b: Apply computed move and track bottleneck throughput."""
        x, y = self.cell.coordinate
        width = self.model.grid.width
        v = self.next_speed

        if v > 0:
            # Count vehicle if it clears the bottleneck exit this tick
            if x < self.model.bottleneck_end <= x + v:
                self.model.step_throughput += 1
            new_x = (x + v) % width
            self.cell = self.model.grid[new_x, y]

        self.speed = v
        self.is_stalled = (v == 0)


class PuneTrafficModel(Model):
    """
    3-lane Pune Highway ABM with Metro Construction Bottleneck
    using Multi-Lane Nagel-Schreckenberg physics.
    """

    def __init__(
        self,
        width=60,
        height=3,
        n_vehicles=45,
        bottleneck_start=36,
        bottleneck_end=44,
        max_speed=4,
        p_slow=0.15,
        rng=None,
    ):
        super().__init__(rng=rng)
        self.width = width
        self.height = height
        self.bottleneck_start = bottleneck_start
        self.bottleneck_end = bottleneck_end
        self.max_speed = max_speed
        self.p_slow = p_slow
        self.step_throughput = 0

        self.grid = OrthogonalMooreGrid(
            (width, height),
            torus=False,
            capacity=1,
            random=self.random,
        )

        # Property layer for Metro construction barricades
        self.grid.create_property_layer("blocked", default_value=False, dtype=bool)
        open_lane = height // 2
        for x in range(bottleneck_start, min(bottleneck_end, width)):
            for y in range(height):
                if y != open_lane:
                    self.grid[x, y].blocked = True

        # Spawn vehicles on unblocked cells
        open_cells = [cell for cell in self.grid.all_cells if not cell.blocked]
        vehicle_count = min(n_vehicles, len(open_cells))
        chosen_cells = self.random.sample(open_cells, k=vehicle_count)
        for cell in chosen_cells:
            VehicleAgent(self, cell, max_speed=max_speed)

        # DataCollector for SolaraViz live charts
        self.datacollector = DataCollector(
            model_reporters={
                "Moving": lambda m: sum(1 for a in m.agents if not a.is_stalled),
                "Jammed": lambda m: sum(1 for a in m.agents if a.is_stalled),
                "Avg Speed": lambda m: (
                    sum(a.speed for a in m.agents) / len(m.agents)
                    if len(m.agents) > 0
                    else 0.0
                ),
                "Throughput": lambda m: m.step_throughput,
            }
        )
        self.datacollector.collect(self)

    def step(self):
        self.step_throughput = 0
        # Phase 1: Lane changes (sequential so two cars never merge into same cell)
        self.agents.shuffle_do("change_lane")
        # Phase 2: Parallel NaSch forward movement (zero random-order flickering)
        self.agents.do("plan_move")
        self.agents.do("execute_move")
        self.datacollector.collect(self)