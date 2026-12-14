from model import SchellingModel

model = SchellingModel(width=20, height=20, density=0.8, homophily=0.3, rng=42)
print(f"Total Agents: {len(model.agents)}")

step_count = 0
while model.running and step_count < 50:
    step_count += 1
    model.step()
    percent_happy = (model.happy_agents / len(model.agents)) * 100
    print(f"Step {step_count:02d}: {percent_happy:.1f}% happy")

print(f"\nSimulation Complete! Total steps taken: {step_count}")