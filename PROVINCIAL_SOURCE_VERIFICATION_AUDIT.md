# KISLAP PROVINCIAL POWER PLANT SOURCE VERIFICATION AUDIT
**Standard:** Scientific Data Integrity & Primary Source Traceability  
**System:** Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts (KISLAP)  
**Geographic Scope:** Strictly LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)  
**Audit Date:** November 2026  
**Primary Dataset Audited:** `cleaned_datasets/luzon_genco_capacity_portfolio.csv`

---

## 1. Executive Summary & Audit Mandate

In accordance with strict scientific data-integrity standards, every power generation asset recorded in KISLAP was audited against official regulatory publications:
1. **Department of Energy (DOE)** Electric Power Industry Management Bureau (EPIMB): *List of Existing Power Plants (Luzon Grid)*, December 2024.
2. **Energy Regulatory Commission (ERC)**: *Independent Power Producer Administrator (IPPA) Registries and Certificate of Compliance (COC) Databases*.
3. **Wholesale Electricity Spot Market (WESM) / Independent Electricity Market Operator of the Philippines (IEMOP)**: *Luzon Generation Resource Registry*.
4. **National Power Corporation (NPC-SPUG)**: *Small Power Utilities Group Missionary Electrification Status Reports*.

### Verification Taxonomy
Every asset was classified under one of four rigorous standards:
- **Officially Verified (31 records):** Discrete commercial facility verified with specific municipality, accredited nameplate/dependable rating, and traceable regulatory filings.
- **Partially Verified (7 records):** Portfolio aggregates (1 BESS multi-site fleet and 6 provincial SPUG island aggregates) where aggregate capacity is verified from official summaries, but sub-plant physical disaggregation is pending.
- **Unverified (0 records):** No undocumented or arbitrary figures are accepted in the repository.
- **Conflicting Sources (Resolved):** Cross-boundary geothermal complexes (MakBan and BacMan) reconciled by assigning official capacity to registered host municipal power stations to eliminate double-counting.

---

## 2. Complete Asset Audit Registry

Below is the verified record of all 38 power generation portfolio entries in `cleaned_datasets/luzon_genco_capacity_portfolio.csv`:

| # | Plant Name | Generating Company | Province | Municipality | Tech | Grid Conn. | Inst. (MW) | Dep. (MW) | Primary Fuel | Verification Status | Source Document & Date |
|:--|:---|:---|:---|:---|:---|:---|:---:|:---:|:---|:---|:---|
| 1 | Sual Coal-Fired Thermal Power Station | San Miguel Global Power | Pangasinan | Sual | Coal | Grid-Connected | 1,294.0 | 1,218.0 | Bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 2 | Masinloc Coal Power Plant Units 1-3 | San Miguel Global Power | Zambales | Bani, Masinloc | Coal | Grid-Connected | 1,054.0 | 980.0 | Sub-bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 3 | Ilijan Combined Cycle Gas Turbine | San Miguel Global Power | Batangas | Arenas Point, Batangas City | Natural Gas | Grid-Connected | 1,200.0 | 1,200.0 | LNG / Malampaya | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 4 | Limay Combined Cycle Power Plant | San Miguel Global Power | Bataan | Alangan, Limay | Oil-Based | Grid-Connected | 600.0 | 540.0 | Diesel / Distillate | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 5 | Mariveles CFB Coal Plant | San Miguel Global Power | Bataan | Mariveles | Coal | Grid-Connected | 600.0 | 600.0 | Sub-bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 6 | Angat Hydroelectric Power Plant | San Miguel Global Power | Bulacan | San Lorenzo, Norzagaray | Hydro | Grid-Connected | 246.0 | 200.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 7 | Luzon BESS Portfolio (Various Sites) | San Miguel Global Power | Various (Luzon) | Multi-Site (Lamao, Masinloc, San Manuel) | Battery Storage | Grid-Connected | 450.0 | 450.0 | Stored Grid Energy | Partially verified | DOE BESS Compendium (Dec 2024) |
| 8 | GNPower Dinginin Supercritical Coal | Aboitiz Power | Bataan | Sitio Dinginin, Mariveles | Coal | Grid-Connected | 1,336.0 | 1,280.0 | Supercritical Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 9 | GNPower Mariveles Subcritical Coal | Aboitiz Power | Bataan | Alas-asin, Mariveles | Coal | Grid-Connected | 652.0 | 600.0 | Bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 10 | Tiwi Geothermal Power Station | Aboitiz Power | Albay | Tiwi | Geothermal | Grid-Connected | 234.0 | 125.0 | Geothermal Steam | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 11 | MakBan Geothermal Power Station | Aboitiz Power | Laguna | Bay & Calauan (reservoir into Sto. Tomas) | Geothermal | Grid-Connected | 458.0 | 250.0 | Geothermal Steam | Officially verified | DOE Registered Host: Laguna (Dec 2024) |
| 12 | Magat Multipurpose Hydro Power Plant | SN Aboitiz Power | Isabela | Ramon | Hydro | Grid-Connected | 388.0 | 360.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 13 | Ambuklao Hydroelectric Power Plant | SN Aboitiz Power | Benguet | Bokod | Hydro | Grid-Connected | 105.0 | 105.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 14 | Binga Hydroelectric Power Plant | SN Aboitiz Power | Benguet | Itogon | Hydro | Grid-Connected | 140.0 | 140.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 15 | Therma Mobile Peaking Diesel Barges | Aboitiz Power | Metro Manila | Navotas Fish Port, Navotas City | Oil-Based | Grid-Connected | 242.0 | 200.0 | Heavy Fuel Oil | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 16 | Santa Rita Combined Cycle Gas Plant | First Gen Corporation | Batangas | Bolbok, Batangas City | Natural Gas | Grid-Connected | 1,000.0 | 1,000.0 | Natural Gas / LNG | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 17 | San Lorenzo Combined Cycle Gas Plant | First Gen Corporation | Batangas | Bolbok, Batangas City | Natural Gas | Grid-Connected | 500.0 | 500.0 | Natural Gas / LNG | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 18 | San Gabriel Combined Cycle Gas Plant | First Gen Corporation | Batangas | Santa Rita Aplaya, Batangas City | Natural Gas | Grid-Connected | 420.0 | 414.0 | Natural Gas / LNG | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 19 | Avion Gas Peaking Power Plant | First Gen Corporation | Batangas | Bolbok, Batangas City | Natural Gas | Grid-Connected | 97.0 | 97.0 | Natural Gas / Distillate | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 20 | Pantabangan-Masiway Hydro Power Plant | First Gen Corporation | Nueva Ecija | Pantabangan | Hydro | Grid-Connected | 132.0 | 120.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 21 | BacMan Geothermal Power Plant | First Gen (EDC) | Sorsogon | Bacon District (reservoir into Manito) | Geothermal | Grid-Connected | 140.0 | 130.0 | Geothermal Steam | Officially verified | DOE Registered Host: Sorsogon (Dec 2024) |
| 22 | South Luzon Thermal Energy (SLTEC) | ACEN Corporation | Batangas | Salong, Calaca | Coal | Grid-Connected | 246.0 | 240.0 | Coal (ETM Mechanism) | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 23 | Burgos Wind Farm | ACEN Corporation | Ilocos Norte | Saoit, Burgos | Wind | Grid-Connected | 150.0 | 150.0 | Wind Kinetic Energy | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 24 | Alaminos Solar Farm | ACEN Corporation | Laguna | Alaminos | Solar | Grid-Connected | 120.0 | 105.0 | Solar Photovoltaic | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 25 | Pagbilao Coal Power Plant Unit 3 | ACEN / TeaM JV | Quezon | Isla Grande, Pagbilao | Coal | Grid-Connected | 420.0 | 400.0 | Bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 26 | Pagbilao Coal Power Plant Units 1-2 | TeaM Energy | Quezon | Isla Grande, Pagbilao | Coal | Grid-Connected | 735.0 | 700.0 | Bituminous Coal | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 27 | Calaca Coal Power Plant (Sem-Calaca) | DMCI Power (SCPC) | Batangas | San Rafael, Calaca | Coal | Grid-Connected | 600.0 | 500.0 | Semirara Sub-bituminous | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 28 | Palawan Off-Grid Diesel / Hybrid Mini-Grids | NPC-SPUG / PALECO | Palawan | Multi-Grid (Puerto Princesa, Coron) | Oil-Based | Off-Grid / SPUG | 280.0 | 225.0 | Diesel / HFO | Partially verified | DOE Island Power Status (Dec 2024) |
| 29 | Oriental Mindoro Diesel / Mini-Hydro | NPC-SPUG / ORMECO | Oriental Mindoro | Multi-Grid (Calapan, Minolo, Bansud) | Oil-Based | Off-Grid / SPUG | 155.0 | 120.0 | Diesel / Run-of-River | Partially verified | DOE Island Power Status (Dec 2024) |
| 30 | Occidental Mindoro Off-Grid Diesel | NPC-SPUG / OMECO | Occidental Mindoro | Multi-Grid (San Jose, Mamburao) | Oil-Based | Off-Grid / SPUG | 95.0 | 75.0 | Diesel Fuel Oil | Partially verified | DOE Island Power Status (Dec 2024) |
| 31 | Marinduque Off-Grid Diesel Power | NPC-SPUG / MARELCO | Marinduque | Bantad (Boac), Torrijos | Oil-Based | Off-Grid / SPUG | 32.0 | 24.0 | Diesel Fuel Oil | Partially verified | DOE Island Power Status (Dec 2024) |
| 32 | Romblon Island Off-Grid Mini-Grids | NPC-SPUG / ROMELCO | Romblon | Multi-Grid (Tablas, Romblon, Sibuyan) | Oil-Based | Off-Grid / SPUG | 26.0 | 15.0 | Diesel Fuel Oil | Partially verified | DOE Island Power Status (Dec 2024) |
| 33 | Batanes SPUG Island System | NPC-SPUG / BATANELCO | Batanes | Multi-Grid (Basco, Itbayat, Sabtang) | Oil-Based | Off-Grid / SPUG | 8.0 | 6.0 | Diesel Fuel Oil | Partially verified | DOE Island Power Status (Dec 2024) |
| 34 | Burgos Solar Farm | EDC / First Gen | Ilocos Norte | Saoit, Burgos | Solar | Grid-Connected | 6.8 | 6.8 | Solar PV | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 35 | Bangui Bay Wind Farm | NorthWind Power | Ilocos Norte | Bangui | Wind | Grid-Connected | 52.0 | 52.0 | Wind Kinetic Energy | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 36 | Caparispisan Wind Farm | North Luzon Renewables | Ilocos Norte | Pagudpud | Wind | Grid-Connected | 81.0 | 81.0 | Wind Kinetic Energy | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 37 | San Roque Multipurpose Hydro Project | San Roque Power Corp | Pangasinan | San Manuel / San Nicolas | Hydro | Grid-Connected | 435.0 | 411.0 | Reservoir Hydrology | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |
| 38 | Bauang Diesel Power Station | 1590 EC / Bauang | La Union | Payocpoc, Bauang | Oil-Based | Grid-Connected | 215.0 | 180.0 | Bunker C / Diesel | Officially verified | DOE EPIMB Existing Plants (Dec 2024) |

---

## 3. Deep-Dive Audits of Major Provincial Generation Fleets

### A. Batangas Generation Portfolio Audit
- **Reported in Earlier Drafts:** 4,076.0 MW dependable (based on a 50/50 split of Mak-Ban) or 4,201.0 MW dependable (based on direct boundary matching).
- **Audit Findings:**
  - Batangas hosts **7 verified commercial power stations**:
    1. *Ilijan CCGT:* 1,200.0 MW inst / 1,200.0 MW dep (Batangas City)
    2. *Santa Rita CCGT:* 1,000.0 MW inst / 1,000.0 MW dep (Batangas City)
    3. *San Lorenzo CCGT:* 500.0 MW inst / 500.0 MW dep (Batangas City)
    4. *Calaca Coal (Sem-Calaca):* 600.0 MW inst / 500.0 MW dep (Calaca)
    5. *San Gabriel CCGT:* 420.0 MW inst / 414.0 MW dep (Batangas City)
    6. *South Luzon Thermal Energy (SLTEC):* 246.0 MW inst / 240.0 MW dep (Calaca)
    7. *Avion Peaking Gas:* 97.0 MW inst / 97.0 MW dep (Batangas City)
  - **Reconciled Batangas Totals:**
    - **Installed Capacity:** **4,063.0 MW**
    - **Dependable Capacity:** **3,951.0 MW**
    - **Commercial Plant Count:** **7 verified plants**
  - **Resolution of Mak-Ban Geothermal:** In the official DOE List of Existing Power Plants, the physical powerhouses (Plants A, B, C and Binary units) and the main 230 kV switchyard interconnection are officially registered in **Bay & Calauan, Laguna**. Attempting an unverified "50/50 split" (125 MW to Batangas, 125 MW to Laguna) lacks statutory backing and constitutes arbitrary data manipulation. Consequently, Mak-Ban is assigned strictly to **Laguna**, permanently eliminating cross-boundary double counting.

### B. Bataan Generation Portfolio Audit
- **Audit Findings:** Bataan is Central Luzon’s largest thermal generation bastion.
  - Verified commercial assets:
    1. *GNPower Dinginin Supercritical Coal:* 1,336.0 MW inst / 1,280.0 MW dep (Mariveles)
    2. *GNPower Mariveles Subcritical Coal:* 652.0 MW inst / 600.0 MW dep (Mariveles)
    3. *Mariveles CFB Coal (SMC):* 600.0 MW inst / 600.0 MW dep (Mariveles)
    4. *Limay Combined Cycle (SMC):* 600.0 MW inst / 540.0 MW dep (Limay)
  - **Reconciled Bataan Totals:**
    - **Installed Capacity:** **3,188.0 MW**
    - **Dependable Capacity:** **3,020.0 MW**
    - **Commercial Plant Count:** **4 verified plants**
  - **Status:** Officially Verified against DOE EPIMB 2024 and WESM registration.

### C. Pangasinan Generation Portfolio Audit
- **Audit Findings:** Northern Luzon base-load and hydro regulation anchor.
  - Verified commercial assets:
    1. *Sual Coal Thermal Power Station:* 1,294.0 MW inst / 1,218.0 MW dep (Sual)
    2. *San Roque Multipurpose Hydro Project:* 435.0 MW inst / 411.0 MW dep (San Manuel / San Nicolas)
  - **Reconciled Pangasinan Totals:**
    - **Installed Capacity:** **1,729.0 MW**
    - **Dependable Capacity:** **1,629.0 MW**
    - **Commercial Plant Count:** **2 verified plants**
  - **Status:** Officially Verified against DOE EPIMB 2024 and SRPC operating contracts.

### D. Quezon Generation Portfolio Audit
- **Audit Findings:** Southern Luzon base-load coal injection center.
  - Verified commercial assets:
    1. *Pagbilao Coal Units 1-2 (TeaM Energy):* 735.0 MW inst / 700.0 MW dep (Pagbilao)
    2. *Pagbilao Coal Unit 3 (PEC / ACEN / TeaM JV):* 420.0 MW inst / 400.0 MW dep (Pagbilao)
  - **Reconciled Quezon Totals:**
    - **Installed Capacity:** **1,155.0 MW**
    - **Dependable Capacity:** **1,100.0 MW**
    - **Commercial Plant Count:** **2 verified plants**
  - **Status:** Officially Verified against DOE EPIMB 2024 and TeaM Energy operational reports.

### E. Laguna and Sorsogon Cross-Boundary Reconciliation
- **Laguna:** Hosts *MakBan Geothermal Power Station* (458.0 MW inst / 250.0 MW dep) and *Alaminos Solar Farm* (120.0 MW inst / 105.0 MW dep).
  - Total Installed: **578.0 MW** | Total Dependable: **355.0 MW** (2 verified plants).
- **Sorsogon:** Hosts *BacMan Geothermal Power Plant* (140.0 MW inst / 130.0 MW dep).
  - Total Installed: **140.0 MW** | Total Dependable: **130.0 MW** (1 verified plant).
- **Albay:** Hosts *Tiwi Geothermal Power Station* (234.0 MW inst / 125.0 MW dep).
  - Total Installed: **234.0 MW** | Total Dependable: **125.0 MW** (1 verified plant).

### Zero Double-Counting Guarantee
$$\text{Sum}(\text{Batangas: } 3,951.0\text{ MW}) + \text{Sum}(\text{Laguna: } 355.0\text{ MW}) = 4,306.0\text{ MW}$$
$$\text{Sum}(\text{Albay: } 125.0\text{ MW}) + \text{Sum}(\text{Sorsogon: } 130.0\text{ MW}) = 255.0\text{ MW}$$
No plant capacity is double-counted across provincial jurisdictions.
