"""IT bill-of-materials per node: GPU, CPU, memory, NVMe, NICs, optics."""

IT_COMPONENTS = {
    "gpu_b200": {
        "tdp_w": 1000, "tflops_fp8": 9000, "mem_bw_tbps": 8.0,
        "vram_gb": 192, "mfu": 0.40, "mass_kg": 2.0, "price": 40_000,
        "max_temp_c": 85, "tid_lifetime_krad": 8.0,
        "mtbf_h": 200_000,                   # ground MTBF; derated in-orbit
    },
    "cpu_host":          {"tdp_w": 350, "mass_kg": 2.5, "price": 10_000,
                          "mtbf_h": 500_000},
    "ecc_dimm_64gb":     {"tdp_w": 5,   "mass_kg": 0.05, "price": 400,
                          "mtbf_h": 2_000_000},
    "nvme_e3s_8tb":      {"tdp_w": 18,  "mass_kg": 0.25, "price": 2_500,
                          "tid_lifetime_krad": 5.0, "mtbf_h": 1_500_000},
    "nic_400g_switch":   {"tdp_w": 450, "mass_kg": 8.0, "price": 28_000,
                          "mtbf_h": 350_000},
    "optical_xcvr_800g": {"tdp_w": 14,  "mass_kg": 0.04, "price": 1_500,
                          "mtbf_h": 800_000},
    "fpga_smartnic":     {"tdp_w": 75,  "mass_kg": 0.4, "price": 8_000,
                          "mtbf_h": 600_000},
    "vrm_module":        {"tdp_w": 0,   "mass_kg": 0.6, "price": 2_500,
                          "eff": 0.94, "mtbf_h": 700_000},
    "bmc_radhard":       {"tdp_w": 8,   "mass_kg": 0.05, "price": 3_000,
                          "mtbf_h": 1_500_000},
    "pcb_node_chassis":  {"tdp_w": 0,   "mass_kg": 6.5, "price": 7_000,
                          "mtbf_h": 5_000_000},
}
