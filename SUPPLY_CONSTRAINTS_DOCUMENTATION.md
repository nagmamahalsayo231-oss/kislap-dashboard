# KISLAP Generation Supply Constraints Documentation
## Fleet Portfolio Holdings, Mechanical Deratings, GOMP Outage Schedules, and Market Concentration in the Luzon Grid

**Project Title:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Document ID:** `SUPPLY_CONSTRAINTS_DOCUMENTATION.md`  
**Geographic Scope:** **LUZON ONLY, PHILIPPINES** (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region IV-B [MIMAROPA Off-Grid], and Region V)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Technical Documentation  
**Date:** November 2026  

---

## 1. Domain Distinctions & Physical Framework

In power system reliability planning, conflating theoretical generator ratings with dispatchable capacity leads to catastrophic errors in reserve adequacy. KISLAP enforces five distinct, non-fungible domain measurements:

```mermaid
flowchart TD
    subgraph Capacity Hierarchy
        Inst["Installed Nameplate Capacity (MW)<br><i>Manufacturer Design Rating</i>"] -->|Mechanical Wear & Ambient Deratings| Dep["Dependable Capacity (MW)<br><i>Accredited Reliable Baseline</i>"]
        Dep -->|GOMP Scheduled Maintenance & Forced Outages| Avail["Available Generating Supply (MW)<br><i>Dispatchable Net Output</i>"]
        Avail -->|System Operator Economic Dispatch| Gen["Actual Generation (MW / MWh)<br><i>Synchronized Physical Output</i>"]
        Gen -->|High-Voltage Transmission Loss (~2-3%)| Del["Delivered Energy (MWh)<br><i>Utility Off-Take / Consumption</i>"]
    end
```

### Essential Axioms:
1. **Installed Nameplate Capacity (MW):** Ideal factory rating under standard test conditions. Does NOT reflect cooling water limitations or generator degradation.
2. **Dependable Capacity (MW):** Accredited continuous maximum capacity under local site conditions, audited annually by the Department of Energy (DOE).
3. **Available Capacity (MW):** The synchronized and spinning dispatchable supply remaining after subtracting planned GOMP outages and forced unit trips.
4. **Actual Generation (MW & MWh):** Real-time physical energy produced by generators to balance demand.
5. **Energy Delivery (MWh):** Energy wheeled through the high-voltage transmission grid to distribution utilities and contestable customers. *Delivery represents off-take consumption, NOT generator dispatch.*

---

## 2. Luzon Generation Company (GenCo) Portfolio & Market Concentration

Based on official DOE EPIMB 2025 Power Statistics and Energy Regulatory Commission (ERC) Independent Power Producer Administrator (IPPA) asset registries, the interconnected Luzon Grid comprises **32 major synchronized power stations**:

### 2.1 Fleet Capacity by Holding Company (Interconnected Grid)
| Generation Holding Company | Major Fleet Assets | Dominant Technologies | Dependable Capacity (MW) | Market Share (%) | Mechanical Derating (MW) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **San Miguel Global Power (SMGP)** | Sual Coal, Masinloc Coal, Ilijan CCGT, Mariveles CFB, Limay Peaking, Angat Hydro | Coal, Gas, Hydro, BESS | **5,188.0 MW** | **38.91%** | 256.0 MW |
| **Aboitiz Power (AP / SN Aboitiz)** | GNPower Dinginin, GNPower Mariveles, Tiwi Geothermal, MakBan Geothermal, Magat Hydro, Ambuklao/Binga | Coal, Geothermal, Hydro, Oil | **2,455.0 MW** | **18.41%** | 473.0 MW |
| **First Gen Corporation (Lopez Group)** | Santa Rita Gas, San Lorenzo Gas, San Gabriel Gas, Avion Peaking, Pantabangan Hydro, BacMan Geothermal | Natural Gas (LNG), Hydro, Geothermal | **2,131.0 MW** | **15.98%** | 28.0 MW |
| **TeaM Energy / JERA** | Pagbilao Coal Units 1 & 2 | Coal | **700.0 MW** | **5.25%** | 35.0 MW |
| **ACEN Corporation (Ayala Group)** | SLTEC Coal, Pagbilao Unit 3, Burgos Wind, Alaminos Solar | Coal, Wind, Solar | **745.0 MW** | **5.59%** | 41.0 MW |
| **DMCI Power (Sem-Calaca / SCPC)** | Calaca Coal Units 1 & 2 | Sub-bituminous Coal | **500.0 MW** | **3.75%** | 100.0 MW |
| **Independent Power Producers (IPPs)** | San Roque Hydro, Bauang Peaking Diesel, Bangui Wind, Caparispisan Wind, Solar IPPs | Hydro, Peaking Oil, RE | **1,617.8 MW** | **12.11%** | 59.0 MW |
| **Interconnected Luzon Grid Total** | **32 Synchronized Bulk Plants** | **All Technologies** | **13,336.8 MW** | **100.0%** | **992.0 MW** |

### 2.2 Herfindahl-Hirschman Index (HHI)
$$\text{HHI} = \sum_{i=1}^{N} s_i^2 = (38.91)^2 + (18.41)^2 + (15.98)^2 + (5.59)^2 + (5.25)^2 + (3.75)^2 + (12.11)^2 = \mathbf{2,205.8}$$
Under Department of Justice (DOJ) and Philippine Competition Commission (PCC) guidelines:
- An HHI between 1,500 and 2,500 indicates a **moderately concentrated generation market**.
- The top 3 holding companies (SMGP, Aboitiz Power, First Gen) control **73.30% of total dependable capacity**, making the Luzon Grid sensitive to fleet-wide outages or gas curtailments.

---

## 3. Strict Physical Isolation of MIMAROPA Off-Grid Systems

| Power System Metric | Interconnected Luzon Grid | MIMAROPA Off-Grid Island Systems | Combined Administrative Luzon |
| :--- | :---: | :---: | :---: |
| **Grid Topology** | High-Voltage 500 kV / 230 kV AC Synchronous Grid | Decentralized Island Mini-Grids & SPUG Plants | N/A (Administrative Boundary Only) |
| **Provinces Included** | NCR, CAR, Regions I, II, III, IV-A, V | Palawan, Oriental Mindoro, Occidental Mindoro, Marinduque, Romblon, Batanes | All 38 Provinces |
| **Installed Capacity** | 14,328.8 MW | 602.0 MW | 14,930.8 MW |
| **Dependable Capacity** | **13,336.8 MW** | **465.0 MW** | **13,801.8 MW** |
| **Submarine Interconnection** | Synchronized | **NONE (Electrically Isolated)** | N/A |
| **Spinning Reserve Contribution** | Fully Dispatchable | **0.0 MW (Cannot support mainland grid)** | N/A |

> [!CRITICAL]
> **Regulatory Rule:** Off-grid capacity in MIMAROPA is operated by NPC-SPUG and local IPPs running on small diesel generator sets and isolated mini-hydros. Because they have **zero physical electrical link to the mainland**, they are **strictly excluded from mainland contingency and regulating reserve calculations**.

---

## 4. Aggregate Supply Constraint Formulation

Net available generation supply is calculated by deducting all planned, unplanned, and ambient constraints from accredited dependable capacity:

$$\text{Net Available Supply (MW)} = \text{Dependable Capacity} - \left( \text{Planned Outages} + \text{Forced Outages} + \text{Ambient Derating} \right)$$

$$\text{Supply Availability Factor (\%)} = \left( \frac{\text{Net Available Supply}}{\text{Dependable Capacity}} \right) \times 100$$

$$\text{Supply Constraint Ratio (\%)} = \left( \frac{\text{Total Unavailable MW}}{\text{Dependable Capacity}} \right) \times 100$$

### NGCP Weekly GOMP Scheduled Maintenance Profile (2024–2026):
- **Annual Outage Cycle:** Planned maintenance peaks in **January and February (2,500 to 3,200 MW offline)** during the cool *Amihan* monsoon when demand is low.
- **Summer Maintenance Moratorium:** NGCP Grid Operating and Maintenance Program (GOMP) rules require thermal baseload units to return online by **March 15**, restricting planned outages during the hot dry season (April–May) to below **800 MW**.
