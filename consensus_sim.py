#!/usr/bin/env python3
"""
NETSANET CONSENSUS SIMULATION v2.0
Tsuki Tech-Aviv LLC, DBA Hayl Systems
Document ID: NETSANET-SIM-2026-002

Compares message complexity and projected latency:
  - PBFT: O(n^2) all-to-all broadcast, 3 sequential phases, queueing delay
  - Kidan (Directed Topological): O(k) local verification, near-zero queueing

Dependencies: Python 3.8+ standard library only.
"""

import random
import math
import time

TOPOLOGICAL_DIMENSION_K = 8
BASE_LATENCY_MIN_US = 10.0
BASE_LATENCY_MAX_US = 50.0
JITTER_FACTOR = 0.15
NODE_COUNTS = [10, 100, 1_000, 5_000, 50_000]
ROUNDS_PER_SIMULATION = 100
SEED = 2026

NIC_THROUGHPUT_MSGS_PER_US = 10.0
SWITCH_BUFFER_DEPTH = 512
QUEUEING_EXPONENT = 1.3

random.seed(SEED)


def sample_latency_us():
    base = random.uniform(BASE_LATENCY_MIN_US, BASE_LATENCY_MAX_US)
    jitter = base * random.uniform(-JITTER_FACTOR, JITTER_FACTOR)
    return max(1.0, base + jitter)


def pbft_queueing_delay_us(messages_per_node, n):
    drain_time_us = messages_per_node / NIC_THROUGHPUT_MSGS_PER_US
    saturation_ratio = messages_per_node / SWITCH_BUFFER_DEPTH
    if saturation_ratio > 1.0:
        queueing_penalty = drain_time_us * (saturation_ratio ** QUEUEING_EXPONENT)
    else:
        queueing_penalty = drain_time_us * saturation_ratio * 0.1
    return queueing_penalty


def kidan_queueing_delay_us(k):
    return k / NIC_THROUGHPUT_MSGS_PER_US


def simulate_pbft_round(n):
    f = int(n / 3)
    pre_prepare_msgs = n - 1
    prepare_msgs = n * (n - 1)
    commit_msgs = n * (n - 1)
    total_msgs = pre_prepare_msgs + prepare_msgs + commit_msgs
    msgs_per_node_prepare = n - 1
    msgs_per_node_commit = n - 1

    lat_phase1 = sample_latency_us()
    lat_phase1 += pbft_queueing_delay_us(pre_prepare_msgs, n)

    lat_phase2_broadcast = sample_latency_us()
    lat_phase2_wait = sample_latency_us() * 1.5
    lat_phase2_queue = pbft_queueing_delay_us(msgs_per_node_prepare, n)
    lat_phase2 = lat_phase2_broadcast + lat_phase2_wait + lat_phase2_queue

    lat_phase3_broadcast = sample_latency_us()
    lat_phase3_wait = sample_latency_us() * 1.5
    lat_phase3_queue = pbft_queueing_delay_us(msgs_per_node_commit, n)
    lat_phase3 = lat_phase3_broadcast + lat_phase3_wait + lat_phase3_queue

    total_latency_us = lat_phase1 + lat_phase2 + lat_phase3
    return total_msgs, total_latency_us


def simulate_pbft(n, rounds):
    total_msgs = 0
    total_lat = 0.0
    for _ in range(rounds):
        msgs, lat = simulate_pbft_round(n)
        total_msgs += msgs
        total_lat += lat
    return total_msgs // rounds, total_lat / rounds


def simulate_kidan_round(n, k):
    depth = max(1, math.ceil(math.log(max(2, n)) / math.log(max(2, k))))
    gossip_msgs = n * k
    propagation_msgs = depth * k
    total_msgs = gossip_msgs + propagation_msgs

    lat_gossip = sample_latency_us()
    lat_gossip += kidan_queueing_delay_us(k)

    lat_verify = k * 0.1

    lat_propagation = 0.0
    for _ in range(depth):
        lat_propagation += sample_latency_us()
        lat_propagation += kidan_queueing_delay_us(k)

    total_latency_us = lat_gossip + lat_verify + lat_propagation
    return total_msgs, total_latency_us


def simulate_kidan(n, k, rounds):
    total_msgs = 0
    total_lat = 0.0
    for _ in range(rounds):
        msgs, lat = simulate_kidan_round(n, k)
        total_msgs += msgs
        total_lat += lat
    return total_msgs // rounds, total_lat / rounds


def fmt_num(n):
    return f"{n:,}"

def fmt_lat(us):
    if us < 1_000:
        return f"{us:.1f}us"
    elif us < 1_000_000:
        return f"{us / 1_000:.2f}ms"
    else:
        return f"{us / 1_000_000:.3f}s"

def fmt_ratio(a, b):
    if b <= 0:
        return "inf"
    r = a / b
    if r >= 1000:
        return f"{r:,.0f}x"
    elif r >= 10:
        return f"{r:.0f}x"
    else:
        return f"{r:.1f}x"


def main():
    k = TOPOLOGICAL_DIMENSION_K

    print()
    print("=" * 100)
    print("  NETSANET CONSENSUS SIMULATION v2.0")
    print("  Tsuki Tech-Aviv LLC, DBA Hayl Systems")
    print("  Document ID: NETSANET-SIM-2026-002")
    print("=" * 100)
    print()
    print("  PARAMETERS")
    print("  " + "-" * 50)
    print(f"    Topological dimension k      = {k}")
    print(f"    Byzantine threshold           = f < n/3")
    print(f"    Base hop latency              = [{BASE_LATENCY_MIN_US}us, {BASE_LATENCY_MAX_US}us] +/- {JITTER_FACTOR*100:.0f}%")
    print(f"    NIC throughput                = {NIC_THROUGHPUT_MSGS_PER_US:.0f} msgs/us")
    print(f"    Switch buffer depth           = {SWITCH_BUFFER_DEPTH}")
    print(f"    Queueing penalty exponent     = {QUEUEING_EXPONENT}")
    print(f"    Rounds averaged               = up to {ROUNDS_PER_SIMULATION}")
    print(f"    Seed                          = {SEED}")
    print()
    print("  LATENCY MODEL")
    print("  " + "-" * 50)
    print("    PBFT:  3 sequential phases + O(n^2) queueing backpressure")
    print("    Kidan: O(k) gossip + local verify + O(log_k(n)) propagation")
    print()

    w = 100
    print("-" * w)
    print(f"  {'NODES':>8}  |  {'PBFT MSGS':>14}  {'KIDAN MSGS':>14}  {'MSG RATIO':>10}  |"
          f"  {'PBFT LAT':>10}  {'KIDAN LAT':>10}  {'LAT RATIO':>10}")
    print("-" * w)

    results = []

    for n in NODE_COUNTS:
        rounds = min(ROUNDS_PER_SIMULATION, max(10, 500 // max(1, n // 100)))

        pbft_msgs, pbft_lat = simulate_pbft(n, rounds)
        kidan_msgs, kidan_lat = simulate_kidan(n, k, rounds)

        msg_r = fmt_ratio(pbft_msgs, kidan_msgs)
        lat_r = fmt_ratio(pbft_lat, kidan_lat)

        print(f"  {fmt_num(n):>8}  |  {fmt_num(pbft_msgs):>14}  "
              f"{fmt_num(kidan_msgs):>14}  {msg_r:>10}  |  "
              f"{fmt_lat(pbft_lat):>10}  {fmt_lat(kidan_lat):>10}  "
              f"{lat_r:>10}")

        results.append({
            "n": n, "pbft_msgs": pbft_msgs, "kidan_msgs": kidan_msgs,
            "pbft_lat": pbft_lat, "kidan_lat": kidan_lat,
        })

    print("-" * w)
    print()

    r0, r_last = results[0], results[-1]
    n_ratio = r_last["n"] / r0["n"]

    pbft_msg_growth = r_last["pbft_msgs"] / max(1, r0["pbft_msgs"])
    kidan_msg_growth = r_last["kidan_msgs"] / max(1, r0["kidan_msgs"])
    pbft_lat_growth = r_last["pbft_lat"] / max(0.01, r0["pbft_lat"])
    kidan_lat_growth = r_last["kidan_lat"] / max(0.01, r0["kidan_lat"])

    print("  SCALING VERIFICATION")
    print("  " + "-" * 66)
    print(f"    Node scaling:          {r0['n']:,} -> {r_last['n']:,}  ({n_ratio:,.0f}x)")
    print()
    print(f"    PBFT message growth:   {pbft_msg_growth:>12,.1f}x  (expected ~ {n_ratio**2:,.0f}x for O(n^2))")
    print(f"    Kidan message growth:  {kidan_msg_growth:>12,.1f}x  (expected ~ {n_ratio:,.0f}x for O(n*k))")
    print()
    print(f"    PBFT latency growth:   {pbft_lat_growth:>12,.1f}x  (queueing dominates at scale)")
    print(f"    Kidan latency growth:  {kidan_lat_growth:>12,.1f}x  (expected ~ {math.log(r_last['n'])/math.log(k) / (math.log(r0['n'])/math.log(k)):.1f}x for O(log_k(n)))")

    print()
    print("  " + "-" * 66)
    print()
    print(f"  CONCLUSION")
    print(f"    At n={r_last['n']:,} nodes:")
    print(f"      Message reduction:  {fmt_ratio(r_last['pbft_msgs'], r_last['kidan_msgs'])}")
    print(f"      Latency reduction:  {fmt_ratio(r_last['pbft_lat'], r_last['kidan_lat'])}")
    print(f"      Kidan per-node cost: O(k={k}) -- constant regardless of cluster size")
    print()
    print(f"  STATUS:         Simulation-complete. Hardware validation pending.")
    print(f"  CLASSIFICATION: NETSANET-PUB-2026-002")
    print()
    print("=" * w)


if __name__ == "__main__":
    main()
