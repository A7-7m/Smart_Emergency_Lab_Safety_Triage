# Smart Emergency & Lab Safety Triage System
**Course:** CF321 – Fundamentals of AI (Knowledge Representation and Reasoning)  
**Institution:** Faculty of Computers and Information Technology, Innovation University  
**Student:** Ahmed Hossam (ID: 24030339)

---

## 1. Problem Definition
Campus laboratories and lecture halls require rapid, accurate triage when safety or technical incidents occur (such as electrical sparks, hardware malfunctions, or jammed doors). Relying solely on manual reporting delays response and risks misrouting urgent hazards.

* **Intended Users:** Campus Security Officers, Lab Supervisors, Faculty, and Students.
* **Domain Knowledge Modeled:** Facility locations (`ComputerLab`, `NetworkLab`, `LectureHall`), real-time room occupancy (`isOccupied`), hazard categories (`ElectricalHazard`, `EquipmentMalfunction`, `AccessIssue`), specialized response teams, and immediate action protocols.
* **Questions Answered by the System:**
  1. Which incidents qualify as `UrgentIncident` requiring immediate escalation?
  2. Which `ResponseTeam` should be assigned based on the combination of hazard type, lab specialization, and occupancy?
  3. What immediate `ActionPlan` and `severityLevel` apply to each reported incident?

---

## 2. Ontology Architecture (`lab_safety_ontology.owl`)

### Classes & Hierarchy
* `Incident`
  * `UrgentIncident` *(OWL Defined Class via Equivalent Class Restriction)*
* `Location`
  * `Lab` -> `ComputerLab`, `NetworkLab`
  * `LectureHall`
* `HazardType`
  * `ElectricalHazard`, `EquipmentMalfunction`, `AccessIssue`, `LeakOrSafetyHazard`
* `ResponseTeam` (`ElectricalSafetyTeam`, `NetworkOpsTeam`, `LabMaintenanceTeam`, `CampusSecurityTeam`)
* `ActionPlan` (`ImmediateEvacuationAction`, `DeviceIsolationAction`, `StandardMaintenanceAction`, `DoorUnlockAssistanceAction`)

### Object & Data Properties
* `occursIn` (`Incident` -> `Location`)
* `hasHazardType` (`Incident` -> `HazardType`)
* `assignedToTeam` (`Incident` -> `ResponseTeam`)
* `triggersAction` (`Incident` -> `ActionPlan`)
* `isOccupied` (`Location` -> `xsd:boolean`)
* `severityLevel` (`Incident` -> `xsd:integer`)

### Logical Axioms & SWRL Rules
* **OWL Equivalence Axiom (`UrgentIncident`):**
  ```manchester
  Incident and (hasHazardType some ElectricalHazard) and (occursIn some (Location and (isOccupied value true)))
  ```
* **SWRL Rules:**
  1. `Incident(?i) ^ hasHazardType(?i, ?h) ^ ElectricalHazard(?h) ^ occursIn(?i, ?loc) ^ isOccupied(?loc, true) -> assignedToTeam(?i, ElectricalSafetyTeam) ^ triggersAction(?i, ImmediateEvacuationAction) ^ severityLevel(?i, 3)`
  2. `Incident(?i) ^ hasHazardType(?i, ?h) ^ EquipmentMalfunction(?h) ^ occursIn(?i, ?loc) ^ NetworkLab(?loc) -> assignedToTeam(?i, NetworkOpsTeam) ^ triggersAction(?i, DeviceIsolationAction) ^ severityLevel(?i, 2)`
  3. `Incident(?i) ^ hasHazardType(?i, ?h) ^ EquipmentMalfunction(?h) ^ occursIn(?i, ?loc) ^ ComputerLab(?loc) ^ isOccupied(?loc, false) -> assignedToTeam(?i, LabMaintenanceTeam) ^ triggersAction(?i, StandardMaintenanceAction) ^ severityLevel(?i, 2)`
  4. `Incident(?i) ^ hasHazardType(?i, ?h) ^ AccessIssue(?h) ^ occursIn(?i, ?loc) ^ LectureHall(?loc) ^ isOccupied(?loc, true) -> assignedToTeam(?i, CampusSecurityTeam) ^ triggersAction(?i, DoorUnlockAssistanceAction) ^ severityLevel(?i, 3)`

---

## 3. How to Open & Reproduce Results in Protégé
1. Open **Protégé (5.5+ or 5.6+)**.
2. Select **File -> Open** and choose `lab_safety_ontology.owl`.
3. Go to the **Reasoner** menu in the top bar and select **Pellet** (or **HermiT** / **Drools** via SWRLTab).
4. Click **Reasoner -> Start reasoner**.
5. Navigate to the **Individuals by class** tab and inspect `Inc_01`, `Inc_02`, `Inc_03`, and `Inc_04` — inferred property assertions (`assignedToTeam`, `triggersAction`, `severityLevel`) and inferred class membership (`UrgentIncident` for `Inc_03`) appear highlighted in yellow.
6. Open the **DL Query** tab, check *Instances*, and run the queries listed in `queries_and_rules.txt`.

---

## 4. Test Cases & Live Demo Workflow

| Test Case | Input Facts | Expected Inferred Result | Actual Result |
| :--- | :--- | :--- | :--- |
| **TC-01 (Initial Inference)** | `Inc_01`: `occursIn Lab_CS_101` (`ComputerLab`, `isOccupied=false`), `hasHazardType PC_Failure_Hazard` (`EquipmentMalfunction`) | `assignedToTeam = LabMaintenanceTeam`, `triggersAction = StandardMaintenanceAction`, `severityLevel = 2` | Passed (Matches Expected) |
| **TC-02 (Network Lab Routing)** | `Inc_02`: `occursIn Lab_Net_202` (`NetworkLab`), `hasHazardType Switch_Failure_Hazard` | `assignedToTeam = NetworkOpsTeam`, `triggersAction = DeviceIsolationAction`, `severityLevel = 2` | Passed (Matches Expected) |
| **TC-03 (Urgent Escalation)** | `Inc_03`: `occursIn Hall_A_03` (`isOccupied=true`), `hasHazardType ElectricalSpark_Hazard` | Inferred type `UrgentIncident`, `ElectricalSafetyTeam`, `ImmediateEvacuationAction`, `severityLevel = 3` | Passed (Matches Expected) |
| **TC-04 (Fact Mutation / Live Demo)** | Modify `Inc_01` hazard to `ElectricalSpark_Hazard` AND set `Lab_CS_101` `isOccupied = true`, then re-run Reasoner | `Inc_01` dynamically reclassifies as `UrgentIncident`, shifts to `ElectricalSafetyTeam`, `ImmediateEvacuationAction`, `severityLevel = 3` | Passed (Matches Expected) |

---

## 5. Running the Integrated Web Application (Creativity Bonus)
```bash
cd web_app
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser to submit new incidents, toggle room occupancy (`isOccupied`), or mutate hazard types and watch the automated triage update immediately.
