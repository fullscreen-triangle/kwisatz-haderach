"""Chapter 11 figures: the cell as circuits, ATP as the unit of rate (nebuchadnezzar).

Every table is computed here, standard library only, from models and numbers committed in
github.com/fullscreen-triangle/nebuchadnezzar. Sources, per table:

  11-adenylate.csv   the RK4 integrator in ATP steps, src/atp_system/differential_solver.rs:178-205,
                     with the pool of src/atp_system/atp_pool.rs:43-45 and the hydrolysis energy of
                     src/atp_system/energy_charge.rs:51-82 (concentrations converted to molar here).
                     The demand multipliers (1x, 3x, 10x the coded base rate 0.1) are illustrative.
  11-hh.csv          Hodgkin-Huxley gating with the rates of src/circuits/ion_channel.rs:277-299 and
                     the reversal potentials of the same file (+50 mV, -77 mV). Membrane capacitance,
                     maximal conductances and the leak are the classic 1952 values (background, not
                     repository numbers). ATP is counted as Na+ entry / 3 (the Na/K pump's 3 Na+ per
                     ATP, textbook background).
  11-glycolysis-*.csv the ten steps of examples/glycolysis_circuit.rs:81-185.
  11-ldh.csv         direction of lactate oxidation over the 1 uM - 10 mM window, from the couple
                     potentials of circuit_kg/paper/sections/results.tex:279-297 (branch circuit-kg).
  11-coverage.csv    the thermodynamic coverage counts of results.tex:45-86 and 133-140.
  11-claims.csv      the 23 pre-registered claims, results.tex:382-414.
  11-redox.csv       the redox table, results.tex:279-297.

Nothing here reads circuit_kg/results/*.json (local, gitignored).
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. The adenylate pool integrated in ATP steps ------------------------------------------
S_RATE, D_RATE = 1.0, 0.1           # synthesis_rate, degradation_rate (solver config)
R, T, PI_MM = 8.314, 310.0, 5.0     # J/mol/K, K, mM


def deriv(st, level):
    a, d, m = st
    c = S_RATE * d * max(level, 0.1)
    return [-1 + S_RATE * d / c - D_RATE * a / c, 1 - S_RATE * d / c, D_RATE * a / c]


def ec(a, d, m):
    return (a + 0.5 * d) / (a + d + m)


def band(e):
    return "high (>0.85)" if e > 0.85 else "moderate (0.75-0.85)" if e > 0.75 else \
        "low (0.60-0.75)" if e > 0.60 else "critical (<0.60)"


def dg_molar(a, d):
    # energy_charge.rs: dG0' = -30.5 kJ/mol - 50 J/mol/K (T - 298) + 2300 J/mol (7 - pH), pH 7.4
    g0 = -30500 - 50 * (T - 298) + 2300 * (7 - 7.4)
    q = (d * 1e-3) * (PI_MM * 1e-3) / (a * 1e-3)
    return (g0 + R * T * math.log(q)) / 1000


rows = []
for mult, label in ((1, "1x coded demand"), (3, "3x"), (10, "10x")):
    st, used, t, dt = [5.0, 0.5, 0.05], 0.0, 0.0, 0.1
    rows.append([label, 0.0, 0.0, 5.0, 0.5, 0.05, round(ec(*st), 4), band(ec(*st)), round(dg_molar(5, 0.5), 2)])
    for i in range(1, 3001):
        a = st[0]
        step = min(0.1 * mult * a * ec(*st) * dt, 0.1)
        k1 = deriv(st, a)
        s2 = [st[j] + step / 2 * k1[j] for j in range(3)]
        k2 = deriv(s2, a + step / 2)
        s3 = [st[j] + step / 2 * k2[j] for j in range(3)]
        k3 = deriv(s3, a + step / 2)
        s4 = [st[j] + step * k3[j] for j in range(3)]
        k4 = deriv(s4, a + step)
        new = [st[j] + step * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]) / 6 for j in range(3)]
        if min(new) <= 0.05 or used + step > 60:
            break
        st, used, t = new, used + step, t + dt
        if i % 10 == 0:
            e = ec(*st)
            rows.append([label, round(t, 1), round(used, 3), round(st[0], 4), round(st[1], 4), round(st[2], 4),
                         round(e, 4), band(e), round(dg_molar(st[0], st[1]), 2)])
write("11-adenylate.csv", ["demand", "t_s", "atp_used_mM", "ATP_mM", "ADP_mM", "AMP_mM", "energy_charge",
                           "band", "dG_hydrolysis_kJ"], rows)

# 2. A Hodgkin-Huxley spike train with the repository's rates ----------------------------
E_NA, E_K, E_L = 50.0, -77.0, -54.387   # mV; E_L classic
G_NA, G_K, G_L, C_M = 120.0, 36.0, 0.3, 1.0   # mS/cm2, uF/cm2 (classic 1952 values)
F = 96485.0


def rates(v):
    am = 0.1 * (v + 40) / (1 - math.exp(-0.1 * (v + 40))) if abs(v + 40) > 1e-7 else 1.0
    bm = 4.0 * math.exp(-(v + 65) / 18)
    ah = 0.07 * math.exp(-(v + 65) / 20)
    bh = 1 / (1 + math.exp(-(v + 35) / 10))
    an = 0.01 * (v + 55) / (1 - math.exp(-0.1 * (v + 55))) if abs(v + 55) > 1e-7 else 0.1
    bn = 0.125 * math.exp(-(v + 65) / 80)
    return am, bm, ah, bh, an, bn


v = -65.0
am, bm, ah, bh, an, bn = rates(v)
m, h, n = am / (am + bm), ah / (ah + bh), an / (an + bn)
dt, rows, q_na, spikes, above = 0.005, [], 0.0, 0, False
for i in range(int(60 / dt) + 1):
    t = i * dt
    i_ext = 10.0 if 5 <= t < 55 else 0.0          # uA/cm2
    i_na = G_NA * m ** 3 * h * (v - E_NA)
    i_k = G_K * n ** 4 * (v - E_K)
    i_l = G_L * (v - E_L)
    if i % 20 == 0:
        dvdt = (i_ext - i_na - i_k - i_l) / C_M
        phase = "before the stimulus" if t < 5 else "after the stimulus" if t >= 55 and v < -50 else \
            ("spike, rising" if dvdt > 0 else "spike, falling") if v > -50 else "between spikes"
        atp = q_na / F / 3 * 1e3   # q_na in nC/cm2 -> pmol/cm2 of ATP
        rows.append([round(t, 2), round(v, 3), round(m, 4), round(h, 4), round(n, 4), round(i_na, 3),
                     round(i_k, 3), round(q_na, 3), round(atp, 5), phase, spikes])
    am, bm, ah, bh, an, bn = rates(v)
    m += dt * (am * (1 - m) - bm * m)
    h += dt * (ah * (1 - h) - bh * h)
    n += dt * (an * (1 - n) - bn * n)
    q_na += max(0.0, -i_na) * dt     # uA/cm2 * ms = nC/cm2
    v += dt * (i_ext - i_na - i_k - i_l) / C_M
    if v > 0 and not above:
        spikes += 1
    above = v > 0
write("11-hh.csv", ["t_ms", "V_mV", "m", "h", "n", "I_Na", "I_K", "Na_charge_nC_cm2", "ATP_pmol_cm2",
                    "phase", "spike_index"], rows)
print("spikes", spikes, "Na charge nC/cm2", round(q_na, 1), "ATP pmol/cm2", round(q_na / F / 3 * 1e3, 4))

# 3. Glycolysis as a circuit --------------------------------------------------------------
steps = [  # source, target, enzyme, law, vmax, K, n, atp
    ("glucose", "G6P", "hexokinase", "Michaelis", 100, 0.1, 1, "invests 1 ATP"),
    ("G6P", "F6P", "phosphoglucose isomerase", "linear", 50, None, None, "no ATP"),
    ("F6P", "F1,6BP", "phosphofructokinase", "cooperative", 80, 0.2, 2.0, "invests 1 ATP"),
    ("F1,6BP", "DHAP", "aldolase", "linear", 60, None, None, "no ATP"),
    ("F1,6BP", "GAP", "aldolase", "linear", 60, None, None, "no ATP"),
    ("DHAP", "GAP", "triose phosphate isomerase", "linear", 200, None, None, "no ATP"),
    ("GAP", "1,3BPG", "GAPDH", "Michaelis", 120, 0.05, 1, "no ATP"),
    ("1,3BPG", "3PG", "phosphoglycerate kinase", "linear", 150, None, None, "yields 1 ATP"),
    ("3PG", "2PG", "phosphoglycerate mutase", "linear", 90, None, None, "no ATP"),
    ("2PG", "PEP", "enolase", "linear", 70, None, None, "no ATP"),
    ("PEP", "pyruvate", "pyruvate kinase", "cooperative", 110, 0.3, 1.8, "yields 1 ATP"),
]
write("11-glycolysis-steps.csv", ["source", "target", "enzyme", "rate_law", "vmax", "atp"],
      [[s, t, e, law, vm, atp] for s, t, e, law, vm, k, nn, atp in steps])
rows = []
for s, t, e, law, vm, k, nn, atp in steps:
    if k is None:
        continue
    for j in range(61):
        a = 10 ** (-2 + 3 * j / 60)   # 0.01 .. 10 mM
        frac = a ** nn / (k ** nn + a ** nn)
        rows.append([e, law, round(a, 5), round(math.log10(a), 3), round(vm * frac, 3), round(frac, 4)])
write("11-glycolysis-rates.csv", ["enzyme", "rate_law", "ATP_mM", "log10_ATP_mM", "rate", "fraction_of_vmax"], rows)

# 4. Which way does lactate dehydrogenase run? -------------------------------------------
# lactate + NAD+ -> pyruvate + NADH. Couple potentials relative to NADP+/NADPH (results.tex:289-293):
# pyruvate/lactate +138.7 mV, NAD+/NADH +1.6 mV; n = 2.
RT298 = 8.314 * 298.15 / 1000
dG0 = 2 * 96.485 * (0.1387 - 0.0016)          # kJ/mol for lactate oxidation, all at 1 M (= at 1 mM, n equal)
rows = []
for i in range(41):
    lr = -4 + 8 * i / 40          # log10 [lactate]/[pyruvate]
    for j in range(41):
        nr = -4 + 8 * j / 40      # log10 [NAD+]/[NADH]
        dg = dG0 + RT298 * math.log(10) * (-lr - nr)
        rows.append([round(lr, 2), round(nr, 2), round(dg, 2),
                     "lactate -> pyruvate (oxidation)" if dg < 0 else "pyruvate -> lactate"])
write("11-ldh.csv", ["log10_lactate_over_pyruvate", "log10_NAD_over_NADH", "dG_oxidation_kJ", "runs"], rows)
print("LDH oxidation dG at equal ratios", round(dG0, 2), "kJ/mol")

# 5. The thermodynamic coverage of the cytosol, one row per reaction on each edge ---------
edges = [
    ("2,914 cytosolic reactions", "measured dG (TECRDB)", 75, "stage 1"),
    ("2,914 cytosolic reactions", "refused: protein participant", 2244, "stage 1"),
    ("2,914 cytosolic reactions", "absent", 595, "stage 1"),
    ("absent", "no TECRDB measurement", 398, "stage 2"),
    ("absent", "no KEGG identifier", 197, "stage 2"),
    ("no TECRDB measurement", "Hess's law: answered", 30, "stage 3"),
    ("no TECRDB measurement", "Hess's law: certified-empty", 1, "stage 3"),
    ("no TECRDB measurement", "Hess's law: absent", 367, "stage 3"),
    ("refused: protein participant", "carrier/slot: answered", 96, "stage 2"),
    ("refused: protein participant", "carrier/slot: underdetermined", 104, "stage 2"),
    ("refused: protein participant", "carrier/slot: absent", 453, "stage 2"),
    ("refused: protein participant", "not a carrier reaction", 1591, "stage 2"),
    ("measured dG (TECRDB)", "201 with a chemical dG", 75, "stage 4"),
    ("Hess's law: answered", "201 with a chemical dG", 30, "stage 4"),
    ("carrier/slot: answered", "201 with a chemical dG", 96, "stage 4"),
    ("201 with a chemical dG", "direction: forward", 2, "stage 5"),
    ("201 with a chemical dG", "undecidable: concentration", 156, "stage 5"),
    ("201 with a chemical dG", "undecidable: medium", 43, "stage 5"),
]
rows = [[s, t, st] for s, t, n, st in edges for _ in range(n)]
write("11-coverage.csv", ["source", "target", "stage"], rows)

# 6. The 23 pre-registered claims ---------------------------------------------------------
claims = [
    ("M1", "medium", "the medium transform transfers between conditions", "holds", "error 1.13x (interp.) and 1.88x (extrap.) replicate noise"),
    ("M2a", "medium", "more than 3 reactions get a direction", "fails", "2 answered"),
    ("M2b", "medium", "concentrations, not the medium, block most of the rest", "holds", "156 of 199"),
    ("M3a", "medium", "crowding changes at most 5% of decided verdicts", "fails", "2 of 2 changed"),
    ("M3b", "medium", "dilute bound below 1e-2 for every metabolite at 10 mM", "fails", "worst 0.027"),
    ("K1", "kinetics", "protein descriptors do not improve Km prediction", "holds", "p = 0.94; positive control p = 0.007"),
    ("F2", "folding", "eigenvalue count equals number of elements", "fails", "0 and 3 exact, against 23 for length"),
    ("F3", "folding", "phase-lock groups beat contiguous blocks", "fails", "0.067 against 0.486"),
    ("F4a", "folding", "phosphosites have lower local order", "holds", "p = 0.012"),
    ("F4b", "folding", "no difference within pLDDT strata", "holds (weak)", "p = 0.39 and 0.13"),
    ("E4a", "extensions", "NAD and NADP couples within 10 mV", "holds", "1.6 mV"),
    ("E4b", "extensions", "NADPH reduces GSSG, dG' within -16 +/- 10 kJ", "holds", "-13.8 kJ"),
    ("E4c", "extensions", "ruler rate exceeds kcat", "untestable", "no kcat in SABIO-RK"),
    ("E5", "extensions", "EC labels split fewer classes than shuffled labels", "holds", "4 against 53.7; p = 0.005"),
    ("E6", "extensions", "signatures agree with EC classes above 60% and the null", "holds", "93.5% against 32.5%"),
    ("R1", "databases", "1 mM sign agrees with curated direction above 80%", "fails", "72.6%"),
    ("I1", "databases", "MetaNetX unblocks at least a quarter of 197 reactions", "fails", "34 (17%)"),
    ("L1", "databases", "at least 80% of catalysts have cytosol support", "holds", "95.1%"),
    ("S1", "databases", "at least 70% of slots on phospho-residues", "holds", "81.6%; 5 of 9"),
    ("C1", "databases", "catalytic residues have more contacts", "holds", "p = 2.7e-18; control p = 0.46"),
    ("A1", "databases", "median contact Jaccard at least 0.6; shifted control below 0.2", "holds", "0.90; 0.14"),
    ("D1", "databases", "outside DisProt disorder, sites do not have lower order", "fails", "p = 0.0012"),
    ("G1", "databases", "Human-GEM coefficients agree in at least 90%", "holds", "324 of 324 (23 discriminating)"),
]
write("11-claims.csv", ["id", "family", "claim", "outcome", "key_number"], [list(c) for c in claims])

# 7. The redox ladder -------------------------------------------------------------------
redox = [("NADP+/NADPH (reference)", 0.0, 0.0, 0.0), ("NAD+/NADH", 1.6, 7.5, 4), ("lipoamide", 25.1, 29.1, 34),
         ("thioredoxin", 57.9, 28.2, 54), ("GSSG/GSH", 71.7, 12.7, 84), ("pyruvate/lactate", 138.7, 10.6, 139),
         ("oxaloacetate/malate", 156.6, 9.1, 158)]
rows = []
for c, e, s, tb in redox:
    rows.append([c, "derived from the Hess span (+/- sigma)", round(e - s, 1), round(e + s, 1), e])
    rows.append([c, "textbook difference", tb - 0.5, tb + 0.5, tb])
write("11-redox.csv", ["couple", "source", "low_mV", "high_mV", "centre_mV"], rows)
