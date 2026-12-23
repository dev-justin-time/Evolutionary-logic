# Unnamed CodeViz Diagram

```mermaid
graph TD

    flow_options.cv::start1["**start**<br>[External]"]
    flow_options.cv::a2["**Initial Data Load**<br>process_manager.py `load_data`"]
    flow_options.cv::a3["**Detect Duplicates**<br>packages/bot-evolution/src/evolution.py `detect_duplicates`, packages/bot-evolution/src/agent.py `_check_for_duplicates`"]
    flow_options.cv::dec4["**Duplicates Found?**<br>[External]"]
    flow_options.cv::a6["**Choose Removal Strategy**<br>[External]"]
    flow_options.cv::a11["**Keep First Instance**<br>packages/bot-evolution/src/evolution.py `keep_first_duplicate`"]
    flow_options.cv::a16["**Proceed with Data**<br>[External]"]
    flow_options.cv::merge17["<br>[External]"]
    flow_options.cv::a18["**Process Unique Data**<br>[External]"]
    flow_options.cv::end19["**end**<br>[External]"]
    subgraph flow_options.cv::forkg7["**fork**<br>[External]"]
        flow_options.cv::fork8["<br>[External]"]
        flow_options.cv::join9["<br>[External]"]
        flow_options.cv::a10["**Delete All Duplicates**<br>packages/bot-evolution/src/evolution.py `remove_all_duplicates`"]
        %% Edges at this level (grouped by source)
        flow_options.cv::fork8["<br>[External]"] --> flow_options.cv::a10["**Delete All Duplicates**<br>packages/bot-evolution/src/evolution.py `remove_all_duplicates`"]
        flow_options.cv::a10["**Delete All Duplicates**<br>packages/bot-evolution/src/evolution.py `remove_all_duplicates`"] --> flow_options.cv::join9["<br>[External]"]
    end
    subgraph flow_options.cv::forkg12["**fork**<br>[External]"]
        flow_options.cv::fork13["<br>[External]"]
        flow_options.cv::join14["<br>[External]"]
        flow_options.cv::a15["**Merge Duplicates**<br>packages/bot-evolution/src/evolution.py `merge_duplicates`"]
        %% Edges at this level (grouped by source)
        flow_options.cv::fork13["<br>[External]"] --> flow_options.cv::a15["**Merge Duplicates**<br>packages/bot-evolution/src/evolution.py `merge_duplicates`"]
        flow_options.cv::a15["**Merge Duplicates**<br>packages/bot-evolution/src/evolution.py `merge_duplicates`"] --> flow_options.cv::join14["<br>[External]"]
    end
    %% Edges at this level (grouped by source)
    flow_options.cv::start1["**start**<br>[External]"] --> flow_options.cv::a2["**Initial Data Load**<br>process_manager.py `load_data`"]
    flow_options.cv::a2["**Initial Data Load**<br>process_manager.py `load_data`"] --> flow_options.cv::a3["**Detect Duplicates**<br>packages/bot-evolution/src/evolution.py `detect_duplicates`, packages/bot-evolution/src/agent.py `_check_for_duplicates`"]
    flow_options.cv::a6["**Choose Removal Strategy**<br>[External]"] --> flow_options.cv::fork8["<br>[External]"]
    flow_options.cv::join9["<br>[External]"] --> flow_options.cv::a11["**Keep First Instance**<br>packages/bot-evolution/src/evolution.py `keep_first_duplicate`"]
    flow_options.cv::a11["**Keep First Instance**<br>packages/bot-evolution/src/evolution.py `keep_first_duplicate`"] --> flow_options.cv::fork13["<br>[External]"]
    flow_options.cv::dec4["**Duplicates Found?**<br>[External]"] -->|"yes"| flow_options.cv::a6["**Choose Removal Strategy**<br>[External]"]
    flow_options.cv::dec4["**Duplicates Found?**<br>[External]"] -->|"no"| flow_options.cv::a16["**Proceed with Data**<br>[External]"]
    flow_options.cv::join14["<br>[External]"] --> flow_options.cv::merge17["<br>[External]"]
    flow_options.cv::a16["**Proceed with Data**<br>[External]"] --> flow_options.cv::merge17["<br>[External]"]
    flow_options.cv::a3["**Detect Duplicates**<br>packages/bot-evolution/src/evolution.py `detect_duplicates`, packages/bot-evolution/src/agent.py `_check_for_duplicates`"] --> flow_options.cv::dec4["**Duplicates Found?**<br>[External]"]
    flow_options.cv::merge17["<br>[External]"] --> flow_options.cv::a18["**Process Unique Data**<br>[External]"]
    flow_options.cv::a18["**Process Unique Data**<br>[External]"] --> flow_options.cv::end19["**end**<br>[External]"]

```
# Unnamed CodeViz Diagram

```mermaid
graph TD

    base.cv::nginx["**Nginx**<br>docker-compose.yml `nginx:`, nginx.conf `listen 80;`"]
    base.cv::master_archive["**Master Archive Service**<br>docker-compose.yml `master-archive:`, packages/master-archive/ `build: ./packages/master-archive`"]
    base.cv::bot_evolution["**Bot Evolution Service**<br>docker-compose.yml `bot-evolution:`, packages/bot-evolution/ `build: ./packages/bot-evolution`"]
    base.cv::swarm_coordination["**Swarm Coordination Service**<br>docker-compose.yml `swarm-coordination:`, packages/swarm-coordination/ `build: ./packages/swarm-coordination`"]
    base.cv::feedback_loop["**Feedback Loop Service**<br>docker-compose.yml `feedback-loop:`, packages/feedback-loop/ `build: ./packages/feedback-loop`"]
    base.cv::logic_blocks["**Logic Blocks Service**<br>deployment.yaml `name: logic-blocks`, packages/logic-blocks/ `build: cargo build --release`"]
    base.cv::formula_memory["**Formula Memory Service**<br>deployment.yaml `name: formula-memory`, packages/formula-memory/ `build: cargo build --release`"]
    base.cv::hardware_optimizer["**Hardware Optimizer Service**<br>deployment.yaml `name: hardware-optimizer`, packages/hardware-optimizer/ `build: cargo build --release`"]
    base.cv::ability_composition["**Ability Composition Service**<br>deployment.yaml `name: ability-composition`, packages/ability-composition/ `build: cargo build --release`"]
    base.cv::process_manager["**Process Manager**<br>process_manager.py `class ProcessManager:`, process_manager.py `PACKAGES = [`"]
    base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::gpu_api["**GPU / Graphics API**<br>packages/hardware-optimizer/Cargo.toml `wgpu =`"]
    base.cv::user["**External User**<br>frontend/ `index.html`"]
    %% Edges at this level (grouped by source)
    base.cv::user["**External User**<br>frontend/ `index.html`"] -->|"Accesses via HTTPS"| base.cv::nginx["**Nginx**<br>docker-compose.yml `nginx:`, nginx.conf `listen 80;`"]
    base.cv::nginx["**Nginx**<br>docker-compose.yml `nginx:`, nginx.conf `listen 80;`"] -->|"Proxies requests to"| base.cv::master_archive["**Master Archive Service**<br>docker-compose.yml `master-archive:`, packages/master-archive/ `build: ./packages/master-archive`"]
    base.cv::master_archive["**Master Archive Service**<br>docker-compose.yml `master-archive:`, packages/master-archive/ `build: ./packages/master-archive`"] -->|"Stores data in"| base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::bot_evolution["**Bot Evolution Service**<br>docker-compose.yml `bot-evolution:`, packages/bot-evolution/ `build: ./packages/bot-evolution`"] -->|"Stores data in"| base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::swarm_coordination["**Swarm Coordination Service**<br>docker-compose.yml `swarm-coordination:`, packages/swarm-coordination/ `build: ./packages/swarm-coordination`"] -->|"Stores data in"| base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::feedback_loop["**Feedback Loop Service**<br>docker-compose.yml `feedback-loop:`, packages/feedback-loop/ `build: ./packages/feedback-loop`"] -->|"Stores data in"| base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::formula_memory["**Formula Memory Service**<br>deployment.yaml `name: formula-memory`, packages/formula-memory/ `build: cargo build --release`"] -->|"Stores data in"| base.cv::sqlite_db["**SQLite Database**<br>packages/formula-memory/Cargo.toml `rusqlite =`, deployment.yaml `database: OPENTAKEOFF_DB_PATH`"]
    base.cv::hardware_optimizer["**Hardware Optimizer Service**<br>deployment.yaml `name: hardware-optimizer`, packages/hardware-optimizer/ `build: cargo build --release`"] -->|"Utilizes"| base.cv::gpu_api["**GPU / Graphics API**<br>packages/hardware-optimizer/Cargo.toml `wgpu =`"]
    base.cv::process_manager["**Process Manager**<br>process_manager.py `class ProcessManager:`, process_manager.py `PACKAGES = [`"] -->|"Manages"| base.cv::master_archive["**Master Archive Service**<br>docker-compose.yml `master-archive:`, packages/master-archive/ `build: ./packages/master-archive`"]
    base.cv::process_manager["**Process Manager**<br>process_manager.py `class ProcessManager:`, process_manager.py `PACKAGES = [`"] -->|"Manages"| base.cv::bot_evolution["**Bot Evolution Service**<br>docker-compose.yml `bot-evolution:`, packages/bot-evolution/ `build: ./packages/bot-evolution`"]
    base.cv::process_manager["**Process Manager**<br>process_manager.py `class ProcessManager:`, process_manager.py `PACKAGES = [`"] -->|"Manages"| base.cv::swarm_coordination["**Swarm Coordination Service**<br>docker-compose.yml `swarm-coordination:`, packages/swarm-coordination/ `build: ./packages/swarm-coordination`"]
    base.cv::process_manager["**Process Manager**<br>process_manager.py `class ProcessManager:`, process_manager.py `PACKAGES = [`"] -->|"Manages"| base.cv::feedback_loop["**Feedback Loop Service**<br>docker-compose.yml `feedback-loop:`, packages/feedback-loop/ `build: ./packages/feedback-loop`"]

```
---
*Generated by [CodeViz.ai](https://codeviz.ai) on 12/23/2026, 12:30:24 PM* cvpkg_80ddc8beecd5
