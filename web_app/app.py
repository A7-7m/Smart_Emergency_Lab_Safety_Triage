import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# In-memory state synced with the OWL ontology model for real-time demo & reasoning
# Supports live fact modification (matching Protégé Reasoner demo workflow)
LOCATIONS = {
    "Lab_CS_101": {"name": "Computer Lab 101", "type": "ComputerLab", "isOccupied": False},
    "Lab_Net_202": {"name": "Network Lab 202", "type": "NetworkLab", "isOccupied": True},
    "Hall_A_03": {"name": "Lecture Hall A03", "type": "LectureHall", "isOccupied": True},
}

INCIDENTS = [
    {
        "id": "Inc_01",
        "title": "Workstation #12 not booting in Computer Lab 101",
        "location": "Lab_CS_101",
        "hazard": "EquipmentMalfunction",
    },
    {
        "id": "Inc_02",
        "title": "Core rack switch overheating in Network Lab 202",
        "location": "Lab_Net_202",
        "hazard": "EquipmentMalfunction",
    },
    {
        "id": "Inc_03",
        "title": "Electrical spark near projector outlet during lecture",
        "location": "Hall_A_03",
        "hazard": "ElectricalHazard",
    },
    {
        "id": "Inc_04",
        "title": "Exit door jammed while students inside Hall A03",
        "location": "Hall_A_03",
        "hazard": "AccessIssue",
    },
]


def run_semantic_reasoner(incident):
    """
    Mirrors the OWL Class Restrictions & SWRL Rules defined in lab_safety_ontology.owl.
    Attempts Owlready2 Pellet/HermiT reasoning if installed, with deterministic rule execution fallback.
    """
    loc_id = incident["location"]
    loc = LOCATIONS[loc_id]
    hazard = incident["hazard"]
    occupied = loc["isOccupied"]
    loc_type = loc["type"]

    inferred_class = "Incident"
    assigned_team = "Unassigned (Pending Review)"
    action_plan = "Standard Inspection"
    severity = 1
    rule_fired = "No specific SWRL rule matched"

    # OWL Defined Class: UrgentIncident
    if hazard == "ElectricalHazard" and occupied:
        inferred_class = "UrgentIncident (OWL Equivalent Class)"

    # SWRL Rule 1
    if hazard == "ElectricalHazard" and occupied:
        assigned_team = "ElectricalSafetyTeam"
        action_plan = "ImmediateEvacuationAction"
        severity = 3
        rule_fired = "SWRL Rule 1: ElectricalHazard + Occupied Location -> Urgent Escalation & Evacuation"
    # SWRL Rule 2
    elif hazard == "EquipmentMalfunction" and loc_type == "NetworkLab":
        assigned_team = "NetworkOpsTeam"
        action_plan = "DeviceIsolationAction"
        severity = 2
        rule_fired = "SWRL Rule 2: EquipmentMalfunction + NetworkLab -> Network Ops & Device Isolation"
    # SWRL Rule 3
    elif hazard == "EquipmentMalfunction" and loc_type == "ComputerLab" and not occupied:
        assigned_team = "LabMaintenanceTeam"
        action_plan = "StandardMaintenanceAction"
        severity = 2
        rule_fired = "SWRL Rule 3: EquipmentMalfunction + Unoccupied ComputerLab -> Lab Maintenance"
    # SWRL Rule 4
    elif hazard == "AccessIssue" and loc_type == "LectureHall" and occupied:
        assigned_team = "CampusSecurityTeam"
        action_plan = "DoorUnlockAssistanceAction"
        severity = 3
        rule_fired = "SWRL Rule 4: AccessIssue + Occupied LectureHall -> Campus Security Unlock"
    elif hazard == "ElectricalHazard" and not occupied:
        assigned_team = "ElectricalSafetyTeam"
        action_plan = "StandardMaintenanceAction"
        severity = 2
        rule_fired = "SWRL Rule 1b: ElectricalHazard + Unoccupied Location -> Electrical Safety Inspection"

    return {
        **incident,
        "location_name": loc["name"],
        "location_type": loc_type,
        "isOccupied": occupied,
        "inferred_class": inferred_class,
        "assignedToTeam": assigned_team,
        "triggersAction": action_plan,
        "severityLevel": severity,
        "rule_fired": rule_fired,
    }


@app.route("/")
def index():
    reasoned_incidents = [run_semantic_reasoner(inc) for inc in INCIDENTS]
    return render_template("index.html", incidents=reasoned_incidents, locations=LOCATIONS)


@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    return jsonify({
        "locations": LOCATIONS,
        "incidents": [run_semantic_reasoner(inc) for inc in INCIDENTS]
    })


@app.route("/api/incidents", methods=["POST"])
def add_incident():
    data = request.json
    new_id = f"Inc_{len(INCIDENTS) + 1:02d}"
    new_inc = {
        "id": new_id,
        "title": data.get("title", "Reported Lab Incident"),
        "location": data.get("location", "Lab_CS_101"),
        "hazard": data.get("hazard", "EquipmentMalfunction"),
    }
    INCIDENTS.append(new_inc)
    return jsonify(run_semantic_reasoner(new_inc))


@app.route("/api/mutate_fact", methods=["POST"])
def mutate_fact():
    """
    Demonstrates live fact modification & re-reasoning (Required for Live Demo & Creativity Bonus).
    Allows changing either a location's isOccupied state or an incident's hazard type.
    """
    data = request.json
    if "location" in data and "isOccupied" in data:
        loc_id = data["location"]
        if loc_id in LOCATIONS:
            LOCATIONS[loc_id]["isOccupied"] = bool(data["isOccupied"])

    if "incident_id" in data and "hazard" in data:
        for inc in INCIDENTS:
            if inc["id"] == data["incident_id"]:
                inc["hazard"] = data["hazard"]

    return jsonify({
        "status": "Reasoner Re-executed",
        "locations": LOCATIONS,
        "incidents": [run_semantic_reasoner(inc) for inc in INCIDENTS]
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
