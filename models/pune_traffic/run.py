from model import PuneTrafficModel


def print_road(model, step_num):
    """Terminal me 3-lane road ka visual snapshot print karta hai."""
    print(f"\n--- Step {step_num:02d} ---")
    for y in range(model.grid.height - 1, -1, -1):
        row = []
        for x in range(model.grid.width):
            cell = model.grid[x, y]
            if cell.blocked:
                row.append("#")
            elif cell.is_empty:
                row.append(".")
            else:
                agent = cell.agents[0]
                row.append("X" if agent.is_stalled else str(agent.speed))
        print(f"L{y}: " + "".join(row))


if __name__ == "__main__":
    model = PuneTrafficModel(n_vehicles=45, rng=42)
    print("Legend: [1-4] Moving Speed  [X] Jammed (Speed 0)  [#] Metro Barricade  [.] Empty")

    print_road(model, 0)
    for step in range(1, 31):
        model.step()
        if step in (1, 10, 20, 30):
            print_road(model, step)
            stalled = sum(1 for a in model.agents if a.is_stalled)
            avg_speed = sum(a.speed for a in model.agents) / len(model.agents)
            print(
                f"Jammed: {stalled}/{len(model.agents)} | "
                f"Avg Speed: {avg_speed:.2f} | "
                f"Bottleneck Throughput: {model.step_throughput}"
            )