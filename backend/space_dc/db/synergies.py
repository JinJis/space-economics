"""
Cross-industry synergy parameters.

Each entry captures the per-year revenue, recurring cost, capex delta,
and mass delta a partnership would add to a base orbital DC node.
The synergy classes in `space_dc.synergies` consume these parameters.
Numbers are order-of-magnitude estimates anchored to public market data.
"""

SYNERGIES = {

    # ---- 1. Direct-to-cell (D2C) telecom -----------------------------------
    # Reference: AST SpaceMobile + Vodafone, SpaceX D2C w/ T-Mobile, Apple +
    # Globalstar, Skylo.  Edge AI on-orbit handles voice-to-text, real-time
    # translation, AI assistant.  Revenue = cents per active D2C user-month
    # accruing to compute provider.
    "direct_to_cell": {
        "subscribers_share_pct":   0.05,    # 5% of global D2C subs route AI thru us
        "rev_per_sub_month_usd":   0.20,    # premium-tier slice of carrier ARPU
        "edge_node_cost_usd":      8_000_000,  # extra capex per node for D2C link
        "edge_node_kg":            120,        # extra mass per node
        "edge_node_kw":            6.0,        # extra IT load
        "latency_advantage_ms":    8,          # vs ground hop via fiber
    },

    # ---- 2. Earth-observation imagery AI ----------------------------------
    # Reference: Planet Labs SkySat (5x/day revisit), Maxar WorldView,
    # Capella SAR, ICEYE, BlackSky.  Aggregate ~PB/day downlink today, much
    # of which is wasted bandwidth on uninteresting frames.  Edge-AI
    # compression / triage saves bandwidth and offers feature-extraction
    # service revenue.
    "earth_observation": {
        "scenes_processed_yr":     8.0e7,   # scenes/year (8M EO + 72M SAR)
        "rev_per_scene_usd":       0.04,    # feature extraction fee
        "compression_rev_usd_pb":  120_000, # bandwidth-savings rev share, $/PB
        "model_capex_usd":         12_000_000,  # CV/SAR model dev + onboard NN
        "model_kg":                25,          # specialized inference card
        "model_kw":                3.5,
    },

    # ---- 3. Defense / sovereign cloud tier --------------------------------
    # ITAR-clean isolation, sovereign jurisdiction (Five Eyes / EU / Japan).
    # Customer pays 3-10x retail; long contracts; counter-cyclical.
    "defense_sovereign": {
        "tier_share_of_capacity":  0.20,    # 20% of compute reserved
        "price_multiplier":        4.5,     # vs. base retail $/M-token
        "isolation_capex_usd":     22_000_000,  # trust-zone HW + audit
        "isolation_kg":            45,
        "isolation_kw":            1.2,
        "contract_yrs":            7,       # multi-year sticky
    },

    # ---- 4. Hosted-payload + ISL mesh -------------------------------------
    # Either we host on a partner constellation bus (Starlink / Kuiper /
    # IRIS^2 / Telesat) avoiding solo-bus capex, OR we host third-party
    # payloads on our spare bus capacity.  Also relay ISL traffic for fee.
    "hosted_payload": {
        "bus_share_capex_savings_pct": 0.30,    # save 30% bus dry-mass capex
        "bus_share_mass_savings_pct":  0.25,    # save 25% bus dry mass
        "isl_relay_rev_usd_yr":        18_000_000,  # mesh-node fee
        "third_party_payload_rev_yr":  6_500_000,
        "host_integration_capex_usd":  4_000_000,
    },

    # ---- 5. In-space servicing + refueling --------------------------------
    # Astroscale ELSA-M, Northrop Grumman MEV, Orbit Fab GAS station.  Adds
    # refuel port (already in propulsion db).  Pays back via mission life
    # extension (5y -> 8y) and robotic GPU module hot-swap (mitigates
    # tech-obsolescence).
    "in_space_servicing": {
        "service_event_cost_usd":  35_000_000,  # per servicing visit
        "service_events_in_life":  2,           # one refuel + one swap
        "life_extension_yrs":      3.0,         # extra revenue years gained
        "obsolescence_mitigation": 0.50,        # 50% of obsolescence haircut avoided
        "refuel_port_capex_usd":   1_500_000,   # adapter (overlaps DB.propulsion)
    },

    # ---- 6. QKD / secure-comms tier ---------------------------------------
    # Quantum-key-distribution trust node.  Finance / sovereign / defense
    # customers pay session-based premium for ETSI-grade key delivery.
    "qkd_secure_comms": {
        "key_sessions_yr":         6.0e6,
        "rev_per_session_usd":     0.45,
        "qkd_capex_usd":           14_000_000,  # source + telescope + board
        "qkd_kg":                  35,
        "qkd_kw":                  0.22,
    },

    # ---- 7. Climate / weather / agritech inference ------------------------
    # Inference-as-a-service for parametric weather insurance, climate-risk
    # finance, agritech.  Subscription tier; revenue scales with subscribers.
    "climate_inference": {
        "subscriber_count":        4_500,        # insurers + funds + agtech
        "rev_per_sub_yr_usd":      45_000,       # enterprise SaaS-like
        "model_dev_capex_usd":     6_000_000,    # initial climate model port
        "model_kg":                10,
        "model_kw":                1.5,
    },

    # ---- 8. Space-based solar power partnership ---------------------------
    # Co-deploy with SBSP demonstrator (Caltech SSPP, Virtus Solis).  Shared
    # EPS / structure overhead amortized across two missions; eventually
    # rectenna-export power revenue.
    "space_based_solar_power": {
        "shared_bus_capex_savings_pct": 0.10,   # 10% capex offset by SBSP partner
        "shared_solar_kg_savings_pct":  0.15,   # share of solar wing
        "power_export_kw":              50,     # co-deployed export capacity
        "power_export_rev_usd_kwh":     0.18,   # ground rectenna PPA
        "power_export_capacity_factor": 0.55,
        "joint_capex_usd":              22_000_000,
    },
}
