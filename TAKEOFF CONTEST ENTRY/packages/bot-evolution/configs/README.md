# bot-evolution configs

Expert profiles (YAML) loaded by `BaseBot` helpers in `src/agent.py`.

- `experts/` - 7 expert bots: architect, performance, quality, debug, coordination, memory, evolution.
- Each profile sets `base_class: "BaseBot"`, an `ability_stack`, `resource_allocation`, `memory_access`, and `domain`.

Loading: `load_all_experts("configs/experts")` returns `BaseBot` instances.