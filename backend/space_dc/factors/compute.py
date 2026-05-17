"""Compute-payload sizing: GPUs, hosts, memory, NICs, optics, NVMe."""

from __future__ import annotations
import math

from backend.space_dc.factors.base import Factor, SubsystemReport


class ComputeFactor(Factor):
    name = "Compute"

    def compute(self, target_tps: float, model_n: str,
                redundancy: float = 0.20, **_) -> SubsystemReport:
        M  = self.db["llm_models"][model_n]
        IT = self.db["it_components"]
        G  = IT["gpu_b200"]

        bytes_per_tok = M["params_b"] * M["bytes_per_param"]
        bw_bound  = (target_tps * bytes_per_tok * 1e9) / (G["mem_bw_tbps"] * 1e12)
        flop_bound= (target_tps * M["flops_per_token"]) \
                    / (G["tflops_fp8"]*1e12*G["mfu"])
        vram_bound= (M["params_b"] * M["bytes_per_param"] * M["kv_margin"]) \
                    / G["vram_gb"]
        base_gpus = max(math.ceil(bw_bound), math.ceil(flop_bound),
                        math.ceil(vram_bound))
        total_gpus= math.ceil(base_gpus * (1 + redundancy))
        nodes     = math.ceil(total_gpus / 8)

        storage_tb = math.ceil((M["params_b"] * 1.5) / 1000) * 4
        nvme_qty   = math.ceil(storage_tb / 8)

        items = {
            "gpu_b200":          total_gpus,
            "cpu_host":          nodes * 2,
            "ecc_dimm_64gb":     nodes * 32,
            "nic_400g_switch":   nodes * 4,
            "optical_xcvr_800g": nodes * 16,
            "fpga_smartnic":     nodes * 2,
            "vrm_module":        nodes * 8,
            "bmc_radhard":       nodes * 1,
            "pcb_node_chassis":  nodes * 1,
            "nvme_e3s_8tb":      nvme_qty,
        }
        mass = power = cost = 0.0
        for sku, qty in items.items():
            spec = IT[sku]
            mass  += qty * spec["mass_kg"]
            power += qty * spec.get("tdp_w", 0)
            cost  += qty * spec["price"]

        return SubsystemReport(
            self.name, mass, power, cost,
            detail={
                "items": items, "base_gpus": base_gpus,
                "total_gpus": total_gpus, "nodes": nodes,
                "bound": {"bw": bw_bound, "flop": flop_bound,
                          "vram": vram_bound},
            })
